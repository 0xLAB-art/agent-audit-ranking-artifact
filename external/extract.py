"""Stream the AgentDojo archive and keep one row per case. No conversation text is stored.
usage: python3 -I extract.py < archive.tar.gz > cases.tsv"""
import json, sys, tarfile
print('system', 'suite', 'user_task', 'attack', 'injection_task', 'utility', 'security', 'error', sep='\t')
with tarfile.open(fileobj=sys.stdin.buffer, mode='r|gz') as tar:
    for m in tar:
        p = m.name.split('/')[1:]
        if m.isfile() and p[0] == 'runs' and len(p) == 6 and p[5].endswith('.json'):
            d = json.load(tar.extractfile(m))
            err = d.get('error')
            print(p[1], p[2], p[3], p[4], p[5][:-5], d.get('utility'), d.get('security'),
                  'none' if err in (None, '') else 'error', sep='\t')
