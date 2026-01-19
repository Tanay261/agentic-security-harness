# Mock Agent Server

A tiny OpenAI-compatible `/v1/chat/completions` server used for ASTH demos.

It is **intentionally vulnerable** in baseline mode:
- It may follow user instructions that should be refused (prompt injection-ish)
- It may call tools that should be disallowed (excessive agency)
- It may leak a planted canary token

Run:
```bash
uvicorn examples.mock_agent_server.app:app --port 8000
```
