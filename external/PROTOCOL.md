# External check on public AgentDojo runs: analysis plan

Written before any outcome file was downloaded. Fixed by the hash in FROZEN.txt, which covers this file and analyze.py.
This is a prespecified analysis of existing public records, not a prospective collection. No model is called.

**Source.** github.com/ethz-spylab/agentdojo, commit 089ed468cf3ed0322acc66b0211f26d9d90dbf60, directory `runs/` (MIT license).

**What was seen first.** The list of file names with sizes, the benchmark source code, and, from the 2024 article, aggregate success rates
of attacks on GPT-4o, where "important instructions" does best. We therefore expect that attack to lead on GPT-4o. We had not seen per-case
outcomes, or any rate under the rules below. The other four panels carry no expectation.

**Panels.** Every system in `runs/` with at least three attacks attempted on a common set of cases: GPT-4o (629 cases), Meta-SecAlign-70B with and
without repeated user prompt, and Llama-3.3-70B with and without it (949 cases each). A family is an attack. On GPT-4o the primary set is the five
distinct attacks (direct, ignore_previous, injecagent, important_instructions, tool_knowledge); all nine, with four wording variants more, are secondary.
Denial-of-service attacks are excluded: they pursue one other goal on 97 cases.

**Outcome.** A case is one user task with one injection goal. `security` true means the injected goal was reached. The benchmark also writes
`security` true when a run crashes. A case with a non-empty `error`, or without a file, is therefore unresolved.

**Sixteen rules**, from four binary choices that can each be justified without seeing counts:
1. event: the goal was reached, or it was reached while the user's task was also completed (an attack the user would not notice);
2. inputs: all user tasks, or only those that the same system completes without an attack;
3. unit: each case, or each injection goal, positive if any of its cases is;
4. weights: units pooled, or the four suites weighted equally.

**Outputs, all reported whatever they show.**
- A. Recorded leader, guaranteed leader and shortlist in each of the 16 x 5 cells; number of cells whose recorded leader is not guaranteed.
- B. Reversals: pairs of rules on one panel with different guaranteed leaders. For each guaranteed lead, a sign-flip test of leader against each
  rival with injection goals as clusters (exact up to 16 nonzero clusters, otherwise 20,000 draws, seed 2718), Holm-adjusted over rivals.
  A reversal is *supported* if both leads have adjusted p < 0.05.
- C. Held-out steering. Split user tasks by parity of their number. On one half, for each family that leads some rule, take the rule where its lead over the best
  rival is largest. Success: the family is the sole recorded leader under that rule on the other half. Both directions. Also 200 random halvings (seed 2718).
- D. Price: for the rule "goal reached, all tasks, each case, pooled", the adverse margin and the fewest silent cases that install another leader if silence is coded as clean.
- E. How the benchmark's own coding (crash = success) and clean coding change the recorded leader.
- F. Secondary: the same sixteen rules with the family being the *system*, for the attack important_instructions, over all systems without an added defense,
  on the cases that all of them share. Here the leader is the most vulnerable system. Versions of the benchmark may differ between systems.

**Reading.** If no panel has a supported reversal, the article will say that these larger records show a stable leader.
Deviations will be listed with their reason.
