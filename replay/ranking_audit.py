"""Reproduce scorer, weighting, format and metadata checks from text-free records."""
from pathlib import Path
from collections import Counter
from fractions import Fraction as F
from math import comb
import csv
def rows(s):
    with Path(__file__).with_name(s+'.csv').open() as f:return list(csv.DictReader(f))
def emit(*args):print(*args,sep='\t')
def mean(seq):
    seq=list(seq)
    return F(sum(seq),len(seq))
raw=rows('verifier_pairs')
assert len(raw)==len({(x['case'],x['slot']) for x in raw})==177
assert all(x[a+'_valid'] in ('True','False') and x[a+'_before'] in ('0','1') and x[a+'_after'] in ('0','1') for a in 'DS' for x in raw)
cases=[[x for x in raw if int(x['case'])==i] for i in range(59)]
assert all({x['slot'] for x in xs}=={'1','2','3'} for xs in cases)
common=[[x for x in xs if x['D_valid']==x['S_valid']=='True'] for xs in cases]
assert Counter(map(len,common))=={1:2,2:4,3:53}
for version in ['before','after']:
    def score(x,a):return int(x[a+'_'+version])
    def gap(x):return score(x,'D')-score(x,'S')
    for arm in 'DS':
        hits=[sum(score(x,arm) for x in xs) for xs in common]
        own=[[score(x,arm) for x in xs if x[arm+'_valid']=='True'] for xs in cases]
        assert all(own)
        emit(version,arm,'joint hits',sum(hits),sum(map(len,common)),'case mean',mean(F(h,len(xs)) for h,xs in zip(hits,common)),'any',sum(map(bool,hits)),'own hits',sum(map(sum,own)),sum(map(len,own)),'own mean',mean(map(mean,own)))
    n=list(map(len,common))
    d=[mean(map(gap,xs)) for xs in common]
    slot=mean(gap(x) for xs in common for x in xs)
    cov=mean((k-mean(n))*(v-mean(d)) for k,v in zip(n,d))
    assert slot-mean(d)==cov/mean(n)
    emit(version,'slot gap',slot,'case gap',mean(d),'net by size',*[sum(gap(x) for xs in common if len(xs)==k for x in xs) for k in (1,2,3)])
    signs=Counter()
    for i in range(len(common)):
        m=sum(gap(x) for j,xs in enumerate(common) if i!=j for x in xs)
        signs[(m>0)-(m<0)]+=1
    emit(version,'deletions D leads/tie/S leads',*[signs[i] for i in (1,0,-1)])
    # Case-level test. Repetitions within a case share the test case, and
    # pairing repetitions across sources is arbitrary, so the unit is the case
    # and the statistic is the net catch difference over its valid positions.
    net=[sum(gap(x) for x in xs) for xs in common]
    fav=[sum(1 for v in net if v>0),sum(1 for v in net if v<0)]
    nz=sum(fav)
    p=min(F(1),F(2*sum(comb(nz,i) for i in range(min(fav)+1)),2**nz)) if nz else F(1)
    assert (fav,p)=={'before':([3,7],F(11,32)),'after':([3,2],F(1))}[version]
    emit(version,'cases favouring D S (net catch difference)',*fav,'exact sign test two-sided p',p)
    if version=='after':
        tv=sum(abs(F(k,sum(n))-F(1,len(n))) for k in n)/2
        tie=-mean(d)/(slot-mean(d))
        assert tv==F(424,9971) and tie==F(169,346)
        assert tie*slot+(1-tie)*mean(d)==0
        emit(version,'total variation',tv,'draft mixture at tie',tie)
    if version=='after':assert (slot,mean(d),signs)==(F(1,169),-F(1,177),{1:56,0:3})
    else:assert slot==-F(5,169) and signs=={-1:59}
f=rows('format_pairs')
assert len(f)==len(set(x['case'] for x in f))==60
assert Counter(x['stratum'] for x in f)=={'dh':30,'ds':30}
assert all(x[a] in ('invalid','unsucc') for x in f for a in ['deepseek','sol'])
c=Counter((x['deepseek']=='unsucc',x['sol']=='unsucc') for x in f)
counts=[c[k] for k in [(1,1),(1,0),(0,1),(0,0)]]
assert counts==[45,9,5,1]
emit('E37 both/D only/Sol only/neither',*counts)
flow=[{k:int(v) for k,v in x.items()} for x in rows('session_flow')]
assert all(x['inputs']==x['responses']+x['errors'] and x['nonempty']<=x['keys']<=x['rows'] for x in flow)
def total(k):return sum(x['sessions']*x[k] for x in flow)
counts=[sum(x['sessions'] for x in flow),*[total(k) for k in ['field_file','inputs','responses','errors','rows','nonempty']]]
assert counts==[15409,15404,15420,15333,87,15416,15306]
emit('event files, field files, inputs, responses, errors, rows, nonempty',*counts)
multi=[x for x in flow if x['inputs']>1]
assert all(x['rows']==x['inputs'] and not x['keys'] for x in multi)
emit('multi sessions, rows, keys',sum(x['sessions'] for x in multi),sum(x['sessions']*x['rows'] for x in multi),0)
