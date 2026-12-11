#!/usr/bin/env python3
"""Measure keyword screening and quote stability using prewritten CV variants.

Each variant replaces only its source CV in the same pool. Test A sentence
correspondence is positional in the extracted sentence lists (validated equal
lengths before retrieval); no semantic matching is used to grade correspondence.
Test B compares exact quoted text. Its added keyword line is filtered by design.
"""
import argparse
import json
from pathlib import Path
from find_proof import DEFAULT_MODEL, DEFAULT_SHORTLIST_SHARE, Encoder, load_candidates, load_model, read_requirements, screen


def table(title, rows):
    lines = [f"### {title}", "", "| CV | BM25 before | after | Keyword ATS before | after | Corresponding quotes | Share |", "|---|---:|---:|---|---|---:|---:|"]
    for r in rows:
        b, a = r['before'], r['after']
        lines.append(f"| {r['cv']} | {b['keyword_score']:.3f} | {a['keyword_score']:.3f} | {b['keyword_ats']} | {a['keyword_ats']} | {r['same']}/{r['n']} | {r['share']:.3f} |")
    n = len(rows)
    if n:
        avg = lambda side: sum(r[side]['keyword_score'] for r in rows)/n
        passes = lambda side: sum(r[side]['keyword_ats']=='passed' for r in rows)
        lines.append(f"| **average** | {avg('before'):.3f} | {avg('after'):.3f} | {passes('before')}/{n} passed | {passes('after')}/{n} passed | {sum(r['same'] for r in rows)}/{sum(r['n'] for r in rows)} | {sum(r['share'] for r in rows)/n:.3f} |")
    return '\n'.join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('folder', type=Path)
    ap.add_argument('--shortlist-share', type=float, default=DEFAULT_SHORTLIST_SHARE)
    ap.add_argument('--model', default=DEFAULT_MODEL)
    ap.add_argument('--device', default='cpu')
    a = ap.parse_args()
    originals = sorted((a.folder/'cvs').glob('*.txt'))
    original_cands = load_candidates(originals)
    # Establish correspondence before model outputs, for every existing variant.
    correspondence = {}
    for v in sorted((a.folder/'tests/reworded').glob('*.txt')):
        before = next(c for c in original_cands if c.file == v.name)
        after = load_candidates([v])[0]
        if len(before.sentences) != len(after.sentences):
            raise ValueError(f'{v}: extracted sentence count changed; explicit correspondence required')
        correspondence[v.name] = dict(zip(before.sentences, after.sentences))
    encode = Encoder(load_model(a.model, a.device))
    reqs = read_requirements(a.folder/'job.txt')
    screen(reqs, original_cands, encode, a.shortlist_share)
    result = {'shortlist_share':a.shortlist_share, 'mapping_rule':'same extracted sentence position; equal counts validated before retrieval', 'sentence_correspondence':correspondence}
    def stats(c):
        return {'keyword_score':c.keyword_score,'keyword_ats':'passed' if c.keyword_pass else 'screened out'}
    for key, directory in [('test_a_reworded','reworded'),('test_b_stuffed','stuffed')]:
        rows=[]
        for v in sorted((a.folder/f'tests/{directory}').glob('*.txt')):
            before=next(c for c in original_cands if c.file==v.name)
            pool=[v if p.name==v.name else p for p in originals]
            after=next(c for c in screen(reqs,load_candidates(pool),encode,a.shortlist_share) if c.file==v.name)
            pairs=[]
            for b,m in zip(before.matches,after.matches):
                expected=correspondence[v.name][b.sentence] if directory=='reworded' else b.sentence
                pairs.append({'requirement':b.requirement,'before':b.sentence,'after':m.sentence,'expected_after':expected,'same':m.sentence==expected})
            same=sum(p['same'] for p in pairs)
            rows.append({'cv':v.name,'before':stats(before),'after':stats(after),'same':same,'n':len(pairs),'share':same/len(pairs),'quotes':pairs})
        result[key]=rows
    md = '# Quote retrieval tests: '+a.folder.name+'\n\nKeyword ATS passes the top 25%, rounded up (unless overridden). Each case swaps only that CV.\n\n'+table('Test A: corresponding sentence, including its reworded version',result['test_a_reworded'])+'\n\n'+table('Test B: identical quoted text',result['test_b_stuffed'])+'\n\nThe stuffed line is excluded by design. Unchanged quotes therefore measure the filter as well as retrieval.\n'
    (a.folder/'tests/results.json').write_text(json.dumps(result,indent=2)+'\n')
    (a.folder/'tests/results.md').write_text(md)
    print(md)

if __name__=='__main__':
    main()
