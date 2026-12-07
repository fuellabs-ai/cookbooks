"""
ats_embed_bench.py - does HobbyLM-Embed-140M beat keyword ATS matching and other
small embedding models on real recruitment tasks?

Tasks (data in ats_semantic_bench.json):
  1. evidence  - find the CV line that proves a job requirement, among 120 lines
                 (MRR, Recall@1, nDCG@10, + per category: paraphrase / keyword_trap / depth)
  2. hardneg   - does the real evidence score above its own trap line? (win rate)
  3. skills    - map "K8s", "DAX", "PAYE processing" to the right canonical skill (accuracy)
  4. titles    - map "Talent Partner", "SDET", "HRBP" to the right canonical title (accuracy)
  5. dupes     - tell AI-template rewrites apart from different candidates (ROC-AUC)
  Each score comes with a 95% bootstrap confidence interval so differences can be judged.

Install:
  pip install "sentence-transformers>=3.0" numpy rank_bm25
  pip install einops                 # only if you add nomic

Run:
  python ats_embed_bench.py                                  # default model set
  python ats_embed_bench.py --models hobbylm,bm25,e5-small   # pick models
  python ats_embed_bench.py --models all                     # incl. bigger references
  python ats_embed_bench.py --device mps                     # Apple GPU
Writes results.json and report.html next to this script.
"""
import argparse, html, json, math, os, re, time
from pathlib import Path
import numpy as np

HERE = Path(__file__).parent
SEED = 7

# Prefixes follow each model's own card. q = search query, p = document, s = symmetric tasks.
MODELS = {
    "hobbylm":      dict(repo="harims95/hobbylm-embed-140m", rev="ea708cee107818fa0c1871eebd26d82a1e3fb1aa",
                         q="query: ", p="passage: ", s="", trust=True, params="140M total / 36M active"),
    "minilm-l6":    dict(repo="sentence-transformers/all-MiniLM-L6-v2", q="", p="", s="", params="22M"),
    "bge-small":    dict(repo="BAAI/bge-small-en-v1.5",
                         q="Represent this sentence for searching relevant passages: ", p="", s="", params="33M"),
    "e5-small":     dict(repo="intfloat/e5-small-v2", q="query: ", p="passage: ", s="query: ", params="33M"),
    "gte-small":    dict(repo="thenlper/gte-small", q="", p="", s="", params="33M"),
    # bigger references (--models all)
    "bge-base":     dict(repo="BAAI/bge-base-en-v1.5",
                         q="Represent this sentence for searching relevant passages: ", p="", s="", params="110M"),
    "nomic-v1.5":   dict(repo="nomic-ai/nomic-embed-text-v1.5", q="search_query: ", p="search_document: ",
                         s="classification: ", trust=True, params="137M"),
}
DEFAULT = ["bm25", "hobbylm", "minilm-l6", "bge-small", "e5-small", "gte-small"]


# ======================================================================= encoders
class STEncoder:
    def __init__(self, name, device=None):
        from sentence_transformers import SentenceTransformer
        c = MODELS[name]; self.c = c; self.name = name
        kw = dict(trust_remote_code=c.get("trust", False))
        if c.get("rev"): kw["revision"] = c["rev"]
        if device: kw["device"] = device
        self.m = SentenceTransformer(c["repo"], **kw)
        self.secs, self.n = 0.0, 0

    def enc(self, texts, kind):
        pre = self.c[kind]
        t = time.time()
        v = self.m.encode([pre + x for x in texts], batch_size=32, normalize_embeddings=True,
                          convert_to_numpy=True, show_progress_bar=False)
        self.secs += time.time() - t; self.n += len(texts)
        return v.astype(np.float32)

class HashEncoder:
    """Toy bag-of-character-trigrams encoder, only to test the pipeline offline."""
    name = "toy-hash"; c = {"params": "0"}
    def __init__(self, *_): self.secs, self.n = 0.0, 0
    def enc(self, texts, kind):
        out = np.zeros((len(texts), 512), np.float32)
        for i, t in enumerate(texts):
            t = f"  {t.lower()} "
            for j in range(len(t) - 2):
                out[i, hash(t[j:j+3]) % 512] += 1
        return out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-9)

def tok(s): return re.findall(r"[a-z0-9+#/.]+", s.lower())

class BM25Scorer:
    """Keyword matching, i.e. what a classic ATS does."""
    name = "bm25"; c = {"params": "keyword"}
    def __init__(self, *_): self.secs, self.n = 0.0, 0
    def scores(self, queries, docs):
        from rank_bm25 import BM25Okapi
        bm = BM25Okapi([tok(d) or ["_"] for d in docs])
        return np.array([bm.get_scores(tok(q)) for q in queries], np.float32)


def sim_matrix(model, queries, docs, asym):
    if isinstance(model, BM25Scorer):
        return model.scores(queries, docs)
    qk, dk = ("q", "p") if asym else ("s", "s")
    return model.enc(queries, qk) @ model.enc(docs, dk).T


# ======================================================================= metrics
def bootstrap(per_item, n=2000):
    a = np.asarray(per_item, float)
    rng = np.random.default_rng(SEED)
    means = a[rng.integers(0, len(a), (n, len(a)))].mean(1)
    return float(a.mean()), float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))

def auc_items(scores, labels):
    """ROC-AUC as the mean of per-positive win rates, so it can be bootstrapped."""
    s, y = np.asarray(scores), np.asarray(labels)
    neg = s[y == 0]
    return [float(np.mean((p > neg) + 0.5 * (p == neg))) for p in s[y == 1]]


# ======================================================================= tasks
def task_evidence(model, D):
    items = D["retrieval"]
    pool, owner = [], []
    for it in items:
        for p in it["positives"]: pool.append(p); owner.append((it["id"], "pos"))
        for h in it["hard_negatives"]: pool.append(h); owner.append((it["id"], "neg"))
    S = sim_matrix(model, [it["requirement"] for it in items], pool, asym=True)
    rr, r1, nd, win, cats = [], [], [], [], {}
    for i, it in enumerate(items):
        order = np.argsort(-S[i], kind="stable")
        rel = np.array([owner[j] == (it["id"], "pos") for j in order])
        first = int(np.argmax(rel)) + 1
        rr.append(1 / first); r1.append(float(first == 1))
        dcg = sum(1 / math.log2(k + 2) for k in range(10) if rel[k])
        idcg = sum(1 / math.log2(k + 2) for k in range(min(10, rel.sum())))
        nd.append(dcg / idcg)
        pos = [S[i, j] for j, o in enumerate(owner) if o == (it["id"], "pos")]
        neg = [S[i, j] for j, o in enumerate(owner) if o == (it["id"], "neg")]
        w = float(max(pos) > max(neg)); win.append(w)
        cats.setdefault(it["category"], []).append(1 / first)
    return {"MRR": bootstrap(rr), "Recall@1": bootstrap(r1), "nDCG@10": bootstrap(nd),
            "HardNegWin": bootstrap(win),
            "MRR_by_category": {k: round(float(np.mean(v)), 3) for k, v in sorted(cats.items())}}

def task_normalise(model, groups):
    canon = [g["canonical"] for g in groups]
    var, gold = [], []
    for i, g in enumerate(groups):
        for v in g["variants"]: var.append(v); gold.append(i)
    S = sim_matrix(model, var, canon, asym=False)
    hits = (S.argmax(1) == np.array(gold)).astype(float)
    return {"Accuracy": bootstrap(hits)}

def task_dupes(model, D):
    pairs = D["duplicates"]
    if isinstance(model, BM25Scorer):     # symmetric word-overlap (Jaccard) for keyword baseline
        sc = [len(set(tok(p["a"])) & set(tok(p["b"]))) / len(set(tok(p["a"])) | set(tok(p["b"])))
              for p in pairs]
    else:
        A = model.enc([p["a"] for p in pairs], "s"); B = model.enc([p["b"] for p in pairs], "s")
        sc = list((A * B).sum(1))
    return {"AUC": bootstrap(auc_items(sc, [p["label"] for p in pairs]))}


# ======================================================================= report
def fmt(x): return f"{x[0]:.3f}" if isinstance(x, (list, tuple)) else f"{x:.3f}"
def fmt_ci(x): return f"{x[0]:.3f} <small>[{x[1]:.2f}–{x[2]:.2f}]</small>"

COLS = [("evidence", "MRR"), ("evidence", "Recall@1"), ("evidence", "nDCG@10"),
        ("evidence", "HardNegWin"), ("skills", "Accuracy"), ("titles", "Accuracy"), ("dupes", "AUC")]
LABELS = ["Evidence MRR", "Evidence R@1", "Evidence nDCG@10", "Beats trap line",
          "Skill mapping", "Title mapping", "Template detection AUC"]

def overall(r):
    return float(np.mean([r[t][m][0] for t, m in COLS]))

def write_report(results, D, path):
    names = sorted(results, key=lambda n: -overall(results[n]))
    best = {c: max(results[n][c[0]][c[1]][0] for n in names) for c in COLS}
    rows = ""
    for n in names:
        r = results[n]
        cells = "".join(
            f"<td class='{'best' if abs(r[t][m][0]-best[(t,m)])<1e-9 else ''}'>{fmt_ci(r[t][m])}</td>"
            for t, m in COLS)
        tag = " me" if n == "hobbylm" else ""
        rows += (f"<tr class='{tag}'><th>{html.escape(n)}<br><small>{html.escape(r['params'])}</small></th>"
                 f"{cells}<td><b>{overall(r):.3f}</b></td><td>{r['ms_per_text']}</td></tr>")
    cats = sorted({c for n in names for c in results[n]["evidence"]["MRR_by_category"]})
    crow = "".join(
        f"<tr class='{'me' if n=='hobbylm' else ''}'><th>{html.escape(n)}</th>" +
        "".join(f"<td>{results[n]['evidence']['MRR_by_category'].get(c, 0):.3f}</td>" for c in cats) + "</tr>"
        for n in names)
    desc = D["meta"]["categories"]
    page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>ATS-SemBench results</title>
<style>
body{{font:15px/1.5 system-ui,-apple-system,sans-serif;max-width:1100px;margin:32px auto;padding:0 20px;color:#1f2328}}
h1{{font-size:24px;margin:0 0 4px}} h2{{font-size:18px;margin-top:32px}} p.sub{{color:#57606a;margin:0 0 20px}}
table{{border-collapse:collapse;width:100%;font-size:13.5px}} th,td{{padding:8px 10px;border-bottom:1px solid #d0d7de;text-align:right;vertical-align:top}}
th:first-child,td:first-child{{text-align:left}} thead th{{background:#f6f8fa;font-weight:600}}
td.best{{background:#dafbe1;font-weight:600}} tr.me th{{color:#0969da}} small{{color:#57606a;font-weight:400}}
.note{{background:#f6f8fa;border-radius:8px;padding:12px 16px;color:#424a53}}
@media(prefers-color-scheme:dark){{body{{background:#0d1117;color:#e6edf3}} thead th,.note{{background:#161b22}}
th,td{{border-color:#30363d}} td.best{{background:#033a16}} small,p.sub,.note{{color:#9198a1}} tr.me th{{color:#4493f8}}}}
</style></head><body>
<h1>ATS-SemBench: recruitment semantic matching</h1>
<p class="sub">{len(D['retrieval'])} requirements · {sum(len(i['positives'])+len(i['hard_negatives']) for i in D['retrieval'])} CV lines ·
{sum(len(g['variants']) for g in D['skills'])} skill variants · {sum(len(g['variants']) for g in D['titles'])} job titles ·
{len(D['duplicates'])} application pairs. 95% bootstrap intervals in brackets; green = best in column.</p>
<table><thead><tr><th>Model</th>{''.join(f'<th>{l}</th>' for l in LABELS)}<th>Mean</th><th>ms / text</th></tr></thead>
<tbody>{rows}</tbody></table>
<h2>Evidence MRR by difficulty</h2>
<table><thead><tr><th>Model</th>{''.join(f'<th>{html.escape(c)}<br><small>{html.escape(desc.get(c,""))}</small></th>' for c in cats)}</tr></thead>
<tbody>{crow}</tbody></table>
<h2>How to read this</h2>
<div class="note"><b>bm25</b> is keyword matching, the way a classic ATS ranks CVs. <b>Beats trap line</b> is the share of requirements
where the real evidence outranks a line that shares the keyword or shows only shallow exposure.
Overlapping intervals mean the gap is not yet proven: add more labelled items before claiming it.
Speed depends on hardware and batch size; compare models on the same machine only.</div>
</body></html>"""
    Path(path).write_text(page, encoding="utf-8")


# ======================================================================= main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", default=",".join(DEFAULT))
    ap.add_argument("--data", default=str(HERE / "ats_semantic_bench.json"))
    ap.add_argument("--device", default=None)
    ap.add_argument("--out", default=str(HERE))
    a = ap.parse_args()
    names = list(MODELS) + ["bm25"] if a.models == "all" else [m.strip() for m in a.models.split(",")]
    D = json.loads(Path(a.data).read_text(encoding="utf-8"))
    results = {}
    for n in names:
        print(f"\n### {n}")
        try:
            m = BM25Scorer() if n == "bm25" else HashEncoder() if n == "toy-hash" else STEncoder(n, a.device)
        except Exception as e:
            print(f"  skipped: {e}"); continue
        r = {"evidence": task_evidence(m, D), "skills": task_normalise(m, D["skills"]),
             "titles": task_normalise(m, D["titles"]), "dupes": task_dupes(m, D),
             "params": m.c.get("params", "?"),
             "ms_per_text": round(1000 * m.secs / m.n, 2) if m.n else "-"}
        results[n] = r
        for (t, k), l in zip(COLS, LABELS):
            print(f"  {l:24s} {fmt_ci(r[t][k]).replace('<small>','').replace('</small>','')}")
        print(f"  {'by category':24s} {r['evidence']['MRR_by_category']}")
    if not results: return
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(results, indent=2))
    write_report(results, D, out / "report.html")
    print("\n" + "=" * 60)
    for n in sorted(results, key=lambda n: -overall(results[n])):
        print(f"  {n:12s} mean={overall(results[n]):.3f}")
    print(f"\nWrote {out/'results.json'} and {out/'report.html'}")

if __name__ == "__main__":
    main()
