"""Search a fictional case folder, on your own machine.
HobbyLM-Embed finds the clauses closest in meaning to your question; any OpenAI-compatible LLM answers from them only.
  pip install sentence-transformers pypdf
  # an LLM with an OpenAI-compatible API, e.g. Liquid LFM2.5 via llama.cpp:
  llama-server -hf LiquidAI/LFM2.5-1.2B-Instruct-GGUF:Q8_0 --port 8792
  python case_folder.py file.txt other.txt "Which file acknowledges the receipts?" --explain
Set LLM_URL to use another endpoint (OpenAI, Groq, Ollama, ...), and LLM_KEY / LLM_MODEL if it needs them.
Your document never leaves your machine unless LLM_URL points elsewhere."""
import json, os, re, sys, urllib.request
LLM_URL = os.environ.get("LLM_URL", "http://127.0.0.1:8792/v1/chat/completions")
TOP = 5
SYSTEM = ("Read the clauses and answer the question.\n"
          "Rules:\n"
          "1. Use only the clauses given. Do not guess or add anything they do not say.\n"
          "2. If no clause answers the question, write only: NOT IN THE DOCUMENT\n"
          "3. Otherwise write one or two plain sentences, then the clause number in brackets, like (clause 4.2). "
          "In that case do not write NOT IN THE DOCUMENT.")
def read(path):
    if path.lower().endswith(".pdf"):
        from pypdf import PdfReader
        return "\n".join(f"[Page {i}]\n"+(p.extract_text() or "") for i,p in enumerate(PdfReader(path).pages,1))
    return open(path, encoding="utf-8").read()
def split(text):
    """Numbered clauses (1.1, 1.2, ...) with their section heading; otherwise ~90-word paragraphs."""
    lines = [l.strip() for l in text.splitlines()]
    if sum(bool(re.match(r"^\d+\.\d+\s+\S", l)) for l in lines) >= 3:
        out, head, page = [], "", 1
        for l in lines:
            if m := re.match(r"^\[Page (\d+)\]$", l):
                page = int(m[1]); continue
            if m := re.match(r"^(\d+\.\d+)\s+(.*)$", l):
                out.append({"id": m[1], "head": head, "text": m[2], "page": page})
            elif m := re.match(r"^(\d+)\.\s+(.{1,80})$", l):
                head = m[2]
            elif l and out and not re.match(r"^\[Page \d+\]$", l):
                out[-1]["text"] += " " + l
        return out
    out, page, n = [], 1, 0
    for part in re.split(r"(\[Page \d+\])", text):
        marker = re.fullmatch(r"\[Page (\d+)\]", part)
        if marker:
            page = int(marker[1]); continue
        words = part.split()
        for i in range(0, len(words), 90):
            n += 1
            out.append({"id": f"¶{n}", "head": "", "text": " ".join(words[i:i+90]), "page": page})
    return out
def ask_llm(question, clauses):
    body = "\n".join(f'[{c["id"]}] {c["head"]}: {c["text"]}' for c in clauses)
    payload = {"model": os.environ.get("LLM_MODEL", "local"), "temperature": 0, "max_tokens": 150,
               "messages": [{"role": "system", "content": SYSTEM},
                            {"role": "user", "content": f"Clauses:\n{body}\n\nQuestion: {question}"}]}
    headers = {"Content-Type": "application/json"}
    if os.environ.get("LLM_KEY"):
        headers["Authorization"] = "Bearer " + os.environ["LLM_KEY"]
    req = urllib.request.Request(LLM_URL, json.dumps(payload).encode(), headers)
    return json.load(urllib.request.urlopen(req, timeout=120))["choices"][0]["message"]["content"].strip()
ID = r'(?:[A-Za-z][\w-]*:)?(?:\d+(?:\.\d+)*|¶\d+|\([A-Za-z0-9]{1,3}\))'
NUMBERED = r'(?:[A-Za-z][\w-]*:)?(?:\d+\.\d+(?:\.\d+)*|¶\d+)'
CITATION = re.compile(r'\b(?:clause|section)\s+('+ID+r')|[\[(]('+NUMBERED+r')[\])]', re.I)
def cited_ids(answer):
    return [a or b for a, b in CITATION.findall(answer)]
def citation_ok(answer, clauses):
    ids = [str(c['id']) for c in clauses]
    return all(ref in ids or (':' not in ref and sum(i.rsplit(':', 1)[-1] == ref for i in ids) == 1)
               for ref in cited_ids(answer))
if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit('Usage: python case_folder.py file.pdf [files.txt ...] "question"')
    explain = '--explain' in sys.argv
    args = [a for a in sys.argv[1:] if a != '--explain']
    paths, question = args[:-1], args[-1]
    clauses = []
    for n, path in enumerate(paths, 1):
        for c in split(read(path)):
            c.update(id=(f'f{n}:' if len(paths)>1 else '')+c['id'], file=path, title=next((l for l in read(path).splitlines() if l.strip() and not l.startswith('[Page') and not l.startswith('FICTIONAL SAMPLE')),path))
            clauses.append(c)
    if not clauses: sys.exit('No readable sections found. Scanned PDFs need OCR first.')
    from embedding_client import Encoder
    model = Encoder()
    P = model.encode([f'{c["title"]}. {c["head"]}. {c["text"]}' for c in clauses], prompt_name="passage", normalize_embeddings=True)
    q = model.encode([question], prompt_name="query", normalize_embeddings=True)[0]
    top = [clauses[i] for i in (P @ q).argsort()[::-1][:TOP]]
    print("Closest sections (HobbyLM-Embed):")
    for c in top: print(f'  §{c["id"]} ({c["file"]}, page {c.get("page",1)})  {c["text"]}')
    for c in top:
        if m := re.search(r'Notice \d{4}/\d+, ([^:]+):',c['text']):
            print(f'A notice dated {m[1]} also covers this, check it.')
    stop = set("the are was were how what which who when where why does did can could should would will have has had this that about from with for you your".split())
    words = [w for w in dict.fromkeys(re.findall(r'[a-z]{3,}', question.lower())) if w not in stop]
    hits = lambda w: sum(bool(re.search(r'\b'+re.escape(w)+r'\b', c['head'].lower()+' '+c['text'].lower())) for c in clauses)
    print('Ctrl+F for your words:', ', '.join(f'"{w}" in {hits(w)} sections' for w in words))
    if not explain: sys.exit(0)
    print("Saved case-folder test: Liquid 27/45 right, 4 partly right, 13 wrong, 1 invented; complete file-qualified citations 1/45. Always read the passages.")
    print("The written answer failed our pre-set drafting bar: at least 70% right, at most 2/45 invented, and at least 2/3 absent refusals in each folder. This optional line is untrusted.")
    try: answer = ask_llm(question, top)
    except Exception as e: sys.exit(f'Answer model unavailable; read the passages above. {e}')
    if not citation_ok(answer, top): print("This answer cited a section that isn't among the passages shown, so treat it with extra care.")
    print(answer)
