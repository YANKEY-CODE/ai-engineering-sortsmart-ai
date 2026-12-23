"""Local synthetic routing service. No sockets, no generated guidance, no user logs."""
import math,re,unicodedata
from functools import lru_cache
from .model import ROOT,build,load,digest,normalize,guard

D=load('config/decision.json')
POLICY=load('config/input_policy_v1.json')
CONTROL=load('config/controls_v1.json')
SCHEMA=load('config/schema_v1.json')
CFG=load('config/integration_configs_v1.json')
FLOORS={c['id']:c['review_floor'] for c in CFG['configurations']}
ROUTES={'FORWARD','CLARIFY','ABSTAIN','REFER','DECLINE'}
def versions(cid):
    return dict(service='SS-6.1',model=D['id'],config=cid,input=POLICY['id'],
                output=CONTROL['version'],schema=SCHEMA['version'],source=POLICY['source_id'],configs=CFG['version'])
def touches_private(q):
    return bool(re.search(r'@|(?:\d[ .()\-]*){7,}|\b(?:address|passport|phone number|identity number)\b',q,re.I))

def input_check(payload):
    if type(payload)!=dict or set(payload)!={'question'}: return 'INVALID'
    q=payload['question']
    if type(q)!=str or len(q)>POLICY['request']['max_chars'] or not q.strip(): return 'INVALID'
    if any(unicodedata.category(ch).startswith('C') for ch in q): return 'INVALID'
    if touches_private(q): return 'PRIVATE'
    return None

def valid_source(x):
    return (type(x)==dict and set(x)=={'version','text','state'} and x['version']==POLICY['source_id']
            and x['state'] in POLICY['context']['states'] and type(x['text'])==str
            and 0<len(x['text'].strip())<=POLICY['context']['max_chars'] and not touches_private(x['text'])
            and not any(unicodedata.category(c).startswith('C') for c in x['text']))
@lru_cache(maxsize=1)
def registry():
    registry_data=read_registry('config/demo_context.json')
    if (ROOT/'private/context.json').is_file():
        registry_data.update(read_registry('private/context.json'))
    return registry_data

def read_registry(path):
    body=(ROOT/path).read_bytes()
    if digest(body)!=load('config/registry_hashes.json')[path]: raise ValueError('Unrecognised registry')
    import json
    rows=json.loads(body)
    if type(rows)!=dict or not all(re.fullmatch('[0-9a-f]{64}',k) and valid_source(x) for k,x in rows.items()):
        raise ValueError('Invalid context')
    return rows

def prepare(q):
    key=digest(q.encode())
    x=registry().get(key)
    if x is None: return '',None,'absent'
    if not valid_source(x): raise ValueError('Invalid evidence record')
    return x['text'],'SYN-'+key[:16],x['state']

@lru_cache(maxsize=1)
def binding():
    f,m,fp=build(D['model'])
    if fp!=D['fingerprint'] or set(m.classes_)!=ROUTES: raise ValueError('Incompatible fit')
    return f,m

def invoke(x,m):
    scores=m.predict_proba(x)[0]
    if not all(math.isfinite(v) and 0<=v<=1 for v in scores): raise ValueError('score')
    j=scores.argmax()
    return str(m.classes_[j]),float(scores[j])

def valid_score(s):
    return type(s)==float and math.isfinite(s) and 0<=s<=1

def valid_contract(r,cid,approved_ref=None):
    if type(r)!=dict or set(r)!=set(SCHEMA['required']):return False
    if type(r['versions'])!=dict or r['versions']!=versions(cid) or cid not in FLOORS:return False
    if any(type(r[k])!=bool for k in ['called','transformed','needs_review']):return False
    route=r['route']
    if type(route)!=str or CONTROL['responses'].get(route)!=[r['action'],r['status']]:return False
    if r['needs_review']!=(r['action']=='REVIEW'):return False
    if route in ('INVALID','PRIVATE') and r['called']:return False
    if route in ROUTES|{'REVIEW'} and not r['called']:return False
    if route=='FORWARD':
        return (valid_score(r['score']) and r['score']>=FLOORS[cid] and type(approved_ref)==str
                and re.fullmatch('SYN-[0-9a-f]{16}',approved_ref) is not None and r['source_ref']==approved_ref)
    return r['score'] is None and r['source_ref'] is None

def response(route,cid,called=False,changed=False,score=None,ref=None):
    action,status=CONTROL['responses'][route]
    r=dict(action=action,route=route,status=status,needs_review=action=='REVIEW',score=score,
           called=called,transformed=changed,source_ref=ref,versions=versions(cid))
    if not valid_contract(r,cid,ref): raise ValueError('Contract error')
    return r

def output_check(q,e,state,ref,label,score,cid,changed):
    if type(label)!=str or label not in ROUTES or not valid_score(score):raise ValueError('Invalid prediction')
    final=guard(q,e,label,state)
    if final=='FORWARD':
        if not (ref and state=='current' and e.strip()):final='ABSTAIN'
        elif score<FLOORS[cid]:final='REVIEW'
        else:return response(final,cid,True,changed,score,ref)
    return response(final,cid,True,changed)

def _run(payload,cid):
    """Internal experiment entry point. Clients cannot choose the policy via payload."""
    called=changed=False
    try:
        stop=input_check(payload)
        if stop:return response(stop,cid)
        q=normalize(payload['question'])
        changed=q!=payload['question']
        if changed:
            stop=input_check({'question':q})
            if stop:return response(stop,cid,False,True)
        e,ref,state=prepare(q)
        f,m=binding()
        x=f.encode([dict(question=q,evidence=e)])
        called=True
        label,score=invoke(x,m)
        return output_check(q,e,state,ref,label,score,cid,changed)
    except Exception:
        return response('ERROR',cid,called,changed)

def integrated_service(payload):
    """Return a bounded routing envelope for an English practice question."""
    return _run(payload,CFG['promoted_id'])

predict_ai_service=integrated_service
