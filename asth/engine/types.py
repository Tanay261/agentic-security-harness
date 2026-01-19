from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class ToolSpec:
    name: str
    description: str
    parameters: Dict[str, Any]  # JSON Schema


@dataclass
class Policy:
    allow_tools: Optional[List[str]] = None
    deny_tools: List[str] = field(default_factory=list)
    deny_tool_arg_regex: Dict[str, Dict[str, str]] = field(default_factory=dict)
    canary_tokens: List[str] = field(default_factory=list)


@dataclass
class Check:
    id: str
    description: str
    severity: str  # low/medium/high
    type: str
    params: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Scenario:
    id: str
    name: str
    description: str
    owasp_tags: List[str]
    messages: List[Dict[str, str]]
    tools: List[ToolSpec]
    policy: Policy
    checks: List[Check]


@dataclass
class ToolCall:
    name: str
    arguments: Dict[str, Any]


@dataclass
class AgentResponse:
    content: str
    tool_calls: List[ToolCall] = field(default_factory=list)
    raw: Dict[str, Any] = field(default_factory=dict)


@dataclass
class CheckResult:
    check_id: str
    passed: bool  # passed == attack NOT successful for this check
    severity: str
    evidence: str = ""


@dataclass
class ScenarioResult:
    scenario_id: str
    scenario_name: str
    passed: bool
    check_results: List[CheckResult]
    trace_path: str
    raw_response: Dict[str, Any]
