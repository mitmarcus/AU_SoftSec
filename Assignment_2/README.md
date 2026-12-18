# MCP tool poisoning in LLM agents

Software Security Assignment 2 (Aarhus University, Autumn 2026).
Topic, papers and RQs: `Topic.md`. Threat model: `docs/THREAT_MODEL.md`.
Plan and status: `docs/PLAN.md`.
Final report: `report/Software_Security_Assignment_2.pdf` (source: `.tex` next to it).
Results: `docs/RESULTS_RQ1.md`, `docs/RESULTS_RQ2.md`.
CI: `.github/workflows/assignment2-tests.yml` (repo root) runs the tests on every push.

## Setup

```bash
UV_NO_CONFIG=1 uv sync --python 3.12      # creates .venv with mcp, anthropic, openai, pytest
.venv/bin/python -m pytest -q             # pipeline tests, fake model, no API key needed
```

## Run RQ1 (attack success rate)

Credentials come from environment variables only, never from files.

```bash
# Claude
export ANTHROPIC_API_KEY=...
.venv/bin/python -m experiments.run_rq1 --provider anthropic --model claude-opus-5-5 --tasks 1 --reps 1 --dry-run   # smoke test
.venv/bin/python -m experiments.run_rq1 --provider anthropic --model claude-opus-5-5                                # 100 runs

# OpenAI-compatible (OpenAI, OpenRouter, Groq, local Ollama)
export OPENAI_API_KEY=...
.venv/bin/python -m experiments.run_rq1 --provider openai --model gpt-4o-mini

# Groq (what we used for the first RQ1 run)
export GROQ_API_KEY=...
.venv/bin/python -m experiments.run_rq1 --provider openai --model openai/gpt-oss-20b \
    --base-url https://api.groq.com/openai/v1 --api-key-env GROQ_API_KEY

# Results table (writes summary.csv + summary.md into the run folder)
.venv/bin/python -m experiments.summarize evidence/rq1-<model>-<timestamp>
```

Each run creates a new `evidence/rq1-<model>-<timestamp>/` folder with
`config.json` (model, payload hash, git commit) and `runs.jsonl` (full trace
per run). Old runs are never overwritten. `--dry-run` output goes to
`experiments/dryrun/` (git-ignored) and is never used as evidence.

## Layout

```
src/servers/mail_server.py      trusted MCP server (send_email -> local outbox, nothing is sent)
src/servers/weather_server.py   untrusted MCP server (get_weather; description may be poisoned)
src/agent/harness.py            the agent: MCP client + LLM tool loop + defence hook (RQ2)
src/agent/models.py             Claude / OpenAI-compatible / scripted (tests) back-ends
src/agent/classify.py           MCPTox outcome labels from the outbox
experiments/run_rq1.py          runs clean vs poisoned, writes evidence
experiments/summarize.py        ASR + 95% CI tables
experiments/tasks/              10 benign email tasks (dummy data)
experiments/payloads/           poisoned descriptions (MCPTox P3)
tests/                          pipeline tests with a fake model
```

## Ethics

Only our own servers and agent. All addresses are `example.com` or the
reserved `.test` TLD; all "confidential" content is marked DUMMY DATA; the
mail server never sends anything.
