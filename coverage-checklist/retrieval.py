import re, json, hashlib
from pathlib import Path
import torch
from sentence_transformers import SentenceTransformer
from rank_bm25 import BM25Okapi

torch.set_num_threads(4)
revision = "ea708cee107818fa0c1871eebd26d82a1e3fb1aa"


def read(name):
    return json.loads(Path(name + ".json").read_text())


def save(name, x):
    Path(name + ".json").write_text(json.dumps(x, indent=2) + "\n")


def verify():
    for line in Path("FREEZE.sha256").read_text().splitlines():
        h, p = line.split()
        if hashlib.sha256(Path(p).read_bytes()).hexdigest() != h:
            raise ValueError(p)


def rank(policy, queries):
    if not hasattr(rank, "model"):
        rank.model = SentenceTransformer(
            "harims95/hobbylm-embed-140m",
            revision=revision,
            trust_remote_code=True,
            device="cpu",
            tokenizer_kwargs={"tokenizer_type": "gpt2"},
        )

    def encode(texts, kind):
        return rank.model.encode(
            texts, prompt_name=kind, normalize_embeddings=True, show_progress_bar=False
        )

    docs = [c["head"] + "\n" + c["text"] for c in policy]
    scores = encode(queries, "query") @ encode(docs, "passage").T

    def words(s):
        return re.findall(r"\w+", s.lower())

    bm = BM25Okapi(list(map(words, docs)))

    def top(s):
        return [policy[i]["id"] for i in (-s).argsort(kind="stable")[:3]]

    return [
        dict(embed=top(s), bm25=top(bm.get_scores(words(q))))
        for s, q in zip(scores, queries)
    ]


def evaluate(split):
    verify()
    gold = read("answer-key")
    rows = {}
    for a, p in read("policies").items():
        qs = [
            q
            for c in read("claims")
            if c["split"] == split and c["policy"] == a
            for q in c["perils"]
        ]
        rows.update(zip([q["key"] for q in qs], rank(p, [q["text"] for q in qs])))
    return rows, {
        m: {
            f"hit{k}": sum(
                bool(set(gold[i]["ids"]) & set(r[m][:k])) for i, r in rows.items()
            )
            for k in [1, 3]
        }
        for m in ["embed", "bm25"]
    } | {"n": len(rows)}
