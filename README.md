# Autonomous Business AI Agent

Production-structured Python project for an autonomous AI assistant that can act as:
- Business strategist
- Financial analyst
- Market researcher
- Professional communication assistant

It includes autonomous daily runs, persistent memory, task planning, and tool integrations.

## Features

- FastAPI service with clean endpoints
- Autonomous agent execution with optional LangChain + OpenAI model usage
- Persistent conversation memory in JSON storage
- Tooling:
  - Web search (DuckDuckGo)
  - Stock analysis (Yahoo Finance via `yfinance`)
  - Safe calculator
- Daily scheduler using APScheduler
- Structured response format:
  - Situation Analysis
  - Recommendations
  - Execution Plan
  - Risks
  - Next Steps

## Project Structure

```text
agent/
├── main.py
├── agent.py
├── tools.py
├── memory.py
├── scheduler.py
├── config.py
├── requirements.txt
└── README.md
```

## Environment Variables

Create `.env` in the `agent/` folder:

```env
# Optional, enables LLM-driven responses via LangChain
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=gpt-4o-mini

APP_HOST=127.0.0.1
APP_PORT=8000

SCHEDULER_ENABLED=true
DAILY_CRON_HOUR=8
DAILY_CRON_MINUTE=0
DAILY_TIMEZONE=UTC

STOCK_PERIOD=1mo
STOCK_INTERVAL=1d
MAX_MEMORY_ITEMS=200
```

If `OPENAI_API_KEY` is not set, the agent still runs with robust heuristic fallback mode.

## Setup and Run

1. Open terminal in the `agent/` directory.
2. Create a virtual environment:
   - Windows (PowerShell): `python -m venv .venv`
3. Activate virtual environment:
   - Windows (PowerShell): `.venv\Scripts\Activate.ps1`
4. Install dependencies:
   - `pip install -r requirements.txt`
5. Start API server:
   - `uvicorn main:app --host 127.0.0.1 --port 8000 --reload`

## API Endpoints

- `GET /health`  
  Health check.

- `POST /agent/run`  
  Run the agent manually with an objective and optional tools.

  Example payload:
  ```json
  {
    "goal": "Create a launch strategy for an AI bookkeeping startup",
    "context": "Targeting freelancers in India",
    "search_query": "AI bookkeeping trends 2026",
    "stock_ticker": "MSFT",
    "calculation": "(25000*0.18)-1200"
  }
  ```

- `POST /agent/autonomous/daily`  
  Trigger daily autonomous cycle immediately.

- `GET /memory/recent?limit=10`  
  Fetch recent memory entries.

## Daily Autonomous Behavior

- Scheduler auto-runs one daily strategic cycle at configured cron time.
- The daily run proactively generates:
  - One business growth idea
  - One financial health focus
  - One market watch item
- All outputs are persisted into memory for continuous context.

## Notes

- Stock analysis is informational only and does not guarantee performance.
- This project is ready for extension with database-backed memory, auth, and deployment pipelines.
