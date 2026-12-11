"""Reject duplicated reviews and repeated >=3-word prefixes/suffixes (>3 lines)."""
import argparse
import collections
import json
import re
from pathlib import Path


def words(text):
    return re.findall(r"[\w]+(?:['’][\w]+)*",text.casefold().replace('’',"'"))


def check(rows):
    errors=[];normalized=collections.defaultdict(list);edges={'prefix':collections.defaultdict(list),'suffix':collections.defaultdict(list)}
    for i,row in enumerate(rows,1):
        text=row.get('text','')
        if not isinstance(text,str) or not text.strip() or len(text)>500:
            errors.append(f'Line {i}: use nonempty text under 500 characters.');continue
        tokens=words(text);normalized[tuple(tokens)].append(i)
        for size in range(3,len(tokens)+1):
            edges['prefix'][tuple(tokens[:size])].append(i)
            edges['suffix'][tuple(tokens[-size:])].append(i)
    for phrase,indices in normalized.items():
        if len(indices)>1:errors.append(f'Duplicate lines {indices}: {" ".join(phrase)}')
    for kind,phrases in edges.items():
        offenders=[(phrase,indices) for phrase,indices in phrases.items() if len(indices)>3]
        # Report the longest phrase for each repeated set, avoiding redundant shorter edges.
        longest={}
        for phrase,indices in offenders:
            key=tuple(indices)
            if key not in longest or len(phrase)>len(longest[key]):longest[key]=phrase
        for indices,phrase in sorted(longest.items()):errors.append(f'Repeated {kind} ({len(indices)} lines): {" ".join(phrase)}; lines {list(indices)}')
    return errors


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('path',type=Path,nargs='?',default=Path(__file__).with_name('fixture.json'));args=parser.parse_args()
    data=json.loads(args.path.read_text());errors=check(data)
    print(f'{args.path.name}: {len(data)} lines; '+('FAIL' if errors else 'PASS'))
    for error in errors:print(error)
    raise SystemExit(bool(errors))


if __name__=='__main__':main()
