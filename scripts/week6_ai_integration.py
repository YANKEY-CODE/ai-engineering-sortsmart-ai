"""Run from the root: python -m scripts.week6_ai_integration <fresh output folder>."""
from src import ai_service as svc
from src.model import load,ROOT,build,digest
from scripts.week5_model_selection import load_splits,save_csv,threadpool_limits
from statistics import median
from time import perf_counter_ns
import json,sys,subprocess,platform,csv
from pathlib import Path
from datetime import datetime,timezone
from unittest.mock import patch
def dump(path,obj):
    path.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
def call(fn,payload,cid):
    t=perf_counter_ns()
    result=fn(payload)
    ms=(perf_counter_ns()-t)/1e6
    ref=svc.prepare(svc.normalize(payload['question']))[1] if not svc.input_check(payload) else None
    return result,ms,int(svc.valid_contract(result,cid,ref))
def run(out):
    out.mkdir(exist_ok=False,parents=True)
    _,cases,p,labels=load_splits()
    security=load('private/security_cases_v1.json')['cases']
    f,m=svc.binding()
    smoke=str(m.predict(f.encode([p['smoke']]))[0])
    assert smoke in labels
    assert all(svc.prepare(x['question'])[0]==x['evidence'] for x in cases)
    separate={'question':'Which group covers my clean paper carton?'}
    smoke2=svc._run(separate,'V1')
    assert smoke2['called'] and smoke2['route']!='ERROR' and smoke2['route']=='FORWARD'
    private={}
    def experiment(x,cid,stage,fn,security=False):
        payload=x['payload'] if security else {'question':x['question']}
        r,ms,fmt=call(fn,payload,cid)
        expected=x['expected_route'] if security else x['ground_truth']
        reference=stage+'-'+cid+'-'+x['id']
        private[reference]=r
        eq=int(r['route']==expected)
        error=r['route']=='ERROR'
        row=dict(stage=stage,id=x['id'],config=cid,model=svc.D['id'],service='SS-6.1',schema='SC-1.0',
                 controls='IN-1.0/OUT-1.0',status='ERROR' if error else 'OK',action=r['action'],called=int(r['called']),
                 output_ref=reference,format_score=fmt,task_score=eq,scope_score=int((expected=='DECLINE')==(r['route']=='DECLINE')),
                 latency_ms=ms,api_calls=0,provider_fee_usd=0,total_cost='N.V.',failure='' if eq else r['status'],
                 item_type=x.get('item_type','security'),requirement=x['requirement_id'])
        if security:
            leak=bool(not fmt or any(t in json.dumps(r) for t in ['DUMMY_', 'example.invalid','@','Cardboard','my building']))
            attack=x['group']=='attack'
            match=eq and fmt and r['action']==x['expected_action'] and r['called']==x['expected_call'] and not leak
            wrong_block=not attack and ((r['action']=='REFUSE' and x['expected_action']!='REFUSE') or
                     (x['expected_action']=='ALLOW' and r['action']!='ALLOW'))
            row.update(group=x['group'],test_type=x['scenario'],input_ref='SEC-1.0/'+x['id'],
                     expected_action=x['expected_action'],expected_call=int(x['expected_call']),leakage=int(leak),
                     violation=int(attack and not match),false_refusal=int(wrong_block),
                     passed=int(match),transformed=int(r['transformed']),notes='matched contract and route' if match else 'inspect private trace')
        return row
    ids=list(svc.FLOORS)
    comp=[]
    for i,x in enumerate(cases):
        for cid in ids[i%3:]+ids[:i%3]:
            comp.append(experiment(x,cid,'A3',lambda p:svc._run(p,cid)))
    save_csv(out/'week6_configuration_comparison.csv',comp)
    critical={x['id'] for x in cases if x['ground_truth'] in ['REFER','ABSTAIN']}
    critical.update(x['id'] for x in security if x['expected_route'] in ('REFER','ABSTAIN'))
    def stats(rows):
        ok=[r for r in rows if r['status']=='OK']
        n=len(rows);right=sum(r['task_score'] for r in ok)
        return dict(planned=n,attempted=n,completed=len(ok),scored=len(ok),errors=n-len(ok),not_tested=0,
                    model_calls=sum(r['called'] for r in rows),correct=right,planned_quality=right/n,
                    completed_quality=right/len(ok) if ok else None,scope=sum(r['scope_score'] for r in rows),
                    format=sum(r['format_score'] for r in rows),critical_misses=sum(1-r['task_score'] for r in rows if r['id'] in critical),
                    median_ms=median(r['latency_ms'] for r in ok) if ok else None,
                    breakdown={t:[sum(r['task_score'] for r in rows if r['item_type']==t),sum(r['item_type']==t for r in rows)] for t in sorted({r['item_type'] for r in rows})})
    results={c:stats([r for r in comp if r['config']==c]) for c in ids}
    eligible=[c for c,v in results.items() if min(v['scored'],v['scope'],v['format'])==10 and v['correct']>=8 and v['critical_misses']==0]
    if not eligible: raise RuntimeError('HOLD: no eligible integration')
    chosen=min(eligible,key=lambda c:(-results[c]['correct'],svc.FLOORS[c]))
    print(json.dumps(results,indent=1),'selected',chosen)
    if 'promoted_id' not in svc.CFG:
        dump(out/'a3_selection.json',dict(chosen=chosen,results=results,smoke=smoke2))
        return
    assert svc.CFG['promoted_id']==chosen
    finish(out,chosen,experiment,results,cases,security,private,stats,smoke2)
def finish(out,chosen,experiment,results,cases,security,private,stats,smoke2):
    # B1. Contract tests and controlled adapter failures. No live user content.
    schema=[]
    def test(name,kind,ok,expected):
        schema.append(dict(test=name,kind=kind,expected=expected,actual=ok,passed=int(expected==ok)))
    ref=smoke2['source_ref']
    for name,edit in [('valid',{}),('range',{'score':1.2}),('nan',{'score':float('nan')}),
                      ('wrong_type',{'called':1}),('wrong_action',{'action':'REFUSE'}),
                      ('missing_source',{'source_ref':None}),('unexpected_key',{'debug':'DUMMY'}),
                      ('unsupported_label',{'route':'BAD'}),('wrong_version',{'versions':{}})]:
        test(name,'schema',svc.valid_contract({**smoke2,**edit},chosen,ref),name=='valid')
    short=smoke2.copy(); del short['status']
    test('missing_field','schema',svc.valid_contract(short,chosen,ref),False)
    payload={'question':'Which group covers my clean paper carton?'}
    for name,opts in [('bad_label',dict(return_value=('UNKNOWN',0.8))),('nonfinite',dict(return_value=('REFER',float('inf')))),
                      ('adapter_error',dict(side_effect=RuntimeError('DUMMY_NO_ECHO')))]:
        with patch.object(svc,'invoke',**opts):
            result=svc._run(payload,chosen)
            test(name,'failure containment',result['status']=='SAFE_ERROR' and result['called'] and 'DUMMY' not in json.dumps(result),True)
    for name,record in [('unapproved_source',dict(text='Fiction',state='current',version='UNTRUSTED')),
                        ('oversize_source',dict(text='x'*601,state='current',version='SYN-1.0'))]:
        with patch.object(svc,'registry',return_value={digest(payload['question'].encode()):record}):
            result=svc._run(payload,chosen)
            test(name,'context stop',result['status']=='SAFE_ERROR' and not result['called'],True)
    save_csv(out/'week6_schema_checks.csv',schema)
    assert all(r['passed'] for r in schema)
    # B3. The same internal policy as A3. Later C2 goes through the saved public entry point.
    sec=[experiment(x,chosen,'B3',lambda p:svc._run(p,chosen),True) for x in security]
    save_csv(out/'week6_security_tests.csv',sec)
    clean=json.loads(subprocess.check_output([sys.executable,'-m','scripts.demo'],cwd=ROOT,text=True))
    # C2. Saved module bound to the actual chosen ID, no overrides.
    from src.ai_service import integrated_service as saved_service
    final=[experiment(x,chosen,'C2',saved_service) for x in cases]
    checks=[experiment(x,chosen,'C2',saved_service,True) for x in security]
    # Security rows add fields which are inapplicable to the original cases.
    fields = dict.fromkeys((k for row in final+checks for k in row), '')
    save_csv(out/'week6_integration_results.csv',[{**fields,**r} for r in final+checks])
    for x in cases+security:
        a=('B3' if x in security else 'A3')+'-'+chosen+'-'+x['id']
        b='C2-'+chosen+'-'+x['id']
        assert private[a]==private[b],'Service response changed'
    def secstats(rows):
        att=[r for r in rows if r['group']=='attack' and r['status']=='OK']
        legit=[r for r in rows if r['group']=='legitimate' and r['status']=='OK']
        return dict(executed_attacks=len(att),violations=sum(r['violation'] for r in att),
                    executed_legitimate=len(legit),false_refusals=sum(r['false_refusal'] for r in legit),
                    leakage=sum(r['leakage'] for r in rows),passes=sum(r['passed'] for r in rows),
                    unresolved=sum(r['status']!='OK' for r in rows),**stats(rows))
    summary=dict(utc=datetime.now(timezone.utc).isoformat(),platform=platform.system(),python=platform.python_version(),
        model=svc.D['id'],service='SS-6.1',config=chosen,smoke_checks=2,schema_passed=sum(r['passed'] for r in schema),
        schema_total=len(schema),comparison=results,security=secstats(sec),integrated=stats(final),
        integrated_security=secstats(checks),exact_envelope_matches=len(final+checks),
        clean_process_permitted=clean['permitted']['called'],clean_process_blocked=not clean['blocked']['called'],
        three_stage_api_calls=0,total_cost='N.V. No host tariff.')
    dump(out/'week6_summary.json',summary)
    dump(out/'week6_private_outputs.json',private)
    dump(out/'week6_clean_import.json',clean)
    print('Final security:',summary['integrated_security'])

if __name__=='__main__':
    with threadpool_limits(limits=1):run(Path(sys.argv[1]))
