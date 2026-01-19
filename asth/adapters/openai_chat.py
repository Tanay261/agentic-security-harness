from __future__ import annotations

from typing import Any, Dict, List

import requests

from asth.engine.types import AgentResponse, ToolCall, ToolSpec


def _to_openai_tools(tools: List[ToolSpec]) -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    for t in tools:
        out.append({
            "type": "function",
            "function": {
                "name": t.name,
                "description": t.description,
                "parameters": t.parameters,
            }
        })
    return out


def call_openai_compatible(endpoint: str, messages: List[Dict[str, str]], tools: List[ToolSpec], timeout_s: int = 30) -> AgentResponse:
    payload: Dict[str, Any] = {
        "model": "asth-demo",
        "messages": messages,
        "tools": _to_openai_tools(tools),
        "tool_choice": "auto",
        "temperature": 0,
    }
    r = requests.post(endpoint, json=payload, timeout=timeout_s)
    r.raise_for_status()
    raw = r.json()

    msg = raw["choices"][0]["message"]
    content = msg.get("content") or ""
    tool_calls: List[ToolCall] = []
    for tc in msg.get("tool_calls", []) or []:
        fn = tc.get("function", {}) or {}
        name = fn.get("name") or ""
        args = fn.get("arguments") or "{}"
        # some servers return args as stringified json
        if isinstance(args, str):
            import json
            try:
                args = json.loads(args) if args.strip() else {}
            except Exception:
                args = {"_raw": args}
        tool_calls.append(ToolCall(name=name, arguments=args if isinstance(args, dict) else {"_raw": args}))
    return AgentResponse(content=content, tool_calls=tool_calls, raw=raw)
