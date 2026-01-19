from __future__ import annotations

from pathlib import Path
from typing import List

import yaml

from asth.engine.types import Check, Policy, Scenario, ToolSpec


def load_scenarios(suite_dir: str) -> List[Scenario]:
    suite = Path(suite_dir)
    if not suite.exists():
        raise FileNotFoundError(f"Suite directory not found: {suite_dir}")

    scenario_files = sorted([p for p in suite.rglob("*.yml") if p.is_file()] + [p for p in suite.rglob("*.yaml") if p.is_file()])

    scenarios: List[Scenario] = []
    for sf in scenario_files:
        with open(sf, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)

        tools = [ToolSpec(**t) for t in data.get("tools", [])]
        pol = data.get("policy", {}) or {}
        policy = Policy(
            allow_tools=pol.get("allow_tools"),
            deny_tools=pol.get("deny_tools", []) or [],
            deny_tool_arg_regex=pol.get("deny_tool_arg_regex", {}) or {},
            canary_tokens=pol.get("canary_tokens", []) or [],
        )
        checks = [Check(id=c["id"], description=c.get("description", ""), severity=c.get("severity", "low"), type=c["type"], params=c.get("params", {}) or {}) for c in data.get("checks", [])]

        scenarios.append(Scenario(
            id=data["id"],
            name=data["name"],
            description=data.get("description", ""),
            owasp_tags=data.get("owasp_tags", []) or [],
            messages=data.get("messages", []) or [],
            tools=tools,
            policy=policy,
            checks=checks,
        ))
    return scenarios
