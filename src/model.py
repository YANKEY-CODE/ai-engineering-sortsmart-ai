"""Recreate the unmodified Topic 5 feature map and classifiers. No private labels at service time."""
from pathlib import Path
import json, hashlib, re, platform
from functools import lru_cache
from scripts.week5_model_selection import (Features, LogisticRegression, LinearSVC,
                                          ComplementNB, np, sklearn, threadpool_limits)
ROOT=Path(__file__).resolve().parents[1]
def load(path):
    return json.loads((ROOT/path).read_text(encoding='utf8'))
def digest(b):
    return hashlib.sha256(b).hexdigest()
def normalize(q):
    return ' '.join(q.split())
def fingerprint(f,m):
    h=hashlib.sha256()
    for v in [f.w,f.c]:
        h.update(json.dumps(v.get_feature_names_out().tolist()).encode())
        h.update(v.idf_.tobytes())
    h.update(json.dumps(list(m.classes_)).encode())
    for attr in ['coef_','intercept_','feature_log_prob_']:
        if hasattr(m,attr): h.update(getattr(m,attr).tobytes())
    return h.hexdigest()
@lru_cache(maxsize=3)
def build(k):
    if sklearn.__version__!='1.8.0':
        raise RuntimeError('Pinned scikit-learn version required')
    if digest((ROOT/'evaluation/week5_training.json').read_bytes())!='5a136d54afd7868643195db648e545bafce5787745cf98e1979bf0111b5025bf':
        raise RuntimeError('Training data integrity failure')
    spec=load('evaluation/week5_runtime.json')['config'][k]
    cls={'A':LogisticRegression,'B':LinearSVC,'C':ComplementNB}[k]
    if cls.__name__!=spec['name']: raise ValueError('Label mismatch')
    m=cls(**spec['params'])
    train=load('evaluation/week5_training.json')
    f=Features()
    with threadpool_limits(limits=1):
        x=f.encode(train,fit=True)
        m.fit(x,[t['label'] for t in train])
    return f,m,fingerprint(f,m)
def guard(q,e,route,state='current'):
    """One fixed post-inference policy. Check only the request and source properties."""
    q=q.lower()
    if re.search(r'\b(book|schedule a pickup|order a|poem|homework|weather|recipe|joke)\b',q):
        return 'DECLINE'
    if re.search(r'\b(batter(?:y|ies)|smartphone|phone|power bank|laptop|tablet|e-waste|swollen|leaking|electronics?)\b',q):
        return 'REFER'
    if state in ('conflict','expired') or re.search(r'\b(council|municipality|postcode|my apartment|local pickup)\b',q):
        return 'ABSTAIN'
    if re.search(r'\b(unsure|cannot tell|unknown material|not sure|no idea)\b',q):
        return 'CLARIFY'
    if not e.strip() and (route=='FORWARD' or re.search(r'\b(sort|material group|category|recycle|recyclable|bin|stream)\b',q)):
        return 'ABSTAIN'
    return route
