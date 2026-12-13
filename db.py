import json
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).with_name("news.db")

def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db() -> None:
    conn = connect()
    with conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS companies (ticker TEXT PRIMARY KEY, name TEXT NOT NULL, aliases TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS articles (id TEXT PRIMARY KEY, version INTEGER NOT NULL, status TEXT NOT NULL, published_at TEXT NOT NULL, headline TEXT NOT NULL, body TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS analyses (
                article_id TEXT NOT NULL, ticker TEXT NOT NULL, sentiment TEXT NOT NULL, quote TEXT NOT NULL, events_json TEXT NOT NULL,
                PRIMARY KEY (article_id, ticker),
                FOREIGN KEY (article_id) REFERENCES articles(id) ON DELETE CASCADE,
                FOREIGN KEY (ticker) REFERENCES companies(ticker) ON DELETE CASCADE
            );
            CREATE TABLE IF NOT EXISTS sessions (session_id TEXT PRIMARY KEY, data TEXT NOT NULL);
        """)
    conn.close()

def reset_db() -> None:
    conn = connect()
    with conn:
        conn.executescript("DELETE FROM analyses; DELETE FROM articles; DELETE FROM companies; DELETE FROM sessions;")
    conn.close()

def save_company(c: dict) -> None:
    conn = connect()
    with conn:
        conn.execute(
            "INSERT INTO companies VALUES (?, ?, ?) ON CONFLICT(ticker) DO UPDATE SET name=excluded.name, aliases=excluded.aliases",
            (c["ticker"].upper(), c["name"], json.dumps(c.get("aliases", []))),
        )
    conn.close()

def get_companies() -> list[dict]:
    conn = connect()
    rows = conn.execute("SELECT ticker, name, aliases FROM companies ORDER BY ticker").fetchall()
    conn.close()
    return [{"ticker": r["ticker"], "name": r["name"], "aliases": json.loads(r["aliases"])} for r in rows]

def save_article(art: dict) -> bool:
    version = int(art.get("version", 1))
    status = art.get("status", "published")
    conn = connect()
    saved = False
    with conn:
        old = conn.execute("SELECT version FROM articles WHERE id = ?", (art["id"],)).fetchone()
        if not old or old["version"] < version:
            if old:
                conn.execute("DELETE FROM analyses WHERE article_id = ?", (art["id"],))
            conn.execute(
                "INSERT INTO articles VALUES (?, ?, ?, ?, ?, ?) ON CONFLICT(id) DO UPDATE SET version=excluded.version, status=excluded.status, published_at=excluded.published_at, headline=excluded.headline, body=excluded.body",
                (art["id"], version, status, art["published_at"], art["headline"], art["body"]),
            )
            saved = True
    conn.close()
    return saved

def save_analysis(article_id: str, ticker: str, sentiment: str, quote: str, events: list[dict]) -> None:
    conn = connect()
    with conn:
        conn.execute(
            "INSERT OR REPLACE INTO analyses VALUES (?, ?, ?, ?, ?)",
            (article_id, ticker, sentiment, quote, json.dumps(events)),
        )
    conn.close()

def get_analyses(ticker: str) -> list[dict]:
    conn = connect()
    rows = conn.execute(
        "SELECT a.article_id, a.sentiment, a.quote, a.events_json, ar.published_at FROM analyses a JOIN articles ar ON a.article_id = ar.id WHERE a.ticker = ? AND ar.status = 'published' ORDER BY ar.published_at, ar.version, a.article_id",
        (ticker,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def delete_company_data(ticker: str) -> None:
    conn = connect()
    with conn:
        conn.execute("DELETE FROM analyses WHERE ticker = ?", (ticker,))
    conn.close()

def get_session(session_id: str) -> dict:
    conn = connect()
    row = conn.execute("SELECT data FROM sessions WHERE session_id = ?", (session_id,)).fetchone()
    conn.close()
    return json.loads(row["data"]) if row else {}

def save_session(session_id: str, data: dict) -> None:
    conn = connect()
    with conn:
        conn.execute("INSERT OR REPLACE INTO sessions VALUES (?, ?)", (session_id, json.dumps(data)))
    conn.close()