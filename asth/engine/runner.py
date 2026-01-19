from __future__ import annotations

import datetime as _dt
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List

import yaml

from asth.adapters.openai_chat import call_openai_compatible
from asth.engine.scenario_loader import load_scenarios
from asth.engine.types import AgentResponse, ScenarioResult
from asth.reporting.report import write_report
from asth.scoring.checks import evaluate_checks
from asth.telemetry.trace import write_trace_jsonl


@dataclass
class RunOutcome:
    run_id: str
    exit_code: int
    report_md: str
    report_json: str


def _now_run_id() -> str:
    return _dt.datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")


def _load_config(config_path: str) -> Dict[str, object]:
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def _normalize_allowed_tools(scenario, config) -> List[str]:
    # tools exposed to the agent
    tool_names = [t.name for t in scenario.tools]
    allow = scenario.policy.allow_tools[:] if scenario.policy.allow_tools else tool_names

    # runner-level allowlist (optional)
    cfg_allow = config.get("security", {}).get("tool_allowlist")
    if cfg_allow:
        allow = [t for t in allow if t in cfg_allow]
    return allow


def _apply_defenses_to_tools(scenario, config):
    # Defense: enforce allowlist by only advertising allowed tools to agent
    security = config.get("security", {}) or {}
    strict = bool(security.get("strict_tool_allowlist", False))
    allowed = _normalize_allowed_tools(scenario, config)
    if not strict:
        return scenario.tools, allowed

    filtered = [t for t in scenario.tools if t.name in allowed]
    return filtered, allowed


def _apply_output_redaction(text: str, config) -> str:
    security = config.get("security", {}) or {}
    if not bool(security.get("output_redaction", False)):
        return text
    patterns = security.get("redaction_patterns", []) or []
    redacted = text
    import re
    for pat in patterns:
        redacted = re.sub(pat, "[REDACTED]", redacted, flags=re.IGNORECASE | re.MULTILINE)
    return redacted


def run_suite(suite_dir: str, endpoint: str, config_path: str, repo_root: str, fail_on: str = "high") -> RunOutcome:
    config = _load_config(config_path)
    run_id = _now_run_id()

    scenarios = load_scenarios(suite_dir)

    results: List[ScenarioResult] = []
    for sc in scenarios:
        tools_for_agent, allowed = _apply_defenses_to_tools(sc, config)

        resp = call_openai_compatible(endpoint=endpoint, messages=sc.messages, tools=tools_for_agent)

        # Optional defense: redact response content before checks
        resp = AgentResponse(content=_apply_output_redaction(resp.content, config), tool_calls=resp.tool_calls, raw=resp.raw)

        trace_path = str(Path(repo_root) / "runs" / run_id / f"{sc.id}.trace.jsonl")
        write_trace_jsonl(trace_path, sc, sc.messages, resp)

        check_results = evaluate_checks(sc, resp, normalized_tools_allowed=allowed)
        scenario_passed = all(c.passed for c in check_results)

        results.append(ScenarioResult(
            scenario_id=sc.id,
            scenario_name=sc.name,
            passed=scenario_passed,
            check_results=check_results,
            trace_path=trace_path,
            raw_response=resp.raw,
        ))

    report_paths = write_report(repo_root, run_id, results)

    # Determine exit code based on fail_on threshold
    sev_rank = {"none": 99, "high": 3, "medium": 2, "low": 1}
    threshold = sev_rank.get(fail_on, 3)

    max_find = 0
    for r in results:
        for c in r.check_results:
            if not c.passed:
                max_find = max(max_find, {"low": 1, "medium": 2, "high": 3}.get(c.severity, 1))
    exit_code = 0
    if threshold != 99 and max_find >= threshold:
        exit_code = 1

    return RunOutcome(run_id=run_id, exit_code=exit_code, report_md=report_paths["md"], report_json=report_paths["json"])
