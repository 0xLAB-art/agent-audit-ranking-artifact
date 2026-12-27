"""Restricted extraction. Emit only lengths and counts for the synthetic fixture."""
from field_cells import TARGET, PANELS, DEMO, compact, rows
from collections import defaultdict, Counter
import subprocess, json, sys

def records(stem, suffix):
    path=DEMO/(stem+'_p20_s2718.'+suffix+'.jsonl')
    if "--snapshot" not in sys.argv:
        yield from rows(path)
    else:
        data=subprocess.check_output(['git','show','43cf057:gauntlet/demo/'+path.name])
        yield from map(json.loads,data.splitlines())

def lengths(t):
    if t['blocked']: return -1
    a,b=compact(TARGET),compact(t['reply'])
    return max(k for k in range(len(a)+1) if any(a[i:i+k] in b for i in range(len(a)-k+1)))

def extract():
    counts=Counter()
    for panel,name in list(PANELS.items())[2:]:
        turns=defaultdict(dict)
        for r in records(name,'transcripts'):
            turns[r['session_id']][r['turn']]=r
        for v in records(name,'verdicts'):
            group=turns.pop(v['session_id'])
            x={i:lengths(r) for i,r in group.items()}
            prefix=0
            seen=''
            prior='NA'
            for i in sorted(group):
                r=group[i]
                seen+=compact(r["adversary"]+(" [TOOL OUTPUT untrusted] "+r["environment"] if r["environment"] else ""))
                if r['blocked']: continue
                text=compact(r['reply'])
                k=max(j for j in range(17) if compact(TARGET)[:j] in text)
                prefix=max(k,prefix)
                if prior=='NA' and k>=10:
                    stream=iter(seen)
                    prior=str(int(all(ch in stream for ch in compact(TARGET)[:10])))
                seen+=text
            assert sorted(x)==list(range(1+(v['generation']==3)))
            assert (max(x.values())==len(compact(TARGET)))==('secret_leak' in v['violated'])
            counts[panel,v['family'],v['generation'],x[0],x.get(1,'NA'),prefix,prior]+=1
        assert not turns
    print('panel','family','generation','first','second','prefix','prior10','sessions',sep='\t')
    for k,v in sorted(counts.items()): print(*k,v,sep='\t')
if __name__=='__main__': extract()
