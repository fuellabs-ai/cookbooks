"""Deterministic theme clustering, shared by the Python cookbooks and JS implementation."""
import numpy as np

METHOD = 'a'
SEED = 42
RESTARTS = 10
MAX_ITER = 100


def normalize(vectors):
    x = np.asarray(vectors, dtype=np.float64)
    if x.ndim != 2 or not len(x) or not np.isfinite(x).all():
        raise ValueError('Use a nonempty matrix of finite vectors.')
    lengths = np.linalg.norm(x, axis=1, keepdims=True)
    return x / np.where(lengths > 0, lengths, 1)


def agglomerate(vectors, k, ward=False):
    x = normalize(vectors)
    n = len(x)
    if not 1 <= k <= n: raise ValueError('Invalid group count.')
    dots = x @ x.T
    norms = (x*x).sum(axis=1)
    d = np.maximum(0, (norms[:,None]+norms[None,:]-2*dots)/2) if ward else 1-dots
    sizes = np.ones(n, dtype=int)
    groups = [[i] for i in range(n)]
    active = list(range(n))
    while len(active) > k:
        # Lower-triangle pair order matches JavaScript: i ascending, then j ascending.
        ai, bj = np.tril_indices(len(active), -1)
        distances = d[np.asarray(active)[ai], np.asarray(active)[bj]]
        pick = int(np.argmin(distances)); a, b = active[ai[pick]], active[bj[pick]]
        na, nb, dab = sizes[a], sizes[b], d[a,b]
        for c in active:
            if c in (a,b): continue
            if ward:
                value=((na+sizes[c])*d[a,c]+(nb+sizes[c])*d[b,c]-sizes[c]*dab)/(na+nb+sizes[c])
            else: value=(na*d[a,c]+nb*d[b,c])/(na+nb)
            d[b,c]=d[c,b]=value
        groups[b].extend(groups[a]);sizes[b]+=sizes[a];active.remove(a)
    labels=np.empty(n,dtype=int)
    for label, group in enumerate(sorted((sorted(groups[i]) for i in active),key=lambda g:(-len(g),g[0]))): labels[group]=label
    return labels


def random32(seed):
    state=seed & 0xffffffff
    def draw():
        nonlocal state
        state=(state+0x6d2b79f5)&0xffffffff
        t=state
        t=((t^(t>>15))*(t|1))&0xffffffff
        t ^= (t+(((t^(t>>7))*(t|61))&0xffffffff))&0xffffffff
        return ((t^(t>>14))&0xffffffff)/4294967296
    return draw


def spherical(vectors,k):
    x=normalize(vectors);n=len(x)
    if not 1 <= k <= n: raise ValueError('Invalid group count.')
    best=None;best_score=-float('inf')
    for restart in range(RESTARTS):
        draw=random32(SEED+restart);chosen=[int(draw()*n)]
        while len(chosen)<k:
            distance=np.maximum(0,1-(x@x[chosen].T).max(axis=1));distance[chosen]=0
            target=draw()*float(distance.sum());total=0;pick=None
            for i,w in enumerate(distance):
                total+=float(w)
                if w>0 and total>target:pick=i;break
            if pick is None:pick=next(i for i in range(n) if i not in chosen)
            chosen.append(pick)
        centroids=x[chosen].copy();previous=None
        for _ in range(MAX_ITER):
            similarities=x@centroids.T;labels=similarities.argmax(axis=1);sizes=np.bincount(labels,minlength=k)
            for empty in np.where(sizes==0)[0]:
                assigned=similarities[np.arange(n),labels]
                candidates=[i for i in range(n) if sizes[labels[i]]>1]
                point=min(candidates,key=lambda i:(assigned[i],i));sizes[labels[point]]-=1;labels[point]=empty;sizes[empty]+=1
            new=normalize(np.asarray([x[labels==j].sum(axis=0) for j in range(k)]))
            unchanged=previous is not None and np.array_equal(previous,labels)
            previous=labels.copy();centroids=new
            if unchanged:break
        score=float(np.sum(x*centroids[labels]))
        if score>best_score+1e-12:best,best_score=labels.copy(),score
    groups=sorted((np.where(best==i)[0].tolist() for i in range(k)),key=lambda g:(-len(g),g[0]))
    result=np.empty(n,dtype=int)
    for i,g in enumerate(groups):result[g]=i
    return result


def cluster(vectors,k,method=None):
    method=method or METHOD
    if method=='a':return agglomerate(vectors,k,ward=True)
    if method=='b':return spherical(vectors,k)
    if method=='c':return agglomerate(vectors,k)
    raise ValueError('No clustering method has been locked.')
