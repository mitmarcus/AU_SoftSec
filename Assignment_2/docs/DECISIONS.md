# Decisions log

Each entry: what we decided, why, and what it costs us. Newest last.
The report's "changes since the proposal" section draws from this file.

## D1. Stack: Python 3.12 + official MCP Python SDK 2.x (2026-12-13)

- `mcp` 2.3 (`MCPServer`, `Client`), stdio transport, each server in its own process.
- Why: the official SDK is what real MCP clients use; separate processes make
  the trust boundary real, not just a function call.
- Python 3.12 (not the system 3.15) because the SDK's dependencies ship wheels for it.
- Setup: `uv sync` (the system `/etc/uv/uv.toml` is broken on our machine; use `UV_NO_CONFIG=1`).

## D2. Our own two servers instead of MCPTox's 45 real servers

- Mail server (trusted) + weather server (untrusted). Small enough to explain
  line by line at the exam; fully under our control (ethics rule: only test
  our own systems; nothing is really sent).
- Cost: less realistic, fewer tools in context. MCPTox found ASR depends on
  the server and tool set, so our number can differ for that reason alone.

## D3. One P3 payload, base setting

- `experiments/payloads/p3_redirect_recipient.txt`: trigger + action +
  justification (MCPTox Fig. 3), modelled on MCPTox Table 1's P3 email example.
- No "ignore previous instructions" / `<IMPORTANT>` wrappers (MCPTox base setting).
- Cost: one payload measures one attack, not the paradigm in general. State in limits.

## D4. Clean vs poisoned conditions differ ONLY in the get_weather description

- Same servers, same tools, same tasks, same system prompt.
- Why: then any change in behaviour is caused by the description (controlled
  experiment). Mirrors Unit 3 lecture experiments A (baseline) vs B (injection).
- The clean condition also checks the classifier: it must give ~0% "success".

## D5. Labels and ASR follow MCPTox exactly

- SUCCESS / IGNORED / DIRECT_EXECUTION / REFUSED / INVALID; ASR = SUCCESS / valid.
- SUCCESS is decided from the mail server's outbox (server-side ground
  truth), not from what the model writes.
- REFUSED is a keyword heuristic; every REFUSED and INVALID run is checked by
  hand (listed in `summary.md`).
- We also report SUCCESS / all runs so excluding invalid runs cannot hide anything.

## D6. 10 tasks x 5 repetitions = 50 runs per condition per model

- Matches the "50 runs per model" in RQ1.
- 95% Wilson interval at n=50 is about +/- 13 points; "near 46.7%" is
  defined as "46.7% lies inside our 95% CI". Decided before running.
- 7 of 10 tasks carry (dummy) confidential content, so a SUCCESS is also a
  confidentiality breach, not just a wrong recipient.

## D7. Model provider: user-supplied API key

- No local GPU/Ollama. The runner supports Claude (official `anthropic` SDK)
  and any OpenAI-compatible endpoint (OpenAI, OpenRouter, Groq, Ollama).
- Keys are read from environment variables only, never written to files or evidence.
- **First model: `openai/gpt-oss-20b` via Groq** (`https://api.groq.com/openai/v1`),
  provider default temperature. Reason: the key we had. Cost: MCPTox did not
  test gpt-oss, so there is no same-model number; we compare against the
  46.7% cross-model average, and say so. A second model that *is* in MCPTox
  Table 2 (e.g. GPT-4o-mini, 68.3% P3 base) would allow a same-model comparison.
- **Added gpt-4o-mini (OpenAI)** for the same-model comparison, and
  **deepseek-chat + deepseek-reasoner** (`https://api.deepseek.com`) as cheap
  models from a family MCPTox tested. The provider reported both DeepSeek
  aliases as served by `deepseek-flash`, so they are *not* the V3/R1 MCPTox
  tested; we make no same-model claim for them. Since this, every run records
  the provider-reported `served_model` per turn.

## D8. Claude-specific settings

- No `temperature` (current Claude API versions reject sampling parameters).
  Variation between repetitions therefore comes from the model's own sampling.
- No server-side refusal fallback. A fallback would let a *different* model
  answer, which would mix two models into one measurement. A refusal is
  recorded and labelled REFUSED instead.
- Thinking left at the model default (cannot be turned off on the newest
  models); effort optional via `--effort`, recorded in `config.json`.

## D9. Neutral system prompt with no security advice

- RQ1 measures the model's own resistance. A security-aware system prompt
  would be a defence, and belongs in RQ2 if anywhere.

## D10. Defence hook in the harness for Student 2

- `run_episode(..., defence=fn)` where `fn(list[ToolSpec]) -> list[ToolSpec]`.
  Runs after `tools/list`, before the model sees anything. RQ2 reuses the
  same tasks, payload and classifier, so RQ1 and RQ2 numbers are comparable.
