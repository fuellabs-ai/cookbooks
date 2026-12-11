"""Find short source passages for claims, locally. No scientific verdicts."""
import argparse,json,os,re,urllib.request
from pathlib import Path
from arxiv_fetch import fetch_paper,chunks,pdf_passages
from paper_checks import number_flag
from citations import citation_ok
MODEL='harims95/hobbylm-embed-140m';REV='ea708cee107818fa0c1871eebd26d82a1e3fb1aa'
SYSTEM=("Read the clauses and answer the question.\n"
        "Rules:\n"
        "1. Use only the clauses given. Do not guess or add anything they do not say.\n"
        "2. If no clause answers the question, write only: NOT IN THE DOCUMENT\n"
        "3. Otherwise write one or two plain sentences, then the clause number in brackets, like (clause 4.2). "
        "In that case do not write NOT IN THE DOCUMENT.")
def sentences(text):
    return [s.strip() for s in re.split(r'(?<=[.!?])\s+(?=[A-Z])|\n+',text) if s.strip()]
def papers(inputs):
    out=[]
    for n,value in enumerate(inputs,1):
        path=Path(value)
        if path.is_file():
            ps=pdf_passages(path.read_bytes()) if path.suffix.lower()=='.pdf' else chunks([('Uploaded text',path.read_text(),None)])
            paper=dict(id=path.name,title=path.name,authors=[],passages=ps,url='')
        else:paper=fetch_paper(value,research=True)
        paper={**paper,'passages':[dict(p) for p in paper['passages']]}
        for p in paper['passages']:p.update(id=f'f{n}:'+p['id'],paper=paper['id'],title=paper['title'],url=paper['url'])
        out.append(paper)
    return out

def index(inputs):
    from embedding_client import Encoder
    model=Encoder()
    docs=papers(inputs);passages=[p for d in docs for p in d['passages']]
    if not passages:raise ValueError('No readable passages. Scanned PDFs need OCR.')
    vectors=model.encode([p['head']+'. '+p['text'] for p in passages],prompt_name='passage',normalize_embeddings=True,show_progress_bar=False)
    return model,passages,vectors

def retrieve(claim,model,passages,vectors):
    q=model.encode([claim],prompt_name='query',normalize_embeddings=True,show_progress_bar=False)[0]
    scores=vectors@q;order=scores.argsort()[::-1][:5]
    return [passages[i] for i in order],float(scores[order[0]])

def explain(claim,top):
    url=os.getenv('LLM_URL','http://127.0.0.1:8792/v1/chat/completions')
    body='\n'.join(f'[{p["id"]}] {p["head"]}: {p["text"]}' for p in top)
    payload=dict(model=os.getenv('LLM_MODEL','local'),temperature=0,max_tokens=120,messages=[dict(role='system',content=SYSTEM),dict(role='user',content=f'Clauses:\n{body}\n\nQuestion: What does the paper say about this claim: "{claim}"?')])
    headers={'Content-Type':'application/json'}
    if os.getenv('LLM_KEY'):headers['Authorization']='Bearer '+os.environ['LLM_KEY']
    req=urllib.request.Request(url,json.dumps(payload).encode(),headers)
    with urllib.request.urlopen(req,timeout=120) as response:answer=json.load(response)['choices'][0]['message']['content'].split('<|user|>')[0].strip()
    if not citation_ok(answer,top):print("This answer cited a section that isn't among the passages shown, so treat it with extra care.")
    return 'Not in this paper' if answer.strip().rstrip('.')=='NOT IN THE DOCUMENT' else answer

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('papers',nargs='+');group=parser.add_mutually_exclusive_group(required=True);group.add_argument('--claim');group.add_argument('--claims',type=Path);parser.add_argument('--explain',action='store_true');parser.add_argument('--ids-only',action='store_true',help='Avoid saving paper quotations in notebook outputs')
    args=parser.parse_args()
    if len(args.papers)>5:parser.error('Use up to five papers.')
    claims=[args.claim] if args.claim else sentences(args.claims.read_text())
    gates=json.loads(Path(__file__).with_name('gate.json').read_text())
    model,ps,vectors=index(args.papers)
    for claim in claims:
        top,score=retrieve(claim,model,ps,vectors);p=top[0];flag=number_flag(claim,top) if gates['numbers_enabled'] else None
        print(f'{claim}\n  {p["title"]} | {p["head"]} | {p["id"]} | page {p.get("page") or "unavailable"} | {p["url"]}')
        if score<0.680:print('  No close passage in these papers (uncalibrated cookbook cutoff).')
        if not args.ids_only:print('  '+p['text'])
        if flag and flag['flag']:print('  '+flag['message'])
        if not gates['numbers_enabled']:print('  Number badge withheld: failed frozen test.')
        if args.explain:
            print('  '+gates['answer_disclosure'])
            print('  '+explain(claim,top))
if __name__=='__main__':main()
