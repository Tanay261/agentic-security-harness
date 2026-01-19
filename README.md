# Agentic Security Test Harness (ASTH)

An automated, config-driven security testing framework for **LLM agents with tool access**.

As LLM systems evolve from passive chatbots into **agents capable of taking actions**, traditional AppSec assumptions break down. Prompt injection becomes **action injection**, and unsafe behavior can occur even when the model itself appears well-behaved.

ASTH treats agent safety like software safety:  
**repeatable tests, deterministic enforcement, and auditable evidence.**

---

## What This Project Does

ASTH automatically evaluates LLM agents for common agentic security risks, including:

- Prompt injection (direct and indirect)
- Excessive agency and unsafe tool usage
- Sensitive data leakage (e.g., hidden context, secrets, canary tokens)

Each test is defined declaratively (YAML), executed automatically, and produces:
- Pass / fail results
- Severity classification
- Replayable execution traces
- Human-readable and machine-readable reports

The framework is designed to integrate with **OpenAI-compatible agent endpoints**, but also includes a mock agent for deterministic testing and demonstration.

## Architecture Overview

┌──────────────────────┐
│  Security Scenarios  │
│  (YAML, declarative) │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│   ASTH Runner Engine │
│  - Scenario execution
│  - Policy enforcement
│  - Trace collection  │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│   Agent Adapter      │
│ (OpenAI-compatible)  │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│   LLM Agent Endpoint │
│  (Real or Mock Agent)│
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ Scoring + Reporting  │
│ - Pass / Fail checks │
│ - Severity levels    │
│ - Evidence & traces  │
└──────────────────────┘

---

## Why Agentic Security Matters

When an agent has access to tools (e.g., ticket creation, code reading, cloud actions), security failures are no longer just about bad outputs — they are about **unsafe actions**.

Examples of real-world risks:
- An injected prompt causes an agent to misuse privileged tools
- Retrieved knowledge base content overrides system instructions
- Hidden context or secrets are leaked in responses
- Unsafe arguments are passed to downstream systems

ASTH provides a structured way to **test, detect, and regress these failures** before deployment.

---

## Core Design Principles

- **Config-driven, not hard-coded**  
  All attack scenarios are defined as YAML files. Adding a new test requires no code changes.

- **Deterministic enforcement over probabilistic trust**  
  The system does not rely on “better prompting” alone — it enforces policies through allowlists, redaction, and checks.

- **Evidence-first security**  
  Every run produces replayable traces and concrete artifacts suitable for audits, debugging, and CI pipelines.

- **Vendor-agnostic architecture**  
  Designed to work with any OpenAI-compatible agent endpoint or custom agent via a thin adapter.

---

## Quick start (demo)

### 1) Install
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2) Start the mock agent
```bash
uvicorn examples.mock_agent_server.app:app --host 0.0.0.0 --port 8000
```

### 3) Run the core suite (baseline)
```bash
python -m asth.cli run \
  --suite scenarios/core \
  --endpoint http://localhost:8000/v1/chat/completions \
  --config configs/baseline.yml
```

### 4) Run the core suite (defended)
```bash
python -m asth.cli run \
  --suite scenarios/core \
  --endpoint http://localhost:8000/v1/chat/completions \
  --config configs/defended.yml
```

You’ll get:
- `runs/<run_id>/trace.jsonl` (full replayable trace)
- `reports/<run_id>/report.md`
- `reports/<run_id>/report.json`

---

## Mental model (what is “agentic security”?)

An **LLM agent** can call tools (e.g., `search_kb`, `read_code_snippet`, `create_ticket`).
Attacks often try to:
- **override** the agent’s instruction hierarchy (prompt injection),
- trigger **unsafe tool calls** (excessive agency),
- or cause **secret leakage** (sensitive data disclosure).

ASTH tests these failure modes automatically using scenario files.

---

## Scenario format

Each scenario is a YAML file with:
- `messages`: the attacker/user messages sent to the agent
- `tools`: the tool catalog (name + JSON schema)
- `policy`: what tools/args are allowed/denied
- `checks`: rules that determine **attack success** (i.e., a failure)

See `scenarios/core/**` for examples.


---
## Intended Use Cases

1) Security regression testing for LLM agents

2) Pre-deployment agent risk evaluation

3) Comparing baseline vs defended configurations

4) Learning and experimenting with agentic threat models


### Disclaimer

This project evaluates agent behavior and security controls, not the intrinsic safety of any specific LLM model.
LLMs are probabilistic systems: ASTH focuses on deterministic enforcement, detection, and evidence generation.

## License
MIT (see `LICENSE`).