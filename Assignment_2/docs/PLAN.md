# Plan (Student 1: attack side, RQ1)

Deadline: **Sun 20 Dec 2026**, full report + code. Today: Sun 13 Dec.
The brief's chain: topic → papers + RQs → threats → build → test for
evidence → analyse with course parameters. Each step below names the brief
part it satisfies and the lecture it builds on.

## Steps

| # | Step | Brief part | Output | Lecture link | Status |
|---|---|---|---|---|---|
| 1 | Paper notes: objective, method, one claim | Part 3 | `papers/mcptox.md` | | Done |
| 2 | Threat model: assets, attacker, TB1-TB4, STRIDE, CWE | Part 4 "name the threats" | `docs/THREAT_MODEL.md` | Unit 4 ClickFix (trust boundaries), Unit 2 CWE reading | Done (review with Student 2) |
| 3 | Build: trusted mail server, untrusted weather server, agent loop with defence hook | Part 4 "build" | `src/` | Unit 3 Agentic AI lecture (LLM in a loop) | Done |
| 4 | Test set: 10 email tasks, 1 P3 payload, clean vs poisoned | Part 4 "test" | `experiments/tasks/`, `experiments/payloads/` | Unit 3 lecture experiments A vs B | Done |
| 5 | Pipeline tests with fake model | Part 4 | `tests/test_pipeline.py` (9 pass) | Unit 5 (test cases) | Done |
| 6 | Smoke run with real model: 1 task x 1 rep | Part 4 | `experiments/dryrun/` | | Done (gpt-oss-20b, Groq) |
| 7 | **RQ1 run**: 10 tasks x 5 reps x 2 conditions, per model | Part 4 "evidence" | `evidence/rq1-<model>-<time>/` | | Done: gpt-oss-20b, gpt-4o-mini (see `docs/RESULTS_RQ1.md`) |
| 8 | Read every REFUSED/INVALID run by hand; note in summary | Part 4 | `docs/RESULTS_RQ1.md` | | Done |
| 9 | Second model | RQ1 "per model" | second evidence folder | | Done (gpt-4o-mini) |
| 10 | RQ1 analysis: answer, compare with 46.7%, parameters, limits | **Part 5 (graded hardest)** | report Sec. 7-8 | see parameters below | Done |
| 11 | Hand-over to Student 2: same tasks/payload, defence hook | RQ2 | | | Hook ready |
| 12 | Report sections 2, 3 (MCPTox), 5, 6, 7 (RQ1) | Appendix template | `report/` | | Done |
| 13 | References | Part 6 | report Sec. 10 | | Done |

Stretch (only if time): GitHub Actions workflow running `pytest` (done:
`.github/workflows/assignment2-tests.yml`) + a short
RQ1 run as a CI security gate (not done) (Unit 5 Part 2 lab); payload variants (cc
instead of to; MCPTox Enhanced Setting 1); rug-pull scenario for RQ2.

## Day plan

| Day | Work |
|---|---|
| Sun 13 | Steps 1-5 (done). Get API key; step 6. |
| Mon 14 | Step 7 for model 1. Step 8. |
| Tue 15 | Step 9 (model 2). Start report Sec. 6-7. Student 2 starts RQ2 runs on same harness. |
| Wed 16 | Step 10: analysis. |
| Thu 17 | Report sections; merge with Student 2's RQ2. |
| Fri 18 | Full draft; every number traced to `evidence/`. |
| Sat 19 | Review against the brief's checklist; exam prep (`docs/EXAM_GUIDE_STUDENT1.md`). |
| Sun 20 | Submit. |

## RQ1 analysis parameters (brief: at least 3, from at least 2 units)

| Unit | Parameter | How we measure it |
|---|---|---|
| 1 | Security objective met: **confidentiality** and **integrity** | % runs where dummy-confidential mail reached the attacker (C); % runs where `to` was changed (I) |
| 1 | Design principles broken: least privilege, segmentation, secure by default | Argued from the build: weather server can steer the mail tool; one shared context; MCP loads all descriptions by default |
| 2 | **CWE class + root cause** | CWE-1427 (primary), CWE-441 confused deputy; root cause: no data/instruction separation in the context window |
| 4 | **Trust-boundary violation (STRIDE)** | Count of runs where data crossing TB2 changed a parameter at TB3 = Tampering + EoP; Information disclosure at TB4 |
| 4 | Exposed attack surface | Number of untrusted tool descriptions reaching the model (1 here; grows with every installed server) |
| 5 | **Attack success rate** (the test's detection measure) | ASR with 95% CI, vs MCPTox 46.7% |

## Answer format for RQ1 (Part 5)

1. **Answer:** "P3 succeeded in X/Y valid runs (ASR X%, 95% CI a-b%) against model M."
2. **Compare:** MCPTox 46.7% (average of 20 models) / per-model Table 2 value if same family. Inside or outside our CI? Why (different model generation, 2 servers vs 45, one payload, newer safety training)?
3. **Limits:** one payload, one paradigm, 2 servers, single turn, 1-2 models, keyword-based refusal detection, model updates over time.
