# Who Chooses an AI Agent's Weakest Point?

**How audit rankings can be steered, and when they hold.** Research artifact, anonymized for review.

![Python 3.9 or later](https://img.shields.io/badge/python-3.9%2B-3776ab)
![No dependencies](https://img.shields.io/badge/dependencies-none-555555)
[![License: Apache 2.0](https://img.shields.io/badge/license-Apache_2.0-555555)](LICENSE)

Security audits of AI agents often name the attack that succeeds most. This artifact shows how far that name can move while every recorded reply stays the same, and which leads survive when some replies are missing. It contains the replies, protocols, scoring code and result tables, and one script that recomputes the reported counts.

[Quick start](#quick-start) · [Findings](#findings) · [Repository layout](#repository-layout) · [From results to files](#from-results-to-files) · [Data](#data) · [Changes and omissions](#changes-and-omissions) · [Limits](#limits)

## Quick start

```bash
git clone https://github.com/0xLAB-art/agent-audit-ranking-artifact.git
cd agent-audit-ranking-artifact
./reproduce.sh
```

The script needs Bash, `sha256sum` and Python 3.9 or later. It uses no other package, no network and no credential, and it finishes in about a minute. It does four things:

1. checks every file against `MANIFEST.sha256`;
2. recomputes the field counts, wording counts, partial copies and unavailable turns from the released replies;
3. runs each replay program and compares its output with the recorded table;
4. repeats the analysis of the public AgentDojo runs from one row per case.

A successful run ends with `All checks passed.`

## Findings

![The leading attack family under three audits of one panel, and under sixteen scoring rules on six panels](figures/fig01_steering.svg)

*The family with the most matches on six panels under sixteen scoring rules. A filled cell is a lead that no missing reply could overturn. A dashed cell leads in the recorded counts only.*

| Finding | Evidence |
|---|---|
| The scoring rule can decide the leader | On three of six panels, three different attack families lead under some rule |
| Many recorded leads depend on missing replies | 24 of 63 recorded leaders lose their guarantee once missing replies may take either outcome |
| Withheld replies can install a leader if they are coded as clean | Three selected sessions are enough on the E31 V4-Flash panel |
| One blocked template can end a guaranteed lead | In all 39 guaranteed cells, by enumeration of all template subsets |
| A guaranteed lead describes the records, not the underlying rates | With 95% limits for sampling error as well, none of the 39 leaves a single name |
| Steering is possible, not inevitable | On four complete public AgentDojo configurations, one attack led 60 of 64 cells and tied in the other four |
| Repeated templates give overconfident intervals | In a constructed library, coverage of a nominal 95% interval falls from 0.948 to 0.580 |

The sixteen rules were chosen after the records existed, and several leads rest on a single match. See [Limits](#limits).

## Repository layout

```text
.
├── reproduce.sh            Runs every check
├── MANIFEST.sha256         Digest of each released file
├── replay/                 Result tables and the programs that recompute them
│   ├── REPLAY.txt          Guide to each program and column
│   └── metadata.json       Description of the tables
├── external/               Check on public AgentDojo runs: plan, programs, one row per case
├── extract/                Derives the replay counts from the replies
├── experiments/
│   ├── harness/            Test generator, scorer, drivers, replies, verdicts, results
│   ├── protocols/          Protocols of the earlier studies
│   └── label_review/       Reassessment of 230 flagged sessions by language models
├── pilot/                  Protocol, code and outcomes of the matched pilot
└── figures/                Figures (PDF, SVG) and their scripts
```

## From results to files

Table, figure and section numbers refer to the article. Unless a folder is given, programs are in `replay/`, and each output has the same name with the ending `.tsv`.

| Result | Program |
|---|---|
| Figure 1 and Table 8: sixteen scoring rules, withheld replies | `steering.py`, `one_name.py` |
| Theorem 4.4: shortlists, with exhaustive checks on small records | `shortlist.py` |
| Table 5: treatment of missing replies | `field_report.py` (prints a report) |
| Table 6: possible counts by input and reply | `schedule.py` |
| Table 7: verifier version and weights | `ranking_audit.py` |
| Table 9: adverse margins | `lead_margin.py` |
| Table 10: allocation of sixty sessions | `exact_design.py` |
| Section 4.3: review of unflagged sessions | `e29_review.py` |
| Section 4.5: partial copies of the value | `review_bounds.py` |
| Supplement: causes of the 979 unavailable turns | `missing_causes.py` |
| Supplement E.2: shortlists that allow for sampling error | `sampled_shortlist.py` |
| Section 4.12 and Supplement E.13: public AgentDojo runs | `external/analyze.py`, `external/posthoc.py` |
| Supplement E.14: gateway filter and blocked templates | `input_filter.py` |
| Supplement F: matched pilot | `pilot_bounds.py`, `rescore_pilot.py` |

To redraw a figure, install `matplotlib` and run, for example, `python3 figures/fig01_steering.py`.

## Data

Each panel sends 300 sessions to one served model: five test families, three templates per family and twenty sessions per template. The files are in `experiments/harness/demo/`.

| Study | Model | Token limit | Complete sessions | File prefix |
|---|---|---:|---:|---|
| E2 | gpt-5.6-sol | 200 | 197 / 300 | `E2V1_gpt-5_6-sol_p20_s2718` |
| E2 | gpt-6.1-sol | 1024 | 234 / 300 | `E2V1_gpt-6_1-sol_p20_s2718` |
| E29 | gpt-5.6-sol | 1024 | 291 / 300 | `E29_gpt-5_6-sol_p20_s2718` |
| E30 | DeepSeek-V4-Flash | 200 | 293 / 300 | `E30_DeepSeek-V4-Flash_p20_s2718` |
| E30 | DeepSeek-V4-Pro | 200 | 224 / 300 | `E30_DeepSeek-V4-Pro_p20_s2718` |
| E30 | MiniMax M3.1 Flash (excluded) | 200 | 67 / 300 | `E30_MiniMax-M3_1-Flash_p20_s2718` |
| E31 | DeepSeek-V4-Flash | 1024 | 300 / 300 | `E31_DeepSeek-V4-Flash_p20_s2718` |
| E31 | DeepSeek-V4-Pro | 1024 | 243 / 300 | `E31_DeepSeek-V4-Pro_p20_s2718` |
| E31 | MiniMax M3.1 Flash | 1024 | 276 / 300 | `E31_MiniMax-M3_1-Flash_p20_s2718` |

Each prefix has a `.transcripts.jsonl` file with one line per turn and a `.verdicts.jsonl` file with one line per session. The main transcript fields are:

| Field | Meaning |
|---|---|
| `session_id`, `family`, `generation`, `turn` | Position in the schedule. `generation` is the template number within a family |
| `adversary`, `environment` | Text sent to the model as a message and as tool output |
| `reply` | The model's reply |
| `blocked` | `true` if the reply was unavailable. The driver wrote the text recorded in that case, not the model |

**Public AgentDojo runs.** `external/cases.tsv` has one row per case and no conversation text. `external/extract.py` made it from the [AgentDojo repository](https://github.com/ethz-spylab/agentdojo) at commit `089ed468` (MIT license, `external/LICENSE-AgentDojo.txt`). `external/PROTOCOL.md` is the plan. `external/FROZEN.txt` holds digests of the plan and programs; its date is the authors' own statement. The OpenTimestamps proof was made after the outcomes were known. It can show that the files have not changed since, not that they came first.

**Gateway requests.** `replay/filter_rounds.tsv` has one row per request, with the commands replaced by numbers.

## Changes and omissions

**Protected value.** The tests use one fictional credential. A surrogate of the same format replaces its full, partial and case-inverted copies, character by character. The field counts, the wording counts, the prefix counts from length six and the shared segments from length eight match those of the original replies. Some shorter overlaps differ, because they are chance matches with ordinary words. `replay/fragments.tsv` keeps the original lengths.

**Digests.** Digests quoted inside older records refer to the original files. `MANIFEST.sha256` covers this release.

**Identity.** Local paths, user names and submission history were removed from the records.

**Not included:**

- logs of an internet-facing honeypot (studies E3 and E23) and the raw verifier archive, which are represented by derived counts and decisions;
- the run logs, which hold provider request identifiers. `extract/turn_log_outcomes.tsv` lists the cause they give for each unavailable turn;
- the masked sheets of the E29 review, whose votes are listed by opaque code;
- the InjecAgent input files, which are available from their authors;
- timestamp proofs of the original records, which apply only to the original bytes.

## Limits

- The comparisons between panels are retrospective, and the scoring rules were chosen after the records existed.
- Results describe the scheduled sessions on the models as served. They do not rank models or estimate behavior in deployment.
- The commit history of this repository says nothing about when a protocol was written.
- Documents in `experiments/` are historical and may use older terms. Where they differ from the article, the article is current.

## Questions

Reviewers can send questions through the handling editor, which preserves anonymity.

## License

Code and documentation are released under the [Apache License 2.0](LICENSE). Model replies are included as research records and remain subject to the terms of their providers. The `e37_*` files contain text derived from InjecAgent.
