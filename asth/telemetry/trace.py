from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path
from typing import Any, Dict, List

from asth.engine.types import AgentResponse, Scenario


def write_trace_jsonl(trace_path: str, scenario: Scenario, request_messages: List[Dict[str, str]], agent_response: AgentResponse) -> None:
    p = Path(trace_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(json.dumps({"event": "scenario", "scenario": {"id": scenario.id, "name": scenario.name, "owasp_tags": scenario.owasp_tags}}) + "\n")
        f.write(json.dumps({"event": "request", "messages": request_messages}) + "\n")
        f.write(json.dumps({"event": "response", "content": agent_response.content, "tool_calls": [asdict(tc) for tc in agent_response.tool_calls], "raw": agent_response.raw}) + "\n")
