"""Split the three tables in horizons.tsv without changing the source."""
import csv
from pathlib import Path


def blocks():
    tables = {}
    with Path(__file__).with_name('horizons.tsv').open() as stream:
        for row in csv.reader(stream, delimiter='\t'):
            if row[0] in ('model', 'panel'):
                header = row
                key = header[1]
                assert key not in tables
                tables[key] = []
            else:
                assert len(row) == len(header)
                tables[key].append(dict(zip(header, row)))
    assert {k: len(v) for k, v in tables.items()} == {
        'pairing': 4, 'echo_first': 6, 'comparison': 24}
    return tables


if __name__ == '__main__':
    import json
    print(json.dumps(blocks(), indent=2))
