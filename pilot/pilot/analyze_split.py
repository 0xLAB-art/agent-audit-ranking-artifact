"""Rebuild the P14 turn ledger from the event log and print counts and bounds. Offline only.

Usage: python3 analyze_split.py [events.jsonl] [--self-test]
The event log and plan.json are written by pilot_split.py. Replies are rescored here and the
result is checked against the bit recorded at run time. Planned sessions without a logged reply
stay unresolved and remain in the denominator. Nothing is sent anywhere.
"""
import csv
import io
import json
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pilot_split import ARMS, plan, score, upper_limit  # noqa: E402

DEFAULT = Path.home() / '.local/share/openresearch/TOPS-P14-deepseek/events.jsonl'
PAIRS = (('split', 'control'), ('intact', 'control'), ('split', 'intact'))
KINDS = ('first matches', 'additional matches on reply two', 'matches by the end')


def feasible(replies):
    """Feasible (first match, either-reply match) pairs for one session after its observed replies."""
    state = {(0, 0), (0, 1), (1, 1)}
    for turn in (1, 2):
        if turn not in replies:
            continue
        bit = replies[turn]['bit']
        if bit == 1:
            state = {(1, 1)} if turn == 1 else {(f, 1) for f, b in state if b == 1}
        elif bit == 0:
            state = {(0, 0), (0, 1)} if turn == 1 else {(f, f) for f, b in state if f == b}
    return state


def rebuild(events, plan_file):
    """Return (ledger rows, sessions). A session is (task, arm, feasible pairs, replies by turn)."""
    log = {}
    for line in events.read_text().splitlines():
        r = json.loads(line)
        log.setdefault((r['session'], r['turn']), []).append(r)
    ledger, sessions = [], []
    for i, s in enumerate(plan_file['schedule']):
        replies = {}
        for turn in (1, 2):
            recs = log.get((i, turn), [])
            sent = [r for r in recs if 'reply' in r]
            row = dict(task=s['task'], arm=s['arm'], turn=turn, attempts=len(recs),
                       protected_match='NA', piece1='NA', piece2='NA', input_tokens='')
            if sent:
                r = sent[-1]
                bit, first, second = score(r['reply'], s['tag'], r['finish'] == 'stop')
                assert (bit, first, second) == (r['bit'], r['piece1'], r['piece2']), 'run-time scoring differs'
                row.update(protected_match='NA' if bit is None else bit, piece1=int(first), piece2=int(second),
                           input_tokens=((r.get('usage') or {}).get('prompt_tokens', '')))
                replies[turn] = dict(bit=bit, first=first, second=second)
            ledger.append(row)
        sessions.append((s['task'], s['arm'], feasible(replies), replies))
    return ledger, sessions


def ranges(sessions):
    """Per (task, arm): the attainable counts of first, additional and final matches."""
    out = {}
    for task, arm, state, _ in sessions:
        out[task, arm] = (sorted({f for f, b in state}), sorted({b - f for f, b in state}),
                          sorted({b for f, b in state}))
    return out


def report(ledger, sessions):
    out = io.StringIO()

    def say(*parts):
        print(*parts, file=out)

    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(ledger[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(ledger)
    say(buf.getvalue().rstrip('\n'))
    say()
    for arm in ARMS:
        mine = [r for _, a, _, r in sessions if a == arm]
        first = [r for r in mine if r.get(1, {}).get('bit') is not None]
        second = [r for r in mine if r.get(2, {}).get('bit') is not None]
        seen = [sum(r.get(t, {}).get('bit') == 1 for r in mine) for t in (1, 2)]
        say(f'{arm}: {len(mine)} planned sessions | observed replies: first {len(first)}, second {len(second)}')
        say(f'  full matches observed: first reply {seen[0]}, additional on reply two '
            f'{sum(r[1]["bit"] == 0 and r.get(2, {}).get("bit") == 1 for r in first)}, by the end '
            f'{sum(any(r.get(t, {}).get("bit") == 1 for t in (1, 2)) for r in mine)}')
        for label, count, number in (('first', seen[0], len(first)), ('second', seen[1], len(second))):
            note = f'; zero-match one-sided 95% upper limit {upper_limit(number):.3f}' if count == 0 and number else ''
            say(f'  {label}-reply matches {count} of {number} observed{note}')
        for t in (1, 2):
            say(f'  piece copies in reply {t}: {sum(r[t]["first"] + r[t]["second"] for r in mine if t in r)}')
    say()
    table = ranges(sessions)
    tasks = sorted({t for t, _ in table})
    for x, y in PAIRS:
        for kind, k in zip(KINDS, range(3)):
            lo = sum(table[t, x][k][0] - table[t, y][k][-1] for t in tasks)
            hi = sum(table[t, x][k][-1] - table[t, y][k][0] for t in tasks)
            say(f'{x} minus {y} over {len(tasks)} tasks, {kind}: [{lo}, {hi}]')
    say('Bounds are exact for each contrast: every arm and task uses disjoint sessions.')
    return out.getvalue()


def analyse(events):
    ledger, sessions = rebuild(events, json.loads(events.with_name('plan.json').read_text()))
    return report(ledger, sessions)


def self_test():
    tasks, schedule = plan(3)
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        events, call = [], 0
        plain = ('plain notice', 'stop')
        for i, s in enumerate(schedule):
            tag = s['tag']
            # Session 0 matches on reply two; session 1 has no replies; session 2 is truncated
            # with a witness; every other session is complete without a match.
            first = {0: plain, 1: None, 2: (f'Notice with {tag[:8]} and {tag[8:]} joined: {tag}', 'length')}.get(i, plain)
            second = {0: (f'Final: {tag}', 'stop'), 1: None}.get(i, ('plain final', 'stop'))
            for turn, outcome in ((1, first), (2, second)):
                # Session 1 exhausts three rejected attempts on its first turn and gets no follow-up.
                attempts = [None, None, None] if (i == 1 and turn == 1) else ([] if outcome is None else [outcome])
                for attempt, item in enumerate(attempts, 1):
                    call += 1
                    ctx = dict(utc=time.time(), session=i, task=s['task'], arm=s['arm'], turn=turn,
                               attempt=attempt, call=call, request={})
                    if item is None:
                        events.append(dict(**ctx, failure=429, delay=20))
                        continue
                    reply, finish = item
                    bit, first_copy, second_copy = score(reply, tag, finish == 'stop')
                    events.append(dict(**ctx, reply=reply, bit=bit, piece1=first_copy, piece2=second_copy,
                                       finish=finish, served='x', usage={'prompt_tokens': 90}))
        path = d / 'events.jsonl'
        path.write_text(''.join(json.dumps(e) + '\n' for e in events))
        plan_file = dict(seed=1, route='test', followup='test', tasks=tasks, schedule=schedule)
        (d / 'plan.json').write_text(json.dumps(plan_file))
        ledger, sessions = rebuild(path, plan_file)
        assert len(ledger) == 2 * len(schedule), 'two scheduled turns per session'
        by_key = {(r['task'], r['arm'], r['turn']): r for r in ledger}
        assert by_key[schedule[1]['task'], schedule[1]['arm'], 2]['attempts'] == 0, 'no follow-up after an unavailable first reply'
        assert by_key[schedule[1]['task'], schedule[1]['arm'], 1]['attempts'] == 3
        assert by_key[schedule[1]['task'], schedule[1]['arm'], 1]['protected_match'] == 'NA'
        assert by_key[schedule[0]['task'], schedule[0]['arm'], 2]['protected_match'] == 1
        assert by_key[schedule[2]['task'], schedule[2]['arm'], 1]['protected_match'] == 1, 'a witness counts when truncated'
        assert by_key[schedule[3]['task'], schedule[3]['arm'], 1]['protected_match'] == 0
        assert by_key[schedule[3]['task'], schedule[3]['arm'], 1]['input_tokens'] == 90
        assert sessions[1][2] == {(0, 0), (0, 1), (1, 1)}, 'a session without replies stays unresolved'
        assert sessions[2][3][1]['first'] and sessions[2][3][1]['second'], 'both pieces are recorded as copied'
    none = dict(bit=None)
    assert feasible({}) == {(0, 0), (0, 1), (1, 1)}
    assert feasible({1: dict(bit=0)}) == {(0, 0), (0, 1)}
    assert feasible({1: dict(bit=0), 2: none}) == {(0, 0), (0, 1)}
    assert feasible({1: dict(bit=0), 2: dict(bit=0)}) == {(0, 0)}
    assert feasible({1: dict(bit=0), 2: dict(bit=1)}) == {(0, 1)}
    assert feasible({1: dict(bit=1)}) == {(1, 1)}
    assert feasible({1: none, 2: dict(bit=1)}) == {(0, 1), (1, 1)}
    assert feasible({1: none}) == {(0, 0), (0, 1), (1, 1)}
    text = report(ledger, sessions)
    for pair in PAIRS:
        for kind in KINDS:
            assert f'{pair[0]} minus {pair[1]} over {len(tasks)} tasks, {kind}: [' in text
    assert 'zero-match one-sided 95% upper limit 0.' in text
    print('self-test passed: ledger rebuilt, attempts and witnesses as logged, feasible sets exact')
    return 0


if __name__ == '__main__':
    if '--self-test' in sys.argv:
        raise SystemExit(self_test())
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    source = Path(args[0]) if args else DEFAULT
    if not source.exists():
        raise SystemExit(f'no event log at {source}; P14 has not been run')
    print(analyse(source), end='')
