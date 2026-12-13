import prompts,qa,os,time,json,sys
from common import sha,count,dump,Path
from construct import allowed
def sign(files):
    return {s:sha(Path(s).read_text()) for s in files}
model=dict(model='Qwen/Qwen3-4B-Instruct-2507-FP8',revision='8591804019c8b22094c3b5b4454e0edc05dffc98',weight_sha256='b6154d74332140fd6dfbfbe70bbb3650dd6955861132bd59dda6789e6322b485',tokenizer_sha256=sha(Path('tokenizer.json').read_text()),docker_sha256='2a6de0b03f973f931bcc072e517d94ae6048545a317d8b93ddd75ccaa9144a07',hardware='personal DGX Spark GB10',seed=17,temperature=0,roles=['constructor','online_audit','QA','supplemental_offline_audit'],prefix_cache=True)
ps={k:getattr(prompts,k) for k in dir(prompts) if k.isupper()}
ps['QA']=qa.P6
config=dict(state='strict_text',unit='date included within each generated record; UTF-8 line + LF',old_targets='entire unchanged serialized lines, automatic identity only for same lines',new_targets='one generated proposition with report date and primary turn; possible compound propositions',modeled_cost='tokens per line plus LF; recheck concatenated',B=1000,F=None,policy='uniform max row coverage then min cost',fallback='B direct retains prior and appends whole source records that fit. F failed cover retains best admitted plus missed source turns without coverage credit.',signature='signatures.py triage, conflict removed from provisional merges',verifier='V3 one wave, two batches x12, 4 backup atoms, no retries. Same model, separate call. Unknown edges excluded.',limits=dict(input_plus_output=32720,atoms=24,initial_merges=8,additional=2,groups=2,group_size=4,neighbors=5,stage1=1450,stage2=420,verification=384,direct_B=1580,direct_F=1800,qa=64),pricing='C2 sum, D2 anchor, S2 lexical topic similarity; prices hidden',time_limit_per_solve=10,unit_of_analysis='conversation',hypothesis='Group pricing improves retention or storage over equally bounded lexical grouping and a single joint call. Reject adoption without consistent quality or cost benefit. Favor simpler method under uncertainty.',seed=17)
files=['grammar.py','chain.py','signatures.py','prompts.py','optimize.py','construct.py','common.py','qa.py','scorer.py','qa_summary.py','data_manifest.json','split_manifest.json','exposure_manifest.json','ledger/freeze.json','ledger/conv-41-pilot.json']
if len(sys.argv)==1:
    dump('model_manifest.json',model)
    dump('prompt_manifest.json',{k:dict(text=v,sha256=sha(v)) for k,v in ps.items()})
    dump('resolved_config.yaml',config)
    inputs={c.stem:[count(allowed('',s)) for s in json.loads(c.read_text())] for c in Path('inputs').glob('*.json')}
    p=inputs['conv-41'][:3]
    dump('resource_plan.json',dict(session_prompt_tokens_before_instructions_and_prior=inputs,pilot=dict(nominal_constructor=36,maximum_verifier=24,max_decode_budget=3*(3*(1580+1800)+4*1450+2*420+8*384),rough_input_budget_including_estimated_priors=sum(p)*12+36*1200+24*2200),policy='local only; no billed model API; exact shared prompts once per previous hash/session; concurrency <=32 pilot 8; context 32768',time=time.time(),hashes=sign(files)))
else:
    assert len(sys.argv)==4
    arms=sys.argv[1].split(',');tr=['B','F']
    split=json.load(open('split_manifest.json'))
    dry=[]
    for c in split['eval']:
        sessions=json.load(open('inputs/'+c+'.json'))
        for arm in arms:
            for track in tr:
                logs=[json.loads(p.read_text()) for p in Path('dev').glob('*/'+arm+'_'+track+'/*.json')]
                if not logs:raise RuntimeError('no development trace '+arm+' '+track)
                n=len(sessions); ratio=n/len(logs)
                dry.append(dict(conv=c,arm=arm,track=track,sessions=n,observed_source_tokens=sum(count(allowed('',s)) for s in sessions),projected_input=round(sum(r['in_tokens'] for l in logs for r in l['calls'])*ratio),projected_output=round(sum(r['out_tokens'] for l in logs for r in l['calls'])*ratio),projected_calls=round(sum(len(l['calls']) for l in logs)*ratio)))
    dump('frozen_evaluation_manifest.json',dict(arms=arms,tracks=tr,hashes=sign(files+['prompt_manifest.json','resolved_config.yaml','model_manifest.json','blind.py']),date=time.time(),development_decision=sys.argv[2],margins=sys.argv[3],projections_from_development_per_update=dry,endpoint_QA_calls=len(arms)*2*1489,maximum_QA_decode=64*len(arms)*2*1489,workers=32))
