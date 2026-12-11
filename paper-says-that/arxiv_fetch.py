"""Polite arXiv reader. Text stays in RAM; research CLI may save local test fixtures.
API serving requires a permissive paper licence, including for extracted content.
One connection, >=15s between requests, generic User-Agent; no automatic retries.
"""
import io, re, threading, time, urllib.request, urllib.error
from collections import OrderedDict
from bs4 import BeautifulSoup

SAMPLES = {
 '1706.03762':'Attention Is All You Need', '1810.04805':'BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding',
 '1512.03385':'Deep Residual Learning for Image Recognition', '1412.6980':'Adam: A Method for Stochastic Optimization',
 '2001.08361':'Scaling Laws for Neural Language Models', '2005.14165':'Language Models are Few-Shot Learners',
 '2005.11401':'Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks', '2010.11929':'An Image is Worth 16x16 Words: Transformers for Image Recognition at Scale',
 '2106.09685':'LoRA: Low-Rank Adaptation of Large Language Models', '2201.11903':'Chain-of-Thought Prompting Elicits Reasoning in Large Language Models',
 '2203.15556':'Training Compute-Optimal Large Language Models', '2203.02155':'Training language models to follow instructions with human feedback',
 '2305.18290':'Direct Preference Optimization: Your Language Model is Secretly a Reward Model', '2305.14314':'QLoRA: Efficient Finetuning of Quantized LLMs',
 '2307.03172':'Lost in the Middle: How Language Models Use Long Contexts', '2307.09288':'Llama 2: Open Foundation and Fine-Tuned Chat Models'}
LOCK=threading.Lock(); CACHE=OrderedDict(); LAST=0.0; TTL=3600; MAX_CACHE=24
class PolicyError(ValueError): pass

def paper_id(value):
    value=re.sub(r'^https?://(?:www\.)?arxiv\.org/(?:abs|html|pdf)/','',value.strip())
    value=re.sub(r'\.pdf$','',value)
    if not re.fullmatch(r'\d{4}\.\d{4,5}(?:v\d+)?',value): raise ValueError('Use a modern arXiv ID or arxiv.org link.')
    return value

def pace():
    global LAST
    delay=max(0,15-(time.monotonic()-LAST))
    if delay:time.sleep(delay)
    LAST=time.monotonic()

class PoliteRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        # Redirects count as requests too. Keep the same single-connection pace.
        redirected=super().redirect_request(req,fp,code,msg,headers,newurl)
        if redirected is not None:pace()
        return redirected

def request(url):
    pace()
    req=urllib.request.Request(url,headers={'User-Agent':'ResearchPassageReader/1.0','Accept':'text/html,application/pdf','Connection':'close'})
    with urllib.request.build_opener(PoliteRedirect()).open(req,timeout=40) as r:
        data=r.read(30_000_001)
        if len(data)>30_000_000:raise ValueError('Paper exceeds the 30 MB download limit.')
        return data

def metadata(ident):
    soup=BeautifulSoup(request('https://arxiv.org/abs/'+ident),'html.parser')
    def meta(k):return [x.get('content','') for x in soup.select(f'meta[name="{k}"]')]
    titles=meta('citation_title')
    if not titles: raise ValueError('No paper metadata returned by arXiv.')
    licence=next((a.get('href','') for a in soup.select('a[href]') if re.search(r'creativecommons.org/licenses/|arxiv.org/licenses/',a['href'])),'unknown')
    return dict(id=ident,title=titles[0],authors=meta('citation_author'),url='https://arxiv.org/abs/'+ident,licence=licence)

def redistributable(licence):
    return bool(re.search(r'creativecommons\.org/(?:licenses/(?:by|by-sa)/|publicdomain/zero/)',licence))

def chunks(blocks):
    out=[]
    for section,text,page in blocks:
        text=re.sub(r'\s+',' ',text).strip()
        # Remove isolated formula/rendering noise, retain ordinary prose and numbers.
        text=re.sub(r'\\(?:begin|end)\{[^}]+\}',' ',text)
        ws=text.split()
        for i in range(0,len(ws),90):
            part=' '.join(ws[i:i+90])
            if len(part)<35: continue
            out.append(dict(id=f'¶{len(out)+1}',section=section,head=section,text=part,page=page))
    return out

def html_passages(data):
    soup=BeautifulSoup(data,'html.parser')
    for x in soup.select('script,style,nav,footer,.ltx_bibliography,.ltx_note,.ltx_equation,.ltx_equationgroup'): x.decompose()
    article=soup.select_one('article') or soup
    section='Abstract';blocks=[];appendix_count=0
    for node in article.select('h1,h2,h3,h4,h5,p.ltx_p,div.ltx_abstract p'):
        if node.name.startswith('h'):
            heading=node.get_text(' ',strip=True)
            if re.search(r'^References\b|^Bibliography\b',heading,re.I):break
            if re.match(r'^(?:Appendix\s+)?[A-Z](?:[.\s]|$)|^Appendix\b',heading) and node.name in ('h1','h2'):
                appendix_count+=1
                if appendix_count>1:break
            if len(heading)<160:section=heading
        else:
            # selectors can select the same paragraph only once
            blocks.append((section,node.get_text(' ',strip=True),None))
    return chunks(blocks)

def pdf_passages(data):
    from pypdf import PdfReader
    blocks=[];section='Unnumbered text';appendix=None
    for page,p in enumerate(PdfReader(io.BytesIO(data)).pages,1):
        text=p.extract_text() or ''
        lines=text.splitlines();acc=[]
        for line in lines:
            s=line.strip()
            if re.fullmatch(r'References|Bibliography',s,re.I):return chunks(blocks+[(section,' '.join(acc),page)])
            if re.match(r'^\d+(?:\.\d+)*\s+[A-Z]',s) and 3<len(s)<100 and not re.match(r'^\d+\s+(?:arXiv|http)',s):
                if acc:blocks.append((section,' '.join(acc),page));acc=[]
                section=s
            elif re.match(r'^(?:Appendix\s+)?[A-Z]\s+[A-Z]',s) and len(s)<100:
                tag=s.split()[0]
                if appendix and tag!=appendix:return chunks(blocks+[(section,' '.join(acc),page)])
                appendix=tag;section=s
            else:acc.append(s)
        if acc:blocks.append((section,' '.join(acc),page))
    return chunks(blocks)

def fetch_paper(value,research=False):
    ident=paper_id(value)
    with LOCK:
        now=time.monotonic()
        for key in list(CACHE):
            if now-CACHE[key][0]>TTL:del CACHE[key]
        if ident in CACHE:
            result=CACHE[ident][1]
            if not research and not redistributable(result['licence']):raise PolicyError("This paper's licence doesn't let our server load it. Download the PDF from arXiv and drop it here.")
            return result
        result=metadata(ident)
        if not research and not redistributable(result['licence']):raise PolicyError("This paper's licence doesn't let our server load it. Download the PDF from arXiv and drop it here.")
        urls=(['https://arxiv.org/html/'+ident] if ident[:4]>='2301' else ['https://ar5iv.labs.arxiv.org/html/'+ident])
        passages=[];errors=[]
        for url in urls:
            try:passages=html_passages(request(url))
            except (urllib.error.URLError,ValueError) as e:errors.append(type(e).__name__)
        if not passages:
            passages=pdf_passages(request('https://arxiv.org/pdf/'+ident))
            result['format']='PDF';result['extraction_notes']='PDF heading detection is heuristic; page numbers retained.'
        else:result['format']='HTML';result['extraction_notes']='HTML section headings retained; page unavailable.'
        if not passages:raise ValueError('No readable passages. Download a text PDF and use Upload.')
        result['passages']=passages
        stamp=time.monotonic()
        CACHE[ident]=(stamp,result)
        def expire():
            with LOCK:
                if ident in CACHE and CACHE[ident][0]==stamp:del CACHE[ident]
        timer=threading.Timer(TTL,expire);timer.daemon=True;timer.start()
        while len(CACHE)>MAX_CACHE:CACHE.popitem(last=False)
        return result

def warm_samples():
    for ident in ('2201.11903','2305.18290','2305.14314'):
        try:fetch_paper(ident)
        except Exception as e:print('arXiv sample unavailable:',ident,type(e).__name__,flush=True)
