import json
import logging
import os
import queue
import secrets
import threading
from pathlib import Path

from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel, Field

from agents.deep_research.graph import build_graph

app = FastAPI(title="Deep Research Agent")
busy = threading.Lock()  # one run at a time: a small server cannot do more
UI = Path(__file__).parent / "static" / "index.html"


class Request(BaseModel):
    question: str = Field(min_length=5, max_length=500)


def check_key(given: str) -> None:
    key = os.getenv("API_KEY", "")
    if not key:
        raise HTTPException(503, "API_KEY is not configured")
    if not secrets.compare_digest(given.encode(), key.encode()):
        raise HTTPException(401, "Invalid API key")


@app.get("/")
def home():
    return FileResponse(UI)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/research")
def research(req: Request, x_api_key: str = Header(default="")):
    check_key(x_api_key)
    if not busy.acquire(blocking=False):
        raise HTTPException(429, "Agent is busy, retry later")
    try:
        result = build_graph().invoke({"question": req.question})
        return {"report": result["report"], "sources": result.get("sources", [])}
    finally:
        busy.release()


def run_agent(question: str, out: queue.Queue) -> None:
    """Runs in its own thread, so the lock is freed even if the browser leaves."""
    try:
        for step in build_graph().stream({"question": question}):
            for node, data in step.items():
                data = {k: v for k, v in data.items() if k != "notes"}
                out.put({"node": node, "data": data})
    except Exception:
        logging.exception("Research run failed")
        out.put({"error": "The run failed. Check the server log."})
    finally:
        busy.release()
        out.put(None)  # end of stream


@app.post("/research/stream")
def research_stream(req: Request, x_api_key: str = Header(default="")):
    """Same run, sent as one JSON line after each agent step."""
    check_key(x_api_key)
    if not busy.acquire(blocking=False):
        raise HTTPException(429, "Agent is busy, retry later")
    out: queue.Queue = queue.Queue()
    threading.Thread(target=run_agent, args=(req.question, out), daemon=True).start()

    def events():
        while True:
            try:
                item = out.get(timeout=10)
            except queue.Empty:
                yield "\n"  # heartbeat keeps a quiet connection open
                continue
            if item is None:
                return
            yield json.dumps(item) + "\n"

    return StreamingResponse(events(), media_type="application/x-ndjson")
