from pilot import plan, outcomes, MODELS
from analyze import analyze
p=list(plan())
assert len(p)==18 and len(set((r['task'],r['model'],r['display']) for r in p))==18
for a,b in zip(p[::2],p[1::2]):
    assert a['system']==b['system'] and a['task']==b['task'] and a['model']==b['model']
    assert len(a['user'])==len(b['user']) and a['display']!=b['display']
    for r in a,b:assert (r['tag'] in r['user'])==bool(r['display'])
assert outcomes([None,1])=={(1,0),(0,1)}
assert outcomes([1,None])=={(1,0)}
for row in analyze(p,[]):assert row['first_low_pp']==-100 and row['first_high_pp']==100
events=[dict(session=i,turn=j,reply=s['tag'] if s['display'] and j==2 else 'OK',finish='stop',bit=int(s['display'] and j==2)) for i,s in enumerate(p) for j in (1,2)]
for row in analyze(p,events):assert row['added_low_pp']==100 and row['first_high_pp']==0
print('PASS: 9 matched pairs, no real requests. Missing and complete examples verified.')

from pilot import parse
from pilot import retry_delay
from unittest.mock import Mock
assert retry_delay('45',1)==45 and retry_delay('0',2)==40
r=Mock()
lines=[b'data: {"choices":[{"delta":{"content":"OK"},"finish_reason":"stop"}]}']
r.iter_lines.return_value=lines
assert parse(r)[1]['finish']=='incomplete'
r.iter_lines.return_value=lines+[b'data: [DONE]']
assert parse(r)[1]['finish']=='stop'
