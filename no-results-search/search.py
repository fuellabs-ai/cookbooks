"""Compare exact keyword search with local semantic top-five retrieval."""
import argparse,json
from catalog import load,encode,keyword,ranking,DEFAULT_INDEX
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('query');p.add_argument('--index',default=DEFAULT_INDEX);p.add_argument('--json',action='store_true');a=p.parse_args()
    if not a.query.strip():p.error('Enter a shopper query.')
    products,vectors=load(a.index);keys=keyword(a.query,products);matches=ranking(products,vectors,encode([a.query],'query')[0]);result={'keyword':[p['id'] for p in keys],'embed':[dict(product=p,score=s) for p,s in matches]}
    if a.json:print(json.dumps(result,indent=2));raise SystemExit()
    print('Query: '+a.query);print('Keyword search: '+str(len(keys))+' results')
    for p in keys:print('  '+p['id']+' | '+p['name'])
    print('HobbyLM-Embed: top '+str(len(matches)))
    for p,s in matches:print(f"  {p['id']} | {s:.3f} | {p['name']}")
