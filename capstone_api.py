"""
Digital Safety Coach for Senior Citizens
FastAPI Backend — Run: uvicorn capstone_api:app --reload --port 8000

Endpoints:
  POST /ask           — ask the agent a question
  GET  /health        — health check
  GET  /topics        — list KB topics
  POST /reset/{tid}   — reset a conversation thread
"""

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

import uuid
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from agent import ask, collection, DOCUMENTS

# ── App ────────────────────────────────────────────────────────────────────────
app = FastAPI(
    title="Digital Safety Coach API",
    description=(
        "AI-powered scam detection and safety guidance for senior citizens in India. "
        "Backed by LangGraph + ChromaDB + Groq LLM."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Schemas ────────────────────────────────────────────────────────────────────
class AskRequest(BaseModel):
    question:   str
    thread_id:  Optional[str] = None

class AskResponse(BaseModel):
    answer:       str
    thread_id:    str
    route:        str
    sources:      list[str]
    faithfulness: float
    urgency:      str
    scam_type:    str
    helpline:     str = "1930 (National Cyber Crime Helpline — 24×7)"


# ── Routes ─────────────────────────────────────────────────────────────────────
@app.get("/health")
def health():
    return {
        "status":   "ok",
        "kb_docs":  collection.count(),
        "model":    "llama-3.3-70b-versatile",
    }


@app.get("/topics")
def list_topics():
    return {
        "count":  len(DOCUMENTS),
        "topics": [d["topic"] for d in DOCUMENTS],
    }


@app.post("/ask", response_model=AskResponse)
def ask_agent(req: AskRequest):
    if not req.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    thread_id = req.thread_id or str(uuid.uuid4())[:8]

    try:
        result = ask(req.question, thread_id=thread_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Agent error: {e}")

    return AskResponse(
        answer       = result.get("answer", ""),
        thread_id    = thread_id,
        route        = result.get("route", "retrieve"),
        sources      = result.get("sources", []),
        faithfulness = result.get("faithfulness", 0.0),
        urgency      = result.get("urgency", "normal"),
        scam_type    = result.get("scam_type", ""),
    )


@app.post("/reset/{thread_id}")
def reset_thread(thread_id: str):
    # MemorySaver threads are scoped to the checkpointer instance;
    # the simplest reset is to return a new thread_id to the client.
    new_tid = str(uuid.uuid4())[:8]
    return {"message": "Conversation reset.", "new_thread_id": new_tid}


# ── Run directly ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("capstone_api:app", host="0.0.0.0", port=8000, reload=True)
