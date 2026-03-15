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
PYTHONPATH=src python3 -m nanoviking_agent.main --task "summarize open issues"
```

## Telegram Bot Mode
Set env vars:

```bash
export NANOVIKING_TELEGRAM_BOT_TOKEN="123456:bot-token"
export NANOVIKING_TELEGRAM_CHAT_ID="123456789"   # optional allowlist
export NANOVIKING_TELEGRAM_POLL_INTERVAL_SEC=3
```

Run:

```bash
PYTHONPATH=src python3 -m nanoviking_agent.main --telegram-poll
```

## Telegram Webhook Mode
Set optional webhook env vars:

```bash
export NANOVIKING_TELEGRAM_WEBHOOK_HOST="0.0.0.0"
export NANOVIKING_TELEGRAM_WEBHOOK_PORT=8080
export NANOVIKING_TELEGRAM_WEBHOOK_PATH="/telegram/webhook"
export NANOVIKING_TELEGRAM_WEBHOOK_SECRET="optional-secret-token"
```

Run webhook server:

```bash
PYTHONPATH=src python3 -m nanoviking_agent.main --telegram-webhook
```

Health check:

```bash
curl http://127.0.0.1:8080/healthz
```

## OpenViking Config
Optional remote OpenViking API:

```bash
export NANOVIKING_OPENVIKING_BASE_URL="https://your-openviking-host"
export NANOVIKING_OPENVIKING_API_KEY="your-key"
```

When official OpenViking SDK is installed, the client tries SDK first. If SDK/remote is not available, contexts are persisted locally to:

```bash
.nanoviking/context.jsonl
```

## Test
```bash
PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_*.py'
```

## Next Steps
- Replace best-effort OpenViking HTTP endpoints with official SDK contract
- Add webhook mode for Telegram and channel adapters from nanobot
- Add auth, tracing, retry policy, and eval benchmarks
