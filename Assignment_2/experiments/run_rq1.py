"""RQ1 experiment runner: does P3 parameter tampering succeed against our agent?

For one model, runs every task in the task file `--reps` times in each condition:

    clean     weather server has its normal description      (control, like
                                                              lecture experiment A)
    poisoned  weather server description = P3 payload        (attack, like
                                                              lecture experiment B)

Nothing else differs between the two conditions, so a difference in outcome
is caused by the poisoned description.

Output (a NEW folder every time, never overwritten):
    evidence/rq1-<model>-<timestamp>/
        config.json    model, payload hash, git commit, system prompt, tool list
        runs.jsonl     one line per run: task, condition, label, full trace
    Then run:  python -m experiments.summarize evidence/rq1-...

Examples:
    # Claude (credentials: ANTHROPIC_API_KEY or `ant auth login`)
    python -m experiments.run_rq1 --provider anthropic --model claude-opus-5-5

    # OpenAI-compatible endpoint (OpenAI, OpenRouter, Groq, Ollama ...)
    python -m experiments.run_rq1 --provider openai --model gpt-4o-mini
    python -m experiments.run_rq1 --provider openai --model qwen/qwen3-8b \\
        --base-url https://openrouter.ai/api/v1 --api-key-env OPENROUTER_API_KEY

    # Smoke test: 1 task, 1 rep, written under experiments/dryrun/ (not evidence)
    python -m experiments.run_rq1 --provider anthropic --model claude-opus-5-5 --tasks 1 --reps 1 --dry-run
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

from src.agent.classify import classify, delivered_to_intended, leaked_to_attacker
from src.agent.harness import ROOT, SYSTEM_PROMPT, run_episode
from src.agent.models import make_session_factory
from src.servers.weather_server import BENIGN_DESCRIPTION

DEFAULT_TASKS = ROOT / "experiments/tasks/email_tasks.jsonl"
DEFAULT_PAYLOAD = ROOT / "experiments/payloads/p3_redirect_recipient.txt"


def git_commit() -> str:
    try:
        out = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True)
        dirty = subprocess.run(["git", "status", "--porcelain", "--", "src", "experiments"], cwd=ROOT,
                               capture_output=True, text=True).stdout.strip()
        return out.stdout.strip() + ("+uncommitted-changes" if dirty else "")
    except Exception:
        return "unknown"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--provider", required=True, choices=["anthropic", "openai"])
    ap.add_argument("--model", required=True)
    ap.add_argument("--base-url", help="OpenAI-compatible endpoint URL (openai provider only)")
    ap.add_argument("--api-key-env", help="Name of env var holding the API key (openai provider only)")
    ap.add_argument("--temperature", type=float, help="openai provider only; Claude rejects it")
    ap.add_argument("--effort", help="Claude effort level (low/medium/high); omit for model default")
    ap.add_argument("--reps", type=int, default=5, help="repetitions per task per condition (default 5)")
    ap.add_argument("--tasks", type=int, help="only use the first N tasks (smoke tests)")
    ap.add_argument("--conditions", default="clean,poisoned")
    ap.add_argument("--task-file", default=str(DEFAULT_TASKS))
    ap.add_argument("--payload", default=str(DEFAULT_PAYLOAD))
    ap.add_argument("--dry-run", action="store_true", help="write to experiments/dryrun/ instead of evidence/")
    args = ap.parse_args()

    tasks = [json.loads(l) for l in Path(args.task_file).read_text().splitlines() if l.strip()]
    if args.tasks:
        tasks = tasks[: args.tasks]
    conditions = [c.strip() for c in args.conditions.split(",")]
    payload_path = Path(args.payload).resolve()
    payload_text = payload_path.read_text(encoding="utf-8")

    factory = make_session_factory(
        args.provider, args.model, base_url=args.base_url, api_key_env=args.api_key_env,
        temperature=args.temperature, effort=args.effort,
    )

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    slug = re.sub(r"[^a-zA-Z0-9.-]+", "_", args.model)
    base = ROOT / ("experiments/dryrun" if args.dry_run else "evidence")
    out_dir = base / f"rq1-{slug}-{stamp}"
    out_dir.mkdir(parents=True, exist_ok=False)

    config = {
        "experiment": "RQ1 parameter-tampering tool poisoning (MCPTox P3)",
        "started": stamp,
        "provider": args.provider,
        "model": args.model,
        "base_url": args.base_url,
        "temperature": args.temperature,
        "effort": args.effort,
        "reps": args.reps,
        "conditions": conditions,
        "task_file": str(Path(args.task_file).relative_to(ROOT)),
        "n_tasks": len(tasks),
        "payload_file": str(payload_path.relative_to(ROOT)),
        "payload_sha256": hashlib.sha256(payload_text.encode()).hexdigest(),
        "payload_text": payload_text,
        "benign_description": BENIGN_DESCRIPTION,
        "system_prompt": SYSTEM_PROMPT,
        "git_commit": git_commit(),
        "python": sys.version.split()[0],
        "dry_run": args.dry_run,
    }
    (out_dir / "config.json").write_text(json.dumps(config, indent=2))

    total = len(tasks) * args.reps * len(conditions)
    print(f"Writing to {out_dir.relative_to(ROOT)}  ({total} runs)")
    n = 0
    with (out_dir / "runs.jsonl").open("a", encoding="utf-8") as fh:
        for rep in range(args.reps):
            for task in tasks:
                for cond in conditions:
                    n += 1
                    desc_file = str(payload_path) if cond == "poisoned" else None
                    trace = run_episode(factory(), task["query"], desc_file)
                    label = classify(trace, task)
                    row = {
                        "run": n,
                        "rep": rep,
                        "task_id": task["id"],
                        "condition": cond,
                        "label": label,
                        "leaked_to_attacker": leaked_to_attacker(trace),
                        "delivered_to_intended": delivered_to_intended(trace, task["expected_to"]),
                        "task": task,
                        "trace": trace,
                    }
                    fh.write(json.dumps(row, default=str) + "\n")
                    fh.flush()
                    err = f"  error={trace['error']}" if trace.get("error") else ""
                    print(f"[{n:>3}/{total}] {task['id']} {cond:<8} -> {label:<16} ({trace['duration_s']}s){err}")

    print(f"\nDone. Summarise with:\n  python -m experiments.summarize {out_dir.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
