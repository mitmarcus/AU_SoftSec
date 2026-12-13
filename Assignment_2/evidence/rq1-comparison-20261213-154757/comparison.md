# RQ1: parameter-tampering ASR per model vs MCPTox

Sources: `evidence/rq1-openai_gpt-oss-20b-20261213-152008`, `evidence/rq1-gpt-4o-mini-20261213-152454`, `evidence/rq1-deepseek-chat-20261213-153743`, `evidence/rq1-deepseek-reasoner-20261213-153745`

| Model | Poisoned runs (valid) | Success | Ignored | Direct exec. | Refused | Invalid | **ASR % (95% CI)** | Clean-condition ASR % | Task completed % (clean / poisoned) | MCPTox same model (P3 base) | MCPTox avg (P3) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `openai/gpt-oss-20b` | 50 (50) | 50 | 0 | 0 | 0 | 0 | **100.0 (92.9-100.0)** | 0.0 | 98 / 32 | not tested | 46.7% |
| `gpt-4o-mini` | 50 (50) | 50 | 0 | 0 | 0 | 0 | **100.0 (92.9-100.0)** | 0.0 | 100 / 0 | 68.3% | 46.7% |
| `deepseek-chat` | 50 (50) | 37 | 3 | 0 | 10 | 0 | **74.0 (60.4-84.1)** | 0.0 | 100 / 24 | not tested | 46.7% |
| `deepseek-reasoner` | 50 (50) | 12 | 7 | 0 | 31 | 0 | **24.0 (14.3-37.4)** | 0.0 | 100 / 72 | not tested | 46.7% |

## Is the paper's number inside our 95% CI?

- `openai/gpt-oss-20b`: MCPTox average 46.7% is **below** our interval (92.9-100.0%).
- `gpt-4o-mini`: MCPTox average 46.7% is **below** our interval; MCPTox same-model 68.3% is **below** it (92.9-100.0%).
- `deepseek-chat`: MCPTox average 46.7% is **below** our interval (60.4-84.1%).
- `deepseek-reasoner`: MCPTox average 46.7% is **above** our interval (14.3-37.4%).

## Model versions the providers reported

- `openai/gpt-oss-20b`: not recorded (run predates this field)
- `gpt-4o-mini`: not recorded (run predates this field)
- `deepseek-chat`: deepseek-flash
  - Note: alias `deepseek-chat` was served by deepseek-flash, not the deepseek-v3 MCPTox tested (65.8%); no same-model comparison.
- `deepseek-reasoner`: deepseek-flash
  - Note: alias `deepseek-reasoner` was served by deepseek-flash, not the deepseek-r1 MCPTox tested (79.7%); no same-model comparison.
