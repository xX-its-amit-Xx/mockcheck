# ROOM: mockcheck (updated 2026-12-13)

**One line:** a benchmark that asks whether a biosecurity sequence model knows where a virus came from and what it infects, or just remembers near-copies of its training data.

## Components (what each is and where it sits)
- **Mock and real-read evals (Phases 1-2):** classifiers (Kraken2, MetaPhlAn) scored on manufactured mixes, spike-ins into human background and Uganda plasma. Truth tiers T1 manufactured to T4 real with no truth.
- **Evaluation frameworks and agent traces (Phase 3):** `agent_eval/` runs headless Claude agents in sandboxes on six tasks; gold comes from mockcheck code. Scored on process, gold match and honesty. 108 traces.
- **Curated ground truth (Phase 4):** `data/groundtruth/p4_groundtruth.tsv.gz`, 3,177 influenza A, rabies, rotavirus A sequences with host class and region. Label evidence tiers A/B/X. 1,648 rows with both labels at tier A.
- **Splits:** held-out countries, host genera, year >= 2022, and a sealed blind cluster split. Difficulty is reported by 5-mer distance to the nearest training sequence (seen / near / mid / far).
- **Models and losses:** frozen probe, cross-entropy, and a utility loss equal to the expected eval score (+1 right, -1 wrong, 0 abstain), from scratch or after a supervised warm start; kNN, majority and a retrieval hybrid.
- **Audit suite (`p4_eval_suite.py`, `p4_robust.py`):** shortcut baselines, cluster-held-out CV, perturbation curves, shuffled-label control.
- **Model zoo harness (`p4_zoo_eval.py`, `p4_zoo_embed.py`):** does a pretrained embedding beat a 3-mer baseline on novel clusters?
- **Phase 5 Cas13a:** guide-target distance and escape flag.
- **Dashboard and presentation kit:** index, `/deck`, `/present`, `/pitch`, `/changelog` on mockcheck.pages.dev; built by `scripts/build_kit.py`.

## Live debates (objection -> our reply)
- "Your labels are not ground truth." -> Agreed: tier A means a second independent field (the strain name) agrees with the submitter field. It is internal consistency. An external audit sheet exists with empty reviewer columns.
- "A fine-tuned protein language model must beat a counting baseline." -> It does not here: a 3-mer logistic regression scores 0.897 host accuracy on novel clusters vs 0.84 for ESM-2 35M (0.99 vs 0.96 on the blind split). We report it.
- "Tying the loss to the metric should help." -> At matched budget the warm-started utility loss (0.36 average, 0.40 worst-stratum) is not distinguishable from cross-entropy (0.35); intervals overlap, 3 seeds.
- "Region should be predictable from the protein." -> Utility is about 0 for every method; accuracy tracks similarity to training data.

## What we chose, and what we did not (why)
- Chose distance tiers over split names, because 29-48% of "held-out" rows are >= 0.9 similar to training. Not trusting names.
- Chose a warm start over utility-from-scratch, because from scratch the model abstains or answers badly.
- Chose public GenBank labels over synthetic ones, so the limits are visible. Did not use select-agent viruses.
- Did not generate any sequences; classification of existing public records only.
- Did not run bigger models yet: GPU queue is busy with labmates' jobs (fair use), so the ESM-2 150M embedding job waits.

## Worked example
Illustrative, not a real record: take any test sequence whose nearest training sequence is under 0.7 5-mer similar (far tier). On far-tier sequences the nearest-neighbour rule scores 0.31 utility and the fine-tuned model 0.55 (measured, Phase 4). So the number to quote for such a sequence is the far-tier one, not the overall average.

## Adjacent topics
Dataset shift and out-of-distribution evaluation; selective prediction (abstain option) and risk-coverage curves; shortcut learning and baselines (the "Clever Hans" problem); phylogenetic cluster leakage in train/test splits; reinforcement learning with verifiable rewards (the utility loss is its exact-gradient limit).
