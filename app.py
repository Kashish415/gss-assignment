from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from chat import chat
from db import init_db, reset_db
from ingest import FeedError, get_sentiment, get_timeline, ingest_feed

app = FastAPI(title="Market News Assistant")
init_db()

class IngestRequest(BaseModel):
    feed_url: str = "http://localhost:9000"

class ChatRequest(BaseModel):
    session_id: str = Field(min_length=1)
    message: str = Field(min_length=1)

@app.post("/reset")
def reset():
    reset_db()
    return {"status": "ok"}

@app.post("/ingest")
def ingest(request: IngestRequest):
    try:
        return ingest_feed(request.feed_url)
    except FeedError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

@app.get("/companies/{ticker}/timeline")
def timeline(ticker: str):
    return get_timeline(ticker.upper())

@app.get("/companies/{ticker}/sentiment")
def sentiment(ticker: str):
    return get_sentiment(ticker.upper())

@app.post("/chat")
def handle_chat(request: ChatRequest):
    return chat(request.session_id, request.message)
