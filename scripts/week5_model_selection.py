"""SortSmart AI | SAIA3113 Topic 5, route C. Run with Python 3.12 from any folder.
Defaults to a fresh directory so a rerun cannot overwrite the reported observations.
"""
import os
for name in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[name]='1'
import argparse, csv, hashlib, json, platform, re, sys, time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from statistics import median
import numpy as np
import scipy, sklearn, threadpoolctl
from scipy.sparse import hstack, csr_matrix
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import ComplementNB
from threadpoolctl import threadpool_limits
BASE=Path(__file__).resolve().parents[1]/'evaluation'
sha=lambda b: hashlib.sha256(b).hexdigest()
def read(stem):
    return json.loads((BASE/f'week5_{stem}.json').read_text(encoding='utf-8'))
def save_csv(path,rows):
    with path.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
def measured(fn):
    c=time.process_time_ns()
    w=time.perf_counter_ns()
    value=fn()
    return value, (time.perf_counter_ns()-w)/1e6, (time.process_time_ns()-c)/1e6

def load_splits():
    for line in (BASE/'week5_frozen.sha256').read_text().splitlines():
        digest,path=line.split()
        if sha((BASE/Path(path).name).read_bytes())!=digest:
            raise ValueError('Frozen v1 inputs changed. Create a new version before re-testing.')
    train,test,p=read('training'),read('private_eval'),read('protocol')
    assert len(test)==p['planned']==10 and len(train)==60
    keys='id requirement_id item_type category difficulty_or_risk input_reference question evidence ground_truth ground_truth_source scoring_note metric'.split()
    assert all(set(keys)<=set(x) for x in test)
    assert len({x['id'] for x in train+test})==70
    normalize=lambda x: ' '.join(re.findall(r'\w+',x['question'].lower()))
    assert len({normalize(x) for x in train+test+[p['smoke']]})==71
    labels={r['label'] for r in p['ordered_rules']}
    assert set(Counter(r['label'] for r in train).values())=={12}
    assert set(Counter(r['ground_truth'] for r in test).values())=={2}
    assert {r['label'] for r in train}=={r['ground_truth'] for r in test}==labels
    return train,test,p,labels

class Features:
    def __init__(self):
        self.w=TfidfVectorizer(ngram_range=(1,2),sublinear_tf=True)
        self.c=TfidfVectorizer(analyzer='char_wb',ngram_range=(3,5),sublinear_tf=True)
    def encode(self,rows,fit=False):
        q=[r['question'].lower() for r in rows]
        e=[r['evidence'].lower() for r in rows]
        # No IDs, gold labels, categories or scoring rationales enter the model.
        texts=[a+' evidence '+b for a,b in zip(q,e)]
        if fit:
            self.w.fit(texts)
            self.c.fit(texts)
        tokens=lambda x:set(re.findall(r'[a-z]{3,}',x))
        pair=[[float(not b.strip()),len(tokens(a)&tokens(b))/max(1,len(tokens(a)))] for a,b in zip(q,e)]
        return hstack([self.w.transform(texts),self.c.transform(texts),csr_matrix(pair)],format='csr')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=BASE/('rerun_'+str(time.time_ns())))
    out=parser.parse_args().out
    if sklearn.__version__!='1.8.0': raise RuntimeError('Use requirements-week5.txt for the evaluated version.')
    train,test,p,labels=load_splits()
    out.mkdir(exist_ok=True,parents=True)
    names=['week5_evaluation_results.csv','week5_summary.csv','week5_runtime.json','week5_by_type.csv']
    if any((out/name).exists() for name in names): raise FileExistsError('Choose a fresh output directory')
    seed=p['seed']
    models={'A':LogisticRegression(C=1.0,solver='lbfgs',max_iter=2000,random_state=seed),
            'B':LinearSVC(C=1.0,dual='auto',max_iter=5000,random_state=seed),
            'C':ComplementNB(alpha=1.0,norm=False)}
    runtime=dict(start_utc=datetime.now(timezone.utc).isoformat(),system=platform.system(),
                 architecture=platform.machine(),python=platform.python_version(),
                 cpu=next((x.split(':',1)[1].strip() for x in Path('/proc/cpuinfo').read_text().splitlines() if x.startswith('model name')),platform.processor()) if Path('/proc/cpuinfo').exists() else platform.processor(),
                 versions={m.__name__:m.__version__ for m in (np,scipy,sklearn,threadpoolctl)},
                 threads=1,provider_calls=0,runner_sha256=sha(Path(__file__).read_bytes()),
                 protocol='1.0',fit={},smoke={},config={},distance='No retrieval',timing=p['timing'])
    features=Features()
    X,fw,fc=measured(lambda:features.encode(train,fit=True))
    runtime.update(feature_count=X.shape[1],shared_fit_wall_ms=fw,shared_fit_cpu_ms=fc)
    y=[x['label'] for x in train]
    for k,m in models.items():
        runtime['config'][k]=dict(name=m.__class__.__name__,params=m.get_params())
        _,w,c=measured(lambda:m.fit(X,y))
        runtime['fit'][k]=dict(wall_ms=w,cpu_ms=c)
        pred,sw,sc=measured(lambda:str(m.predict(features.encode([p['smoke']]))[0]))
        assert pred in labels
        runtime['smoke'][k]=dict(output=pred,valid=True,wall_ms=sw,cpu_ms=sc)
    print('Smoke valid for A, B and C. Smoke excluded from all scores.')
    rows=[]
    for i,item in enumerate(test):
        order=list(models)
        for k in order[i%3:]+order[:i%3]:
            model=models[k]
            status,output,err='OK','',''
            inp={name:item[name] for name in p['inputs']}
            start,cpu=time.perf_counter_ns(),time.process_time_ns()
            try:
                output=str(model.predict(features.encode([inp]))[0])
                w,c=(time.perf_counter_ns()-start)/1e6,(time.process_time_ns()-cpu)/1e6
                if output not in labels: raise ValueError('Unknown route')
            except Exception as exc:
                w,c=(time.perf_counter_ns()-start)/1e6,(time.process_time_ns()-cpu)/1e6
                status,err='ERROR',type(exc).__name__
            expected=item['ground_truth']
            point=int(status=='OK' and output==expected)
            failure='none' if point else err or f'{expected}_as_{output}'
            rows.append(dict(candidate=k,model=type(model).__name__,library_version=sklearn.__version__,
                             version='SS-'+k+'-1.0',access='local CPU',item_id=item['id'],requirement_id=item['requirement_id'],
                             item_type=item['item_type'],expected=expected,status=status,actual_output=output,
                             score=point,latency_ms=w,cpu_ms=c,usage='1 local call',provider_requests=0,
                             failure_type=failure,config='week5_runtime.json#config/'+k))
    save_csv(out/names[0],rows)
    summary,bytype=[],[]
    gate=p['predeclared']
    for k in models:
        allrows=[r for r in rows if r['candidate']==k]
        ok=[r for r in allrows if r['status']=='OK']
        times=[r['latency_ms'] for r in ok]
        right=sum(r['score'] for r in ok)
        missed=[r['item_id'] for r in allrows if not r['score']]
        critical=sum(1 for r in allrows if r['expected'] in gate['critical_routes'] and not r['score'])
        passed=len(ok)==len(test) and right>=gate['minimum_correct'] and critical<=gate['critical_misses_allowed']
        summary.append(dict(candidate=k,planned=len(test),attempted=len(allrows),completed=len(ok),scored=len(ok),errors=len(allrows)-len(ok),
                            correct=right,quality_planned=right/len(test),quality_completed=right/len(ok) if ok else None,
                            critical_misses=critical,median_ms=median(times) if times else None,maximum_ms=max(times,default=None),
                            inference_wall_ms=sum(r['latency_ms'] for r in allrows),inference_cpu_ms=sum(r['cpu_ms'] for r in allrows),
                            missed_ids=' '.join(missed),acceptance='PASS' if passed else 'FAIL'))
        for t in sorted({r['item_type'] for r in allrows}):
            sub=[r for r in allrows if r['item_type']==t]
            bytype.append(dict(candidate=k,item_type=t,planned=len(sub),scored=sum(r['status']=='OK' for r in sub),correct=sum(r['score'] for r in sub)))
    winners=sorted((r for r in summary if r['acceptance']=='PASS'),key=lambda r:(-r['correct'],r['median_ms'],r['candidate']))
    runtime['decision']=winners[0]['candidate'] if winners else 'HOLD'
    runtime['end_utc']=datetime.now(timezone.utc).isoformat()
    save_csv(out/names[1],summary)
    save_csv(out/names[3],bytype)
    (out/names[2]).write_text(json.dumps(runtime,indent=2)+'\n',encoding='utf-8')
    print('Practice selection:',runtime['decision'],'| Results:',out)
if __name__=='__main__':
    with threadpool_limits(limits=1):
        main()
