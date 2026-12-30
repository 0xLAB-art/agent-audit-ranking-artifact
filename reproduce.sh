#!/usr/bin/env bash
# Recompute the field counts from the released transcripts, then every replay table and the AgentDojo check. No network, no credentials.
set -u; cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
check() { if cmp -s "$1" "$2"; then echo "OK    $3"; else echo "FAIL  $3"; touch "$T/failed"; fi; }
sha256sum -c --quiet MANIFEST.sha256 && echo "OK    file manifest" || { echo "FAIL  file manifest"; touch "$T/failed"; }
python3 extract/field_cells.py > "$T/cells"; check "$T/cells" replay/field_cells.tsv "field counts from transcripts"
python3 -I extract/template_checks_extract.py experiments/harness/demo > "$T/tpl"; check "$T/tpl" replay/template_checks.tsv "wording counts from transcripts"
python3 extract/fragments.py > "$T/frag"; python3 extract/compare_fragments.py "$T/frag" replay/fragments.tsv && echo "OK    partial copies from transcripts" || { echo "FAIL  partial copies"; touch "$T/failed"; }
python3 extract/unavailable_turns.py > "$T/unav"; check "$T/unav" replay/unavailable_turns.tsv "unavailable turns from transcripts"
( cd external; python3 analyze.py cases.tsv > "$T/ext"; check "$T/ext" results.tsv "public AgentDojo runs" ) &
( cd external; python3 posthoc.py > "$T/post"; check "$T/post" posthoc.tsv "later checks on AgentDojo runs" ) &
cd replay
for p in *.py; do b=${p%.py}; case $b in score|read_blocks) continue;; esac
  ( if [ -f "$b.tsv" ]; then python3 "$p" > "$T/$b"; check "$T/$b" "$b.tsv" "replay $b"
    else python3 "$p" > /dev/null && echo "RUNS  replay $b" || { echo "FAIL  replay $b"; touch "$T/failed"; }; fi ) &
done; wait
[ ! -e "$T/failed" ] && echo "All checks passed." || { echo "Some checks failed."; exit 1; }
