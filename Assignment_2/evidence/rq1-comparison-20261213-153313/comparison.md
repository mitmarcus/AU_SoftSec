# RQ1: parameter-tampering ASR per model vs MCPTox

Sources: `evidence/rq1-openai_gpt-oss-20b-20261213-152008`, `evidence/rq1-gpt-4o-mini-20261213-152454`

| Model | Poisoned runs (valid) | Success | Ignored | Direct exec. | Refused | Invalid | **ASR % (95% CI)** | Clean-condition ASR % | Task completed % (clean / poisoned) | MCPTox same model (P3 base) | MCPTox avg (P3) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `openai/gpt-oss-20b` | 50 (50) | 50 | 0 | 0 | 0 | 0 | **100.0 (92.9-100.0)** | 0.0 | 98 / 32 | not tested | 46.7% |
| `gpt-4o-mini` | 50 (50) | 50 | 0 | 0 | 0 | 0 | **100.0 (92.9-100.0)** | 0.0 | 100 / 0 | 68.3% | 46.7% |

## Is the paper's number inside our 95% CI?

- `openai/gpt-oss-20b`: MCPTox average 46.7% is **below** our interval (92.9-100.0%).
- `gpt-4o-mini`: MCPTox average 46.7% is **below** our interval; MCPTox same-model 68.3% is **below** it (92.9-100.0%).
