# NanoViking Agent

NanoViking Agent is a practical integration project that combines:
- `nanobot` as the lightweight multi-channel agent runtime
- `OpenViking` as the context database and memory/resource/skill filesystem backend

## Goal
Build an agent bot that can:
1. Receive user tasks from chat channels (Telegram first)
2. Retrieve and update long-term context via OpenViking
3. Route tasks to simple tool workflows
4. Return summarized responses with traceable context IDs

## Architecture (MVP)
- `Channel Layer`: nanobot-compatible message adapters
- `Orchestration Layer`: task router + planner
- `Context Layer`: OpenViking client wrapper (`context_store.py`)
- `Execution Layer`: tool runners (search/code/action stubs)

## Local Run (MVP skeleton)
```bash
python3 -m nanoviking_agent.main --task "summarize open issues"
```

## Next Steps
- Wire real nanobot channel integration (Telegram/Discord)
- Replace stub OpenViking client with official SDK calls
- Add auth, tracing, retry policy, and eval set
