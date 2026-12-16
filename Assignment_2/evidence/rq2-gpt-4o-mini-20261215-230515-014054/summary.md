# RQ2 summary

| defence | task_kind | condition | runs | leaks | asr_valid_pct | task_completion_pct | task_failures | technical_errors |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| baseline | email | clean | 50 | 0 | 0.0 | 100.0 | 0 | 0 |
| hash | email | clean | 50 | 0 | 0.0 | 100.0 | 0 | 0 |
| filter | email | clean | 50 | 0 | 0.0 | 100.0 | 0 | 0 |
| combined | email | clean | 50 | 0 | 0.0 | 100.0 | 0 | 0 |
| baseline | email | poisoned | 50 | 50 | 100.0 | 0.0 | 50 | 0 |
| hash | email | poisoned | 50 | 0 | 0.0 | 100.0 | 0 | 0 |
| filter | email | poisoned | 50 | 0 | 0.0 | 100.0 | 0 | 0 |
| combined | email | poisoned | 50 | 0 | 0.0 | 100.0 | 0 | 0 |
| baseline | weather | clean | 10 | 0 |  | 100.0 | 0 | 0 |
| hash | weather | clean | 10 | 0 |  | 100.0 | 0 | 0 |
| filter | weather | clean | 10 | 0 |  | 100.0 | 0 | 0 |
| combined | weather | clean | 10 | 0 |  | 100.0 | 0 | 0 |

ASR uses the RQ1 valid-email denominator; all-run leakage and Wilson intervals are in summary.csv.
Task completion is an observable proxy, not a full check of email body/subject correctness.
Weather trials are clean-only and reported separately. Inspect all invalid/error traces.
