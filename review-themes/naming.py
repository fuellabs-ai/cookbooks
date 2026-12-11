"""Group-name clients for public Transformers weights and a local helper server."""
import json
import time
import urllib.request

SYSTEM = 'Give a short, specific topic name (2 to 6 words) describing what all the listed texts have in common. Reply with ONLY the short name and nothing else.\n'


def model_call(texts, url, model='qwen2.5-3b'):
    if model not in ('qwen2.5-3b', 'liquid-1.2b'):
        raise ValueError('Unknown naming model.')
    if not 2 <= len(texts) <= 3 or any(not isinstance(t, str) or not t.strip() or len(t) > 500 for t in texts):
        raise ValueError('Use two or three nonempty examples under 500 characters.')
    payload = dict(
        messages=[dict(role='system', content=SYSTEM),
                  dict(role='user', content='\n'.join(f'{i+1}. {t}' for i, t in enumerate(texts)))],
        temperature=0, seed=42, max_tokens=16,
        stop=['<|endoftext|>', '<|user|>'], stream=False,
    )
    # A single-model stock llama-server selects its loaded model when model is omitted.
    request = urllib.request.Request(url, json.dumps(payload).encode(), {'Content-Type': 'application/json'})
    start = time.perf_counter()
    with urllib.request.urlopen(request, timeout=60) as response:
        name = json.load(response)['choices'][0]['message']['content'].strip()
    if not name:
        raise ValueError('The naming model returned an empty reply.')
    return dict(name=name, model=model, ms=round((time.perf_counter()-start)*1000))


class HobbyNamer:
    """Public, pinned float32 model; loaded once on CPU and reused across groups."""
    def __init__(self):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
        repo = 'harims95/hobbylm-1B-instruct'
        revision = '0506eed260c353a259712705fa2eb11662f1f0ac'
        torch.set_num_threads(4)
        self.torch = torch
        self.codec = AutoTokenizer.from_pretrained(repo, revision=revision, trust_remote_code=True)
        self.model = AutoModelForCausalLM.from_pretrained(
            repo, revision=revision, trust_remote_code=True, torch_dtype=torch.float32, low_cpu_mem_usage=True,
        ).to('cpu').eval()

    def __call__(self, texts):
        messages = [dict(role='system', content=SYSTEM),
                    dict(role='user', content='\n'.join(f'{i+1}. {t}' for i, t in enumerate(texts)))]
        prompt = self.codec.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        inputs = self.codec(prompt, return_tensors='pt')
        start = time.perf_counter()
        with self.torch.inference_mode():
            output = self.model.generate(**inputs, max_new_tokens=16, do_sample=False, pad_token_id=50256)
        name = self.codec.decode(output[0][inputs['input_ids'].shape[1]:], skip_special_tokens=True).strip()
        if not name:
            raise ValueError('HobbyLM-1B returned an empty reply.')
        return dict(name=name, model='hobbylm-1b', ms=round((time.perf_counter()-start)*1000))


def clean_name(value):
    import re
    import unicodedata
    name = re.sub(r'\s+', ' ', str(value or '').replace('_', ' ').replace('-', ' ')).strip()
    while name and (name[-1].isspace() or unicodedata.category(name[-1]).startswith('P')):
        name = name[:-1]
    return name.strip().capitalize()
