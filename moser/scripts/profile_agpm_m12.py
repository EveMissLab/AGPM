"""Optional environment-dependent wall-clock profile; NOT canonical evidence.

Three strategies receive exactly the same source task. Separately measure:
certificate production (includes strategy search), independent verification,
UTF-8 serialization, full pipeline, and *cached* FM core replay excluding
certificate generation/checking. Cached-core timings are NOT proof runtimes.
"""
from __future__ import annotations
import argparse, json, platform, statistics,sys,time
from pathlib import Path
from fractions import Fraction as F
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.m1_formula import Band
from eml_t2a.agpm.m3_types import PiMicroCell
from eml_t2a.agpm.m5_search import LinearBound
from eml_t2a.agpm.m10_tree import make_m10_certificate
from eml_t2a.agpm.m10_checker import verify_m10_certificate,_input,_run_one
from eml_t2a.agpm.m11_planner import make_m11_certificate
from eml_t2a.agpm.m11_checker import verify_m11_certificate
from eml_t2a.agpm.m12_cost_audit import canonical

def L(a,b=0,r='le'):return LinearBound(tuple(F(x) for x in a),F(b),r)
OPT3=(L((1,-1,-1,-1,-1),1,'lt'),L((-1,1,1,-1,1)),
      L((-1,2,0,1,1),-1),L((0,-2,1,1,-2)),L((1,-1,1,0,1),1,'lt'))
TASK={'base_axes':((F(1),F(2)),)*2,'fiber_intervals':((F(0),F(1)),)*3,
      'cells':(PiMicroCell((F(0),F(0)),0,0,0,2,0),),
      'constraints':OPT3,'prefix':'EEE','mode':'PROJECT','depth':1,'pi_terms':12}
FORM=Band(0,F(0),F(4))

def _measure_ns(fn):
    start=time.perf_counter_ns();v=fn();return time.perf_counter_ns()-start,v

def _stats(values):
    ordered=sorted(values)
    return {'samples_ns':[int(x) for x in values],
            'median_ns':int(statistics.median(values)),
            'min_ns':min(values),'max_ns':max(values),
            'p95_nearest_rank_ns':ordered[(95*len(ordered)+99)//100-1]}

def run(repetitions=7, output=None):
    if type(repetitions) is not int or not 3<=repetitions<=101:
        raise ValueError('sample count must be 3..101')
    funcs={
        'DIRECT':lambda:make_m11_certificate(FORM,**TASK,policy='DIRECT',probe_limit=1,reuse_horizon=16),
        'BUDGETED':lambda:make_m11_certificate(FORM,**TASK,policy='BUDGETED',probe_limit=4,reuse_horizon=16),
        'EXHAUSTIVE':lambda:make_m10_certificate(FORM,**TASK),
    }
    validators={'DIRECT':verify_m11_certificate,'BUDGETED':verify_m11_certificate,
                'EXHAUSTIVE':verify_m10_certificate}
    docs={n:fn() for n,fn in funcs.items()}
    if not all(validators[n](docs[n]).accepted for n in funcs):
        raise RuntimeError('reference certificate failed independent checker')
    src=docs['DIRECT']['source']
    if any(doc['source']!=src for doc in docs.values()):raise RuntimeError('different source tasks')
    box,iv,rows=_input(src)
    plans={name:tuple(doc['selected_order'] if name=='EXHAUSTIVE' else
                       doc['selection']['selected_order'])
           for name,doc in docs.items()}
    if any(not plan for plan in plans.values()):raise ValueError('all 3 plans must have successful selected orders')
    for n in funcs:
        funcs[n]()
        validators[n](docs[n])
        canonical(docs[n])
        _run_one(rows,iv,TASK['prefix'],plans[n],len(box))
    measurements={}
    for name in ('DIRECT','BUDGETED','EXHAUSTIVE'):
        producer=funcs[name];checker=validators[name];doc=docs[name]
        record={key:[] for key in ('producer','checker','serializer','end_to_end','cached_core_without_certificate')}
        for i in range(repetitions):
            dt, v = _measure_ns(producer)
            record['producer'].append(dt)
            dt, check = _measure_ns(lambda:checker(doc))
            if not check.accepted:raise RuntimeError('checker rejected during profile')
            record['checker'].append(dt)
            dt, raw = _measure_ns(lambda:canonical(doc));record['serializer'].append(dt)
            if not raw:raise RuntimeError('empty serialized document')
            dt, core = _measure_ns(lambda:_run_one(rows,iv,TASK['prefix'],plans[name],len(box)))
            record['cached_core_without_certificate'].append(dt)
            dt, triple = _measure_ns(lambda:_pipeline(producer,checker))
            record['end_to_end'].append(dt)
        measurements[name]={k:_stats(values) for k,values in record.items()}
        measurements[name]['certificate_bytes']=len(canonical(doc))
        measurements[name]['selected_order']=list(plans[name])
        measurements[name]['all_independent_certificates_valid']=True
    out={'schema':'agpm-m12-noncanonical-observation-v1',
         'status':'ENVIRONMENT_SPECIFIC_EXPLORATORY_TIMING_NO_PROOF',
         'repetitions':repetitions,
         'environment':{'python':sys.version.split()[0],'platform':platform.platform(),
                        'machine':platform.machine(),'implementation':platform.python_implementation()},
         'scope':'ONE_SYNTHETIC_RATIONAL_AFFINE_TASK_NOT_GENERAL_PERFORMANCE',
         'source_digest_sha256':__import__('hashlib').sha256(canonical(src)).hexdigest(),
         'timings':measurements,'time_units':'nanoseconds',
         'cached_core_excludes_cert_generation_and_checking':True,
         'end_to_end_includes_producer_checker_serializer':True,
         'no_universal_speedup_inference':True,'rh_proved':False}
    if output:
        target=Path(output);target.parent.mkdir(parents=True,exist_ok=True)
        target.write_text(json.dumps(out,indent=2,sort_keys=True,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps({
         'scope':out['scope'],'python':out['environment']['python'],
         'results_ms':{n:{k:round(v[k]['median_ns']/1_000_000,4) for k in
                   ('producer','checker','serializer','end_to_end','cached_core_without_certificate')}
                   for n,v in measurements.items()},
         'note':'observational medians only; not canonical proof or universal speedup'},
          indent=2,ensure_ascii=False))
    return out

def _pipeline(producer,checker):
    doc=producer()
    r=checker(doc)
    if not r.accepted:raise RuntimeError('independent verification failure')
    return canonical(doc)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--repetitions',type=int,default=7)
    parser.add_argument('--out',type=str,default=None)
    args=parser.parse_args();run(args.repetitions,args.out)
