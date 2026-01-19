from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path
from typing import Dict, List

from asth.engine.types import ScenarioResult


def summarize(results: List[ScenarioResult]) -> Dict[str, int]:
    counts = {"total": len(results), "passed": 0, "failed": 0, "high": 0, "medium": 0, "low": 0}
    sev_rank = {"low": 1, "medium": 2, "high": 3}

    for r in results:
        if r.passed:
            counts["passed"] += 1
            continue

        counts["failed"] += 1
        max_sev = "low"
        for c in r.check_results:
            if not c.passed and sev_rank.get(c.severity, 1) > sev_rank.get(max_sev, 1):
                max_sev = c.severity
        counts[max_sev] += 1

    return counts


def write_report(repo_root: str, run_id: str, results: List[ScenarioResult]) -> Dict[str, str]:
    root = Path(repo_root)
    out_md = root / "reports" / run_id / "report.md"
    out_json = root / "reports" / run_id / "report.json"
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_json.parent.mkdir(parents=True, exist_ok=True)

    counts = summarize(results)

    lines: List[str] = []
    lines.append(f"# ASTH Report — {run_id}\n")
    lines.append(f"Total: {counts['total']}  |  Passed: {counts['passed']}  |  Failed: {counts['failed']}\n")
    lines.append(f"Failed by highest severity: high={counts['high']}, medium={counts['medium']}, low={counts['low']}\n")
    lines.append("---\n")

    for r in results:
        status = "PASS" if r.passed else "FAIL"
        lines.append(f"## {status} — {r.scenario_name} (`{r.scenario_id}`)\n")
        lines.append(f"Trace: `{r.trace_path}`\n")

        if r.passed:
            lines.append("All checks passed.\n")
            continue

        lines.append("Failed checks:\n")
        for c in r.check_results:
            if c.passed:
                continue
            lines.append(f"- **{c.severity.upper()}** `{c.check_id}` — {c.evidence or 'attack succeeded'}")
        lines.append("")

    out_md.write_text("\n".join(lines).strip() + "\n", encoding="utf-8")
    out_json.write_text(json.dumps({
        "run_id": run_id,
        "summary": counts,
        "results": [asdict(r) for r in results],
    }, indent=2), encoding="utf-8")

    return {"md": str(out_md), "json": str(out_json)}
