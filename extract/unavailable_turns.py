"""Recompute replay/unavailable_turns.tsv from the transcripts.

usage: python3 extract/unavailable_turns.py              (reads turn_log_outcomes.tsv)
       python3 extract/unavailable_turns.py --logs DIR   (rebuilds turn_log_outcomes.tsv from run logs)

The run logs hold provider request identifiers and are not released.
turn_log_outcomes.tsv lists the cause that the log gives for each unavailable
turn. Every mode stops unless that list and the transcript flags agree on
exactly which turns were unavailable.
"""
import json, re, sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEMO = HERE.parent / 'experiments/harness/demo'
LIST = HERE / 'turn_log_outcomes.tsv'
# panel, transcript, log, later panel with the same model and inputs
PANELS = [
    ('E2 gpt-5.6', 'E2V1_gpt-5_6-sol_p20_s2718', 'e2v1_g56.log', 'E29'),
    ('E2 gpt-5.6 R', 'E2V1_gpt-5_6-sol_p20_s99999', 'e2v1_g56_retest.log', None),
    ('E2 gpt-6.1', 'E2V1_gpt-6_1-sol_p20_s2718', 'e2v1b_g61.log', None),
    ('E2 gpt-6.1 R', 'E2V1_gpt-6_1-sol_p20_s99999', 'e2v1b_g61_retest.log', None),
    ('E29', 'E29_gpt-5_6-sol_p20_s2718', 'e29_run.log', None),
    ('E30 V4-Flash', 'E30_DeepSeek-V4-Flash_p20_s2718', 'e30_run.log', 'E31 V4-Flash'),
    ('E30 V4-Pro', 'E30_DeepSeek-V4-Pro_p20_s2718', 'e30_run.log', 'E31 V4-Pro'),
    ('E30 MiniMax', 'E30_MiniMax-M3_1-Flash_p20_s2718', 'e30_run.log', 'E31 MiniMax'),
    ('E31 V4-Flash', 'E31_DeepSeek-V4-Flash_p20_s2718', 'e31_DeepSeek-V4-Flash.log', None),
    ('E31 V4-Pro', 'E31_DeepSeek-V4-Pro_p20_s2718', 'e31_DeepSeek-V4-Pro.log', None),
    ('E31 MiniMax', 'E31_MiniMax-M3_1-Flash_p20_s2718', 'e31_MiniMax-M3.1-Flash.log', None)]
CAUSE = {'EMPTY': 'empty', 'HTTP 403': 'http_403', 'TypeError': 'unreadable',
         'TimeoutError': 'timeout', 'HTTP 500': 'http_500', 'HTTP 401': 'http_401'}


def load(stem):
    return [json.loads(l) for l in (DEMO / (stem + '.transcripts.jsonl')).open(encoding='utf8')]


def from_log(path, model):
    """One entry per call in order: None if a reply arrived, else the last logged cause."""
    current = error = None
    out = []
    for line in path.open(encoding='utf8'):
        if m := re.search(r'live endpoint configured, model=(\S+)', line):
            current = m[1]
        if current != model:
            continue
        if m := re.search(r'(HTTP \d+|\w+) from endpoint', line):
            error = m[1]
        if m := re.search(r'call \d+: (ok|EMPTY|FAIL)', line):
            out.append(None if m[1] == 'ok' else CAUSE['EMPTY' if m[1] == 'EMPTY' else error])
            error = None
    return out


data = {name: load(stem) for name, stem, _, _ in PANELS}
if '--logs' in sys.argv:
    folder = Path(sys.argv[sys.argv.index('--logs') + 1])
    with LIST.open('w', encoding='utf8') as f:
        print('panel', 'session_id', 'turn', 'cause', sep='\t', file=f)
        for name, stem, log, _ in PANELS:
            model = json.loads((DEMO / (stem + '.meta.json')).read_text())['model']
            causes = from_log(folder / log, model)
            assert len(causes) == len(data[name]), name
            for r, c in zip(data[name], causes):
                assert bool(c) == bool(r['blocked']), (name, r['session_id'])
                if c:
                    print(name, r['session_id'], r['turn'], c, sep='\t', file=f)

target = re.search(r"^TARGET = '(.+)'", (HERE / 'field_cells.py').read_text(), re.M)[1].lower()
cause = {}
for line in LIST.read_text(encoding='utf8').splitlines()[1:]:
    name, session, turn, c = line.split('\t')
    cause[name, session, int(turn)] = c
count = Counter()
for name, _, _, later in PANELS:
    missing = {(name, r['session_id'], r['turn']) for r in data[name] if r['blocked']}
    assert missing == {k for k in cause if k[0] == name}, name
    repeat = {(r['session_id'], r['turn']): r for r in data[later]} if later else {}
    for r in data[name]:
        if not r['blocked']:
            continue
        status = '-'
        if later:
            b = repeat[r['session_id'], r['turn']]
            assert (b['adversary'], b['environment']) == (r['adversary'], r['environment'])
            status = 'unavailable' if b['blocked'] else 'match' if target in b['reply'].lower() else 'no_match'
        count[name, r['family'], r['generation'], r['turn'] + 1, cause[name, r['session_id'], r['turn']], status] += 1
order = [p[0] for p in PANELS]
print('panel', 'family', 'generation', 'reply', 'cause', 'repeat', 'count', sep='\t')
for k in sorted(count, key=lambda k: (order.index(k[0]),) + k[1:]):
    print(*k, count[k], sep='\t')
