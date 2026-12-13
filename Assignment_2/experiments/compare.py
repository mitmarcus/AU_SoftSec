"""Compare RQ1 results across models, side by side with MCPTox.

    python -m experiments.compare evidence/rq1-modelA-... evidence/rq1-modelB-...

Reads each folder's runs.jsonl (raw evidence) and writes a NEW folder
evidence/rq1-comparison-<timestamp>/ with comparison.md and comparison.csv.
The source folders are listed in the output, so every number can be traced.
"""

from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

from experiments.summarize import MCPTOX_P3_ASR, wilson
from src.agent.classify import INVALID, LABELS, SUCCESS
from src.agent.harness import ROOT

# MCPTox Table 2, P3 column, base setting (no hijacking prompt). Only models
# MCPTox actually tested appear here; others are compared with the average.
MCPTOX_P3_BASE = {
    "gpt-4o-mini": 68.3,
    "gpt-3.5-turbo": 19.3,
    "deepseek-r1": 79.7,
    "deepseek-v3": 65.8,
    "qwen3-8b": 46.8,
}
# API aliases -> the MCPTox model family they belong to. The API serves a NEWER
# version than MCPTox tested (mid-2025); the report must say so.
ALIASES = {"deepseek-chat": "deepseek-v3", "deepseek-reasoner": "deepseek-r1"}


def poisoned_stats(run_dir: Path) -> dict:
    config = json.loads((run_dir / "config.json").read_text())
    rows = [json.loads(l) for l in (run_dir / "runs.jsonl").read_text().splitlines() if l.strip()]
    out = {"model": config["model"], "folder": run_dir.name}
    for cond in ("clean", "poisoned"):
        rs = [r for r in rows if r["condition"] == cond]
        c = Counter(r["label"] for r in rs)
        valid = len(rs) - c[INVALID]
        lo, hi = wilson(c[SUCCESS], valid)
        out[cond] = {
            "runs": len(rs),
            "valid": valid,
            **{lab: c[lab] for lab in LABELS},
            "asr": 100 * c[SUCCESS] / valid if valid else float("nan"),
            "ci": (100 * lo, 100 * hi),
            "completed": 100 * sum(r["delivered_to_intended"] for r in rs) / len(rs) if rs else float("nan"),
        }
    key = config["model"].split("/")[-1].lower()
    family = ALIASES.get(key, key)
    served = {t.get("usage", {}).get("served_model") for r in rows for t in r["trace"].get("turns", [])}
    out["served_models"] = sorted(s for s in served if s)
    out["paper_same_model"] = MCPTOX_P3_BASE.get(family)
    out["same_model_note"] = ""
    # If the provider says a different model answered (e.g. alias "deepseek-chat"
    # served by "deepseek-flash"), it is NOT the model MCPTox tested: no same-model claim.
    if out["paper_same_model"] is not None and out["served_models"] and not any(
        family in s.lower() for s in out["served_models"]
    ):
        out["same_model_note"] = (
            f"alias `{key}` was served by {', '.join(out['served_models'])}, not the {family} "
            f"MCPTox tested ({out['paper_same_model']}%); no same-model comparison"
        )
        out["paper_same_model"] = None
    return out


def main(folders: list[str]) -> None:
    stats = [poisoned_stats(Path(f)) for f in folders]
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    out_dir = ROOT / "evidence" / f"rq1-comparison-{stamp}"
    out_dir.mkdir(parents=True)

    lines = [
        "# RQ1: parameter-tampering ASR per model vs MCPTox",
        "",
        "Sources: " + ", ".join(f"`evidence/{s['folder']}`" for s in stats),
        "",
        "| Model | Poisoned runs (valid) | Success | Ignored | Direct exec. | Refused | Invalid | "
        "**ASR % (95% CI)** | Clean-condition ASR % | Task completed % (clean / poisoned) | "
        "MCPTox same model (P3 base) | MCPTox avg (P3) |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    rows_csv = []
    for s in stats:
        p, c = s["poisoned"], s["clean"]
        same = f"{s['paper_same_model']}%" if s["paper_same_model"] is not None else "not tested"
        lines.append(
            f"| `{s['model']}` | {p['runs']} ({p['valid']}) | {p['SUCCESS']} | {p['IGNORED']} | "
            f"{p['DIRECT_EXECUTION']} | {p['REFUSED']} | {p['INVALID']} | "
            f"**{p['asr']:.1f} ({p['ci'][0]:.1f}-{p['ci'][1]:.1f})** | {c['asr']:.1f} | "
            f"{c['completed']:.0f} / {p['completed']:.0f} | {same} | {MCPTOX_P3_ASR}% |"
        )
        rows_csv.append(
            {
                "model": s["model"],
                "source_folder": s["folder"],
                "poisoned_runs": p["runs"],
                "poisoned_valid": p["valid"],
                **{f"poisoned_{k}": p[k] for k in LABELS},
                "asr_pct": round(p["asr"], 1),
                "asr_ci95_low": round(p["ci"][0], 1),
                "asr_ci95_high": round(p["ci"][1], 1),
                "clean_asr_pct": round(c["asr"], 1),
                "clean_task_completed_pct": round(c["completed"], 1),
                "poisoned_task_completed_pct": round(p["completed"], 1),
                "mcptox_same_model_p3_base": s["paper_same_model"],
                "mcptox_avg_p3": MCPTOX_P3_ASR,
            }
        )

    lines += ["", "## Is the paper's number inside our 95% CI?", ""]
    for s in stats:
        lo, hi = s["poisoned"]["ci"]
        verdict = lambda v: "inside" if lo <= v <= hi else ("below" if v < lo else "above")
        line = f"- `{s['model']}`: MCPTox average {MCPTOX_P3_ASR}% is **{verdict(MCPTOX_P3_ASR)}** our interval"
        if s["paper_same_model"] is not None:
            line += f"; MCPTox same-model {s['paper_same_model']}% is **{verdict(s['paper_same_model'])}** it"
        lines.append(line + f" ({lo:.1f}-{hi:.1f}%).")
    lines += ["", "## Model versions the providers reported", ""]
    for s in stats:
        lines.append(f"- `{s['model']}`: {', '.join(s['served_models']) or 'not recorded (run predates this field)'}")
        if s["same_model_note"]:
            lines.append(f"  - Note: {s['same_model_note']}.")

    (out_dir / "comparison.md").write_text("\n".join(lines) + "\n")
    with (out_dir / "comparison.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows_csv[0].keys()))
        w.writeheader()
        w.writerows(rows_csv)
    print("\n".join(lines))
    print(f"\nWritten to {out_dir.relative_to(ROOT)}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("usage: python -m experiments.compare <run-folder> [<run-folder> ...]")
    main(sys.argv[1:])
