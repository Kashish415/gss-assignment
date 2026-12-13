# Notes

## 1. Three Decisions and What I Rejected

1. **Plain `sqlite3` with `(article_id, ticker)` in `analyses` instead of JSON files or Postgres/ORM**
   - I kept a single local `news.db` file using Python's built-in `sqlite3`.
   - I rejected flat JSON files (awkward to update/delete partially) and Postgres/SQLAlchemy (overkill for one backend service).
   - Storing one `analyses` row per company per article makes multi-company stories (`n015`) easy, and deleting one company removes only its rows while keeping shared articles for others.

2. **Batching articles to Gemini + simple rule fallback instead of 1-call-per-article or embeddings/RAG**
   - Sending 1 Gemini request per article (21 calls) quickly hits Free Tier rate limits (`429`, 15 RPM) and makes `/ingest` slow. Batching up to 25 articles per call drops ingestion to 1 LLM request and lets Gemini see corrections/denials together.
   - I rejected an LLM-only design because the service must also start and answer without an API key, and I avoided stuffing sample-specific Hinglish words into regex rules.

3. **Generating chat answers from SQLite instead of a second LLM call**
   - Gemini (or rule fallback) only picks the `intent` and `tickers`. The actual timeline, numbers, and quotes are formatted straight from SQLite rows.
   - This avoids hallucinated figures or broken quotes and keeps chat latency and token cost low.

## 2. When I Call the LLM vs. When I Do Not

- **Called:**
  - In `POST /ingest` for new or higher-version `published` articles (in batches of 25).
  - In `POST /chat` when classifying user messages into `{intent, tickers}` (except clear ambiguous-alias prompts and `yes`/`no` delete replies).
- **Not called:**
  - On duplicate articles, unchanged versions, or `withdrawn` articles (`n010` v2).
  - On `POST /reset`, `GET /companies/{ticker}/timeline`, or `GET /companies/{ticker}/sentiment`.
  - On `yes`/`no` replies to a pending delete confirmation.
  - Whenever `GEMINI_API_KEY` is missing or the API fails (falls back to `rule_based_analysis` and `_detect_intent`).

## 3. Where an AI Tool Was Wrong

While building and reviewing early versions, I caught several concrete bugs in AI-generated code:
1. **`published_at` validation (`n017`):** The first draft parsed `"05/11/2026"` instead of rejecting it for not being ISO 8601.
2. **Withdrawn articles (`n010` v2):** The draft missed the `status` field on articles, so withdrawn articles were still analyzed.
3. **SQLite `INSERT OR REPLACE` cascade bug:** Calling `INSERT OR REPLACE` on `companies` during a second `/ingest` silently deleted existing rows and wiped the `analyses` table via `ON DELETE CASCADE`. Switching to `ON CONFLICT DO UPDATE` fixed it.
4. **Hitting Free Tier quota & slow timeouts:** Calling `gemini-3.8-flash` per article caused `504 DEADLINE_EXCEEDED` and `429 RESOURCE_EXHAUSTED`; switching to `gemini-2.5-flash` with a 15s timeout and 25-article batching fixed it.

## 4. What Breaks at 1 Lakh (100,000) Articles

- **Synchronous `/ingest` timeout:** Processing ~17,000 feed pages and thousands of LLM batches inside one HTTP request will time out. Fix: move ingestion to a background worker queue with cursor checkpoints.
- **SQLite write locks & JSON scans:** SQLite only allows one writer at a time, and `get_timeline` parses `events_json` in Python for every row. Fix: store normalized events in an indexed SQL table (or Postgres for concurrent workers).
- **In-memory deduplication:** Holding `latest` articles in a Python dict during `/ingest` will use too much RAM; streaming page-by-page into the database avoids this.

## 5. Cost and Latency per Message

- **No-key fallback mode:** \$0.00 per message, ~5–15 ms per `/chat` request (local SQLite + keyword check).
- **Gemini (`gemini-2.5-flash`) mode:** ~350–550 input tokens + ~30–50 output tokens (`ChatIntent` JSON) per `/chat` message (under \$0.0002/message at Flash pricing) and ~400–900 ms response time depending on network RTT.
