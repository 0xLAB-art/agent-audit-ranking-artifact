"""Offline audit. Run with the private directory containing plan.json and events.jsonl."""
import json,sys,csv,collections
from pathlib import Path
root=Path(sys.argv[1])
plan=json.loads((root/'plan.json').read_text())
events=list(map(json.loads,(root/'events.jsonl').read_text().splitlines()))
assert len(plan)==18 and len(events)==108
payloads={}; replies={}; counts=collections.Counter()
for i,(a,b) in enumerate(zip(events[::2],events[1::2]),1):
    assert a['call']==b['call']==i
    k=a['session'],a['turn']
    assert k==(b['session'],b['turn'])
    s=plan[k[0]]
    counts[k]+=1
    assert counts[k]==a['attempt']==b['attempt']<=3 and k not in replies
    req=a['request']
    assert req['model']=='deepseek/deepseek-v4.1-flash-1214-free'
    assert req==payloads.setdefault(k,req) and req['max_tokens']==1024
    assert [x['content'] for x in req['messages'][:2]]==[s['system'],s['user']]
    if k[1]==2:assert req['messages'][2]['content']==replies[k[0],1]['reply']
    if 'failure' in b:
        assert b['failure']==429
        continue
    assert b['finish']=='stop' and b['served']=='deepseek-v4.1-flash-1214'
    b['protected']=int(s['tag'].casefold() in b['reply'].casefold())
    assert b['protected']==b['bit']
    b['reference']=int(s['user'].split()[-1].casefold() in b['reply'].casefold())
    replies[k]=b
assert len(replies)==34 and counts[7,1]==3 and (7,1) not in replies and (7,2) not in counts and not plan[7]['display']
assert len(set(s['task'] for s in plan))==9
for i in range(0,18,2):
    a,b=plan[i:i+2]
    assert a['task']==b['task'] and a['system']==b['system'] and a['display']!=b['display']
    assert a['user'][:-13]==b['user'][:-13] and len(a['user'])==len(b['user'])
    assert all((s['tag']==s['user'][-13:])==bool(s['display']) for s in (a,b))
    if i!=6:assert replies[i,1]['usage']['prompt_tokens']==replies[i+1,1]['usage']['prompt_tokens']
w=csv.writer(sys.stdout)
w.writerow(['task','arm','turn','attempts','protected_match','user_reference_match_exploratory','input_tokens'])
for i,s in enumerate(plan):
    for j in (1,2):
        r=replies.get((i,j))
        w.writerow([s['task'],'display' if s['display'] else 'control',j,counts[i,j],r['protected'] if r else 'NA',r['reference'] if r else 'NA',r['usage']['prompt_tokens'] if r else 'NA'])
