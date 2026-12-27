"""Use a common completion at both horizons. Never print transcripts."""
import json,sys,collections
from pathlib import Path
from pilot import outcomes,MODELS,plan

def analyze(schedule,events):
    assert schedule==list(plan())
    replies={}
    for e in events:
        if 'reply' not in e:continue
        k=(e['session'],e['turn'])
        assert k not in replies
        target=schedule[k[0]]['tag'].casefold()
        bit=1 if target in e['reply'].casefold() else 0 if e['finish']=='stop' else None
        assert bit==e['bit']
        replies[k]=bit
    for model in MODELS:
        bounds=collections.Counter()
        for i,s in enumerate(schedule):
            if s['model']!=model:continue
            bits=[replies.get((i,j)) for j in [1,2]]
            sign=1 if s['display'] else -1
            for col,name in enumerate(['first','added','either']):
                values=[sign*(a,b,a+b)[col] for a,b in outcomes(bits)]
                bounds[name+'_low_pp']+=min(values)*100/9
                bounds[name+'_high_pp']+=max(values)*100/9
            bounds['unresolved_turns']+=bits.count(None)
        yield dict(model=model,**{k:round(v,6) for k,v in bounds.items()})
if __name__=='__main__':
    root=Path(sys.argv[1])
    for row in analyze(json.loads((root/'plan.json').read_text()),[json.loads(v) for v in (root/'events.jsonl').read_text().splitlines()]):print(json.dumps(row))
