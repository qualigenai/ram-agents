import os
import secrets
import threading

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

from agents.deep_research.graph import build_graph

app = FastAPI(title="Deep Research Agent")
busy = threading.Lock()  # one run at a time: a small server cannot do more


class Request(BaseModel):
    question: str = Field(min_length=5, max_length=500)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/research")
def research(req: Request, x_api_key: str = Header(default="")):
    key = os.getenv("API_KEY", "")
    if not key:
        raise HTTPException(503, "API_KEY is not configured")
    if not secrets.compare_digest(x_api_key.encode(), key.encode()):
        raise HTTPException(401, "Invalid API key")
    if not busy.acquire(blocking=False):
        raise HTTPException(429, "Agent is busy, retry later")
    try:
        result = build_graph().invoke({"question": req.question})
        return {"report": result["report"], "sources": result.get("sources", [])}
    finally:
        busy.release()
