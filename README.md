# Market News Assistant

A FastAPI backend that reads company news from a feed, extracts events and sentiment with quotes into SQLite, and answers user questions in chat.

## Setup and Run

### Docker 

```bash
docker build -t market-news . && docker run --rm -p 8000:8000 -e GEMINI_API_KEY="$GEMINI_API_KEY" market-news
```

*(If the feed runs on your host machine, pass `"feed_url": "http://host.docker.internal:9000"` to `POST /ingest`.)*

### Local Python

```bash
pip install -r requirements.txt && uvicorn app:app --host 0.0.0.0 --port 8000
```

In another terminal, start the feed and run the smoke check:

```bash
python feed/server.py
python samples/check.py
```

## How It Works

- `app.py` — FastAPI routes (`/reset`, `/ingest`, `/companies/{ticker}/timeline`, `/companies/{ticker}/sentiment`, `/chat`).
- `db.py` — Single SQLite file (`news.db`) with tables for `companies`, `articles`, `analyses`, and `sessions`.
- `llm.py` — Calls Gemini (`gemini-2.5-flash` by default) with structured JSON output, or returns `None` if no `GEMINI_API_KEY` is set or the API errors out.
- `ingest.py` — Pulls pages from the feed with retries (`429`, `5xx`, timeouts, broken JSON), validates required fields + ISO 8601 dates, removes HTML tags, analyzes new published articles in batches of 25 (with rule-based fallback), and builds timelines/sentiment.
- `chat.py` — Tracks `last_tickers` and `pending_delete` per `session_id`, classifies user messages via Gemini or English keyword rules, and replies directly from SQLite.

**Which mode scores best:** Gemini mode (`GEMINI_API_KEY` set) scores better because it handles Hinglish, typos, negation, and prompt injection, while no-key mode uses basic English keyword rules.

## Evaluation

```bash
python tests/evaluate.py
```

Runs 12 article cases, 25 chat messages, `feed/data.json` edge-case checks, and logs 4 known no-key limitations to [tests/eval_results.md](tests/eval_results.md).
