#!/usr/bin/env python3
"""Read before you reject: retrieve CV sentences for a person to read.

BM25 over whole CVs passes ceil(shortlist_share * pool size), default 25%.
HobbyLM-Embed retrieves the closest real sentence to every requirement.
Similarity measures related wording, not proof or suitability.
"""

from __future__ import annotations

import argparse
import csv
import html
import math
import re
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

DEFAULT_MODEL = "harims95/hobbylm-embed-140m"
MODEL_REVISION = "ea708cee107818fa0c1871eebd26d82a1e3fb1aa"
DEFAULT_SHORTLIST_SHARE = 0.25
NEAR_IDENTICAL_MAD_K = 3.0
SUPPORTED_SUFFIXES = {".txt", ".md", ".pdf", ".docx"}


# ----------------------------------------------------------------- reading
def read_text(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        from pypdf import PdfReader
        return "\n".join((page.extract_text() or "") for page in PdfReader(str(path)).pages)
    if suffix == ".docx":
        import docx
        return "\n".join(p.text for p in docx.Document(str(path)).paragraphs)
    return path.read_text(encoding="utf-8", errors="ignore")


def read_requirements(path: Path) -> list[str]:
    reqs = []
    for line in read_text(path).splitlines():
        line = line.strip().lstrip("-*•0123456789.) ").strip()
        if len(line.split()) >= 2 and not line.startswith("#"):
            reqs.append(line)
    return reqs


# Blind mode: contact details, date of birth and school names are replaced by pattern.
_MASKS = [
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"), "[email]"),
    (re.compile(r"(\+44\s?|0)\d[\d\s]{8,12}\d"), "[phone]"),
    (re.compile(r"https?://\S+|(linkedin|github)\.com/\S+"), "[link]"),
    (re.compile(r"\b[A-Z]{1,2}\d[A-Z\d]?\s?\d[A-Z]{2}\b"), "[postcode]"),
    (re.compile(r"\b(date of birth|DOB|age)\b\s*[:\-]?\s*[\w/ ]+", re.I), "[removed]"),
    (re.compile(r"\b(University|College|School|Academy|Institute of Technology)( of| for)?( [A-Z][\w'&-]*)+"
                r"|\b([A-Z][\w'&-]* )+(University|College|School|Academy)\b( [A-Z][\w'&-]*)*"), "[school]"),
]
_HEADER = re.compile(r"^[A-Z][A-Z &/]{2,}:?$|^[\w &/]{2,30}:$")
_SKILLS_HEADER = re.compile(r"^(key |core |technical |hard |soft )?(skills|competencies|competences|"
                            r"expertise|technologies|tools|keywords|tech stack)\b", re.I)
_ROLE_LINE = re.compile(r"\((19|20)\d\d\s*[-–]\s*((19|20)\d\d|present|now|current)\)\s*$", re.I)


def mask(text: str) -> str:
    for pattern, replacement in _MASKS:
        text = pattern.sub(replacement, text)
    return text


def is_keyword_list(line: str) -> bool:
    """Identify lists of short comma-separated items, not narrative sentences."""
    parts = [p.strip() for p in re.split(r"[,|/;•·]", line) if p.strip()]
    return len(parts) >= 4 and sum(len(p.split()) for p in parts) / len(parts) <= 3


def cv_sentences(text: str) -> list[str]:
    """Evidence sentences: one per bullet, or per sentence in a longer line.

    Dropped: the first line (the name), headers, contact lines, fragments under four
    words, skills sections,
    comma lists of short keywords and job-title lines. Listing a word or holding a
    title is not proof of doing the work."""
    out = []
    in_skills = False
    for line in text.splitlines()[1:]:
        line = line.strip().lstrip("-*•·▪● ").strip()
        if not line or "@" in line or "[email]" in line:
            continue
        bare = line.rstrip(":")
        if _HEADER.match(line) or (_SKILLS_HEADER.match(bare) and len(line.split()) <= 4):
            in_skills = bool(_SKILLS_HEADER.match(bare))
            continue
        if in_skills or is_keyword_list(line) or _ROLE_LINE.search(line):
            continue
        for part in re.split(r"(?<=[.;])\s+(?=[A-Z])", line):
            part = part.strip(" ;")
            if len(part.split()) >= 4:
                out.append(part)
    return out


# ----------------------------------------------------------------- model
def load_model(name: str = DEFAULT_MODEL, device: str | None = None):
    from sentence_transformers import SentenceTransformer
    kwargs = {"trust_remote_code": True}
    if name == DEFAULT_MODEL:
        kwargs["revision"] = MODEL_REVISION
    if device:
        kwargs["device"] = device
    return SentenceTransformer(name, **kwargs)


class Encoder:
    """Embeds and caches by (prompt, text), so repeated sentences cost nothing."""

    def __init__(self, model):
        self.model = model
        self.cache: dict[tuple[str | None, str], np.ndarray] = {}

    def __call__(self, texts: list[str], prompt: str | None = None) -> np.ndarray:
        todo = [t for t in dict.fromkeys(texts) if (prompt, t) not in self.cache]
        if todo:
            kw = {"prompt_name": prompt} if prompt else {}
            vecs = self.model.encode(todo, batch_size=32, normalize_embeddings=True,
                                     convert_to_numpy=True, show_progress_bar=False, **kw)
            for t, v in zip(todo, vecs):
                self.cache[(prompt, t)] = np.asarray(v, dtype=np.float32)
        return np.stack([self.cache[(prompt, t)] for t in texts])


# ----------------------------------------------------------------- keyword ATS
def _tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9+#/.]+", text.lower())


def bm25_scores(query: str, docs: list[str], k1: float = 1.5, b: float = 0.75) -> list[float]:
    """Plain BM25 of each whole CV against the requirement text: a keyword ATS."""
    toks = [_tokens(d) for d in docs]
    avg = sum(map(len, toks)) / max(len(toks), 1)
    df = Counter(t for doc in toks for t in set(doc))
    n = len(docs)
    scores = []
    for doc in toks:
        tf = Counter(doc)
        s = 0.0
        for q in _tokens(query):
            if q in tf:
                idf = math.log(1 + (n - df[q] + 0.5) / (df[q] + 0.5))
                s += idf * tf[q] * (k1 + 1) / (tf[q] + k1 * (1 - b + b * len(doc) / avg))
        scores.append(s)
    return scores


# ----------------------------------------------------------------- retrieval
# Fixed general function words, used only for the overlap annotation, not BM25.
KEYWORD_STOPWORDS = frozenset("a an the and or of to in on for with at by from as is are be been being this that these those it its their our your we you they i my has have had do does did including above".split())


def keyword_overlap(requirement: str, sentence: str) -> list[str]:
    """Exact lowercase token overlap, excluding general function words; no stemming."""
    # Strip terminal punctuation for the visible overlap annotation.
    terms = lambda text: {t.strip("./") for t in _tokens(text)} - KEYWORD_STOPWORDS - {""}
    return sorted(terms(requirement) & terms(sentence))


@dataclass
class Match:
    requirement: str
    sentence: str
    similarity: float | None
    keywords: list[str] = field(default_factory=list)


@dataclass
class Candidate:
    file: str                 # internal source identity; never exported in blind mode
    label: str
    text: str
    sentences: list[str]
    matches: list[Match] = field(default_factory=list)
    keyword_score: float = 0.0
    keyword_pass: bool = False
    near_identical_group: int | None = None


def load_candidates(cv_files: list[Path], blind: bool = True) -> list[Candidate]:
    out = []
    for i, path in enumerate(cv_files):
        raw = read_text(path)
        text = mask(raw) if blind else raw
        name = next((l.strip() for l in raw.splitlines() if l.strip()), path.stem)
        label = f"Candidate {chr(65 + i) if i < 26 else i + 1}" if blind else name
        out.append(Candidate(path.name, label, text, cv_sentences(text)))
    return out


def screen(requirements: list[str], candidates: list[Candidate], encode: Encoder,
           shortlist_share: float = DEFAULT_SHORTLIST_SHARE) -> list[Candidate]:
    """Retrieve quotes and apply the keyword baseline; preserve source file order.

    Tied BM25 scores use stable file order. Empty evidence CVs stay in the pool.
    """
    if not 0 < shortlist_share <= 1:
        raise ValueError("shortlist share must be greater than 0 and at most 1")
    req_vecs = encode(requirements, "query")
    for c in candidates:
        if not c.sentences:
            c.matches = [Match(r, "", None) for r in requirements]
            continue
        sims = req_vecs @ encode(c.sentences, "passage").T
        best = sims.argmax(axis=1)
        c.matches = [Match(r, c.sentences[j], float(sims[k, j]), keyword_overlap(r, c.sentences[j]))
                     for k, (r, j) in enumerate(zip(requirements, best))]
    kw = bm25_scores(" ".join(requirements), [c.text for c in candidates])
    order = np.argsort(-np.array(kw), kind="stable")
    passed = set(order[:math.ceil(shortlist_share * len(candidates))].tolist())
    for i, c in enumerate(candidates):
        c.keyword_score = float(kw[i])
        c.keyword_pass = i in passed
    return candidates


def near_identical(candidates: list[Candidate], encode: Encoder, k: float = NEAR_IDENTICAL_MAD_K) -> list[dict]:
    """Groups CVs whose wording is far more alike than the rest of this pool.

    Pair similarity is the average best match of each sentence in one CV against the
    other, both directions. A pair is grouped when it sits more than k robust standard
    deviations (MAD) above the pool median. This is a fact about the text, not about
    the person: two honest candidates can share a template."""
    n = len(candidates)
    if n < 4:
        return []
    candidates = [c for c in candidates if c.sentences]
    n = len(candidates)
    if n < 4:
        return []
    vecs = [encode(c.sentences) for c in candidates]
    sim = np.zeros((n, n))
    for i in range(n):
        for j in range(i + 1, n):
            s = vecs[i] @ vecs[j].T
            sim[i, j] = sim[j, i] = (s.max(1).mean() + s.max(0).mean()) / 2
    vals = sim[np.triu_indices(n, 1)]
    med = float(np.median(vals))
    mad = float(np.median(np.abs(vals - med))) or 1e-6
    cut = med + k * 1.4826 * mad
    parent = list(range(n))

    def root(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for i in range(n):
        for j in range(i + 1, n):
            if sim[i, j] > cut:
                parent[root(i)] = root(j)
    groups: dict[int, list[int]] = {}
    for i in range(n):
        groups.setdefault(root(i), []).append(i)
    out = []
    for g, members in enumerate(sorted((m for m in groups.values() if len(m) > 1), key=min), 1):
        for m in members:
            candidates[m].near_identical_group = g
        pair_sims = [sim[a, b] for a in members for b in members if a < b]
        out.append({"group": g, "members": [candidates[m].label for m in members],
                    "similarity": round(float(np.mean(pair_sims)), 3), "pool_median": round(med, 3)})
    return out


# ----------------------------------------------------------------- output
SCREENED_NOTE = "Keyword ATS would not show you these CVs. Here is what each one says about each requirement. You decide."


def partitions(candidates):
    return ([c for c in candidates if not c.keyword_pass],
            [c for c in candidates if c.keyword_pass])


def print_report(candidates, groups, shortlist_share):
    screened, passed = partitions(candidates)
    for title, pool in [("Screened out by keyword ATS", screened), ("Passed keyword ATS", passed)]:
        print(f"{title} ({len(pool)})")
        if pool is screened:
            print(SCREENED_NOTE)
        for c in pool:
            print(f"\n  {c.label}")
            for m in c.matches:
                print(f"    {m.requirement}")
                if m.sentence:
                    words = ", ".join(m.keywords) or "none"
                    print(f'      "{m.sentence}"')
                    print(f"      similarity {m.similarity:.3f}; requirement keywords present: {'yes' if m.keywords else 'no'} ({words})")
                else:
                    print("      No eligible sentence after filtering.")
        if not pool:
            print("  none")
        print()
    print("Near-identical wording")
    for g in groups:
        print(f"  {', '.join(g['members'])}: these CVs share most of their sentences "
              f"(similarity {g['similarity']}, pool median {g['pool_median']})")
    if not groups:
        print("  none")
    print(f"\nKeyword ATS rule: top {shortlist_share:.0%}, rounded up ({len(passed)} of {len(candidates)}). "
          "Ties use file order. Similarity is not a measure of proof.")


def write_csv(candidates, path):
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["candidate", "keyword_ats", "keyword_score", "near_identical_group",
                    "requirement", "similarity", "sentence", "requirement_keywords_present", "overlap_terms"])
        for c in candidates:
            for m in c.matches:
                w.writerow([c.label, "passed" if c.keyword_pass else "screened out", f"{c.keyword_score:.3f}",
                            c.near_identical_group or "", m.requirement,
                            f"{m.similarity:.3f}" if m.similarity is not None else "", m.sentence,
                            "yes" if m.keywords else "no", ", ".join(m.keywords)])


def write_report(candidates, groups, shortlist_share, path):
    esc = html.escape
    screened, passed = partitions(candidates)
    sections = []
    for title, pool in [("Screened out by keyword ATS", screened), ("Passed keyword ATS", passed)]:
        cards = []
        for c in pool:
            items = []
            for m in c.matches:
                quote = (f"<blockquote>{esc(m.sentence)}</blockquote><p class='detail'>Similarity {m.similarity:.3f}; "
                         f"requirement keywords present: {'yes' if m.keywords else 'no'} "
                         f"({esc(', '.join(m.keywords) or 'none')})</p>" if m.sentence else
                         "<p>No eligible sentence after filtering.</p>")
                items.append(f"<li><h4>{esc(m.requirement)}</h4>{quote}</li>")
            cards.append(f"<article><h3>{esc(c.label)}</h3><ul>{''.join(items)}</ul></article>")
        note = f"<p>{SCREENED_NOTE}</p>" if pool is screened else ""
        sections.append(f"<section><h2>{title} ({len(pool)})</h2>{note}{''.join(cards) or '<p>None in this pool.</p>'}</section>")
    group_items = "".join(f"<li>{esc(', '.join(g['members']))}: these CVs share most of their sentences "
                          f"(similarity {g['similarity']}, pool median {g['pool_median']})</li>" for g in groups)
    page = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Read before you reject</title>
<style>body{font:16px/1.55 system-ui,sans-serif;max-width:960px;margin:32px auto;padding:0 20px;color:#20252a}
article{border-top:1px solid #ccd2d8;padding:12px 0;margin:24px 0}h4{margin:20px 0 6px;font-size:1rem}
blockquote{margin:8px 0 8px 16px;border-left:3px solid #c8d2dc;padding-left:14px}.detail{font-size:.85rem;color:#525c66}
li{margin:12px 0}section{margin:36px 0}ul{padding-left:22px}
@media(prefers-color-scheme:dark){body{color:#e4e9ee;background:#14181d}.detail{color:#acb8c4}}</style></head><body>
<h1>Read before you reject</h1>""" + "".join(sections) + f"""
<section><h2>Near-identical wording</h2><ul>{group_items or '<li>None in this pool.</li>'}</ul></section>
<footer>Keyword ATS passes the top {shortlist_share:.0%}, rounded up ({len(passed)} of {len(candidates)}).
Ties use file order. Similarity measures related wording, not proof. Skills lists, keyword lines and dated job-title lines are excluded from quotes.
Names, contacts and schools are hidden by pattern in blind mode; photos are not extracted.</footer></body></html>"""
    path.write_text(page, encoding="utf-8")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("folder", nargs="?", help="job folder with job.txt and cvs/")
    ap.add_argument("--job", help="requirements file, one per line")
    ap.add_argument("--cvs", help="folder of CVs")
    ap.add_argument("--out-dir", default=None)
    ap.add_argument("--shortlist-share", type=float, default=DEFAULT_SHORTLIST_SHARE,
                    help="share passed by keyword ATS, rounded up (default 0.25)")
    ap.add_argument("--show-names", action="store_true", help="turn off blind mode")
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--device", default="cpu")
    a = ap.parse_args(argv)
    if not 0 < a.shortlist_share <= 1:
        ap.error("--shortlist-share must be greater than 0 and at most 1")
    folder = Path(a.folder) if a.folder else None
    job = Path(a.job) if a.job else (folder / "job.txt" if folder else None)
    cvs = Path(a.cvs) if a.cvs else (folder / "cvs" if folder else None)
    if not job or not cvs or not job.exists() or not cvs.is_dir():
        ap.error("give a job folder, or --job and --cvs")
    requirements = read_requirements(job)
    files = sorted(p for p in cvs.iterdir() if p.suffix.lower() in SUPPORTED_SUFFIXES)
    if not requirements or not files:
        ap.error("need at least one requirement and one CV")
    encode = Encoder(load_model(a.model, a.device))
    candidates = screen(requirements, load_candidates(files, blind=not a.show_names), encode, a.shortlist_share)
    groups = near_identical(candidates, encode)
    print_report(candidates, groups, a.shortlist_share)
    out = Path(a.out_dir) if a.out_dir else (folder / "output" if folder else Path("output"))
    out.mkdir(parents=True, exist_ok=True)
    write_csv(candidates, out / "results.csv")
    write_report(candidates, groups, a.shortlist_share, out / "report.html")
    print(f"\nWrote {out / 'results.csv'} and {out / 'report.html'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
