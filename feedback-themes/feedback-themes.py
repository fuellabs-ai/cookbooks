#!/usr/bin/env python3
"""Embeddings: HobbyLM-Embed 140M. Language model: HobbyLM-1B (or a small helper model).
https://huggingface.co/harims95/hobbylm-embed-140m
https://huggingface.co/harims95/hobbylm-1B-instruct
"""
import argparse
import json
import os
import urllib.request
from pathlib import Path

import numpy as np
from clustering import cluster
from sklearn.feature_extraction.text import TfidfVectorizer
from naming import model_call, HobbyNamer

MODEL = 'harims95/hobbylm-embed-140m'
LLM_CHOICES = ["hobbylm-1b", "qwen2.5-3b", "liquid-1.2b"]
# default = model that passed this demo's live check; try --llm hobbylm-1b
DEFAULT_LLM = json.loads((Path(__file__).parent / 'config' / 'gate.json').read_text())['default_llm']
MODEL_NAMES = {'hobbylm-1b': 'HobbyLM-1B', 'qwen2.5-3b': 'Qwen2.5-3B', 'liquid-1.2b': 'Liquid-1.2B'}
REVISION = 'ea708cee107818fa0c1871eebd26d82a1e3fb1aa'


def embed(texts, url=None):
    if url:
        request = urllib.request.Request(url, json.dumps({'texts': texts, 'kind': 'plain'}).encode(), {'Content-Type': 'application/json'})
        with urllib.request.urlopen(request, timeout=240) as response:
            return np.asarray(json.load(response)['vectors'])
    import torch
    from sentence_transformers import SentenceTransformer
    torch.set_num_threads(min(4, os.cpu_count() or 1))
    model = SentenceTransformer(MODEL, revision=REVISION, trust_remote_code=True, device='cpu', tokenizer_kwargs={'tokenizer_type': 'gpt2'})
    return model.encode(texts, normalize_embeddings=True, show_progress_bar=False)


def run(rows, k, encoder, namer=None):
    texts = [r['text'] for r in rows]
    labels = cluster(encoder(texts), k)
    keywords = cluster(TfidfVectorizer().fit_transform(texts).toarray(), k)
    groups = []
    for label in sorted(set(labels)):
        indices = [i for i, value in enumerate(labels) if value == label]
        examples = [texts[i] for i in indices[:3]]
        reply = namer(examples) if namer and len(examples) > 1 else dict(name=f'Group {label+1}', model='none', ms=0)
        groups.append(dict(size=len(indices), examples=examples, **reply))
    return groups, labels, keywords


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, default=Path(__file__).with_name('samples')/'feedback.json')
    parser.add_argument('--groups', type=int, default=8, choices=range(3, 9))
    parser.add_argument('--embed-url', default=os.getenv('EMBED_URL'), help='Optional embedding API; otherwise run the public pinned model locally.')
    parser.add_argument('--llm-url', default=os.getenv('LLM_URL'), help='Naming endpoint; default http://127.0.0.1:8080/v1/chat/completions.')
    parser.add_argument('--sample', type=int, help='Select this many evenly spaced source rows, without shuffling or tuning.')
    parser.add_argument('--llm', choices=LLM_CHOICES, default=DEFAULT_LLM)
    parser.add_argument('--no-names', action='store_true', help='No LLM: print numbered groups and three source lines each.')
    args = parser.parse_args(argv)
    rows = json.loads(args.input.read_text())
    if not isinstance(rows, list) or not args.groups <= len(rows) <= 300:
        parser.error(f'Use {args.groups}–300 JSON records with a text field.')
    if any(not isinstance(row, dict) or not isinstance(row.get('text'), str) or not row['text'].strip() or len(row['text']) > 500 for row in rows):
        parser.error('Each record needs nonempty text under 500 characters.')
    if args.sample is not None:
        if not args.groups <= args.sample <= len(rows):
            parser.error('--sample must be between the group count and input size.')
        rows = [rows[i * len(rows) // args.sample] for i in range(args.sample)]
    print('HobbyLM-Embed 140M' + ('' if args.no_names else ' + ' + MODEL_NAMES[args.llm]), flush=True)
    if args.no_names:
        namer = None
    elif args.llm == 'hobbylm-1b':
        print('first run downloads ~2 GB and can take a minute on CPU', flush=True)
        print('Public float32 checkpoint currently downloads 4.35 GB; allow more time on CPU.', flush=True)
        namer = HobbyNamer()
    else:
        url = args.llm_url or 'http://127.0.0.1:8080/v1/chat/completions'
        namer = lambda texts: model_call(texts, url, args.llm)
    groups, _, _ = run(rows, args.groups, lambda texts: embed(texts, args.embed_url), namer)
    for group in groups:
        suffix = 'no LLM' if group['model'] == 'none' else f"{group['model']} | {group['ms']} ms"
        print(f"{group['name']} | {group['size']} lines | {suffix}")
        for example in group['examples']:
            print('  '+example)


if __name__ == '__main__':
    main()
