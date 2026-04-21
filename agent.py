"""
Digital Safety Coach for Senior Citizens
Agent module — State, nodes, graph assembly

Domain  : Digital scam awareness and protection for senior citizens in India
User    : Elderly citizens + family members helping them
Tool    : DuckDuckGo web search (live scam number lookup)
Memory  : MemorySaver + thread_id (remembers user name and prior warnings)
"""

import os
import re
from typing import TypedDict, List

# ── Threading fixes (must be set before torch/sentence-transformers load) ──────
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
import chromadb
from sentence_transformers import SentenceTransformer

from knowledge_base.documents import DOCUMENTS

load_dotenv()

# ── Models ─────────────────────────────────────────────────────────────────────
llm      = ChatGroq(model="llama-3.3-70b-versatile", temperature=0)
embedder = SentenceTransformer("all-MiniLM-L6-v2")

# ── ChromaDB vector knowledge base ─────────────────────────────────────────────
_client = chromadb.EphemeralClient()
try:
    _client.delete_collection("digital_safety_kb")
except Exception:
    pass

# embedding_function=None — embeddings computed externally by SentenceTransformer
collection = _client.create_collection("digital_safety_kb", embedding_function=None)
_texts      = [d["text"]  for d in DOCUMENTS]
_ids        = [d["id"]    for d in DOCUMENTS]
_embeddings = embedder.encode(_texts).tolist()

collection.add(
    documents=_texts,
    embeddings=_embeddings,
    ids=_ids,
    metadatas=[{"topic": d["topic"]} for d in DOCUMENTS],
)

# ── Constants ──────────────────────────────────────────────────────────────────
FAITHFULNESS_THRESHOLD = 0.7
MAX_EVAL_RETRIES       = 2
EMERGENCY_HELPLINE     = "1930 (National Cyber Crime Helpline)"

# ── State ──────────────────────────────────────────────────────────────────────
class AgentState(TypedDict):
    # Input
    question:       str
    # Memory
    messages:       List[dict]
    user_name:      str          # extracted and remembered across turns
    # Routing
    route:          str          # retrieve | memory_only | tool
    # RAG
    retrieved:      str
    sources:        List[str]
    # Tool
    tool_result:    str
    # Answer
    answer:         str
    # Quality control
    faithfulness:   float
    eval_retries:   int
    # Domain-specific
    urgency:        str          # high | normal  (active scam in progress?)
    scam_type:      str          # detected scam category


# ── Node 1: Memory ─────────────────────────────────────────────────────────────
def memory_node(state: AgentState) -> dict:
    msgs = state.get("messages", [])
    msgs = msgs + [{"role": "user", "content": state["question"]}]
    if len(msgs) > 8:
        msgs = msgs[-8:]

    # Extract user name if introduced
    name = state.get("user_name", "")
    match = re.search(r"my name is ([A-Za-z]+)", state["question"], re.IGNORECASE)
    if match:
        name = match.group(1).strip().title()

    # Detect urgency — someone being actively scammed right now
    urgency_keywords = [
        "right now", "currently", "on the call", "they are calling",
        "he is asking", "she is asking", "they want me to", "should i send",
        "should i share", "should i install", "i already shared", "i already sent",
        "just transferred", "just paid",
    ]
    urgency = "high" if any(k in state["question"].lower() for k in urgency_keywords) else "normal"

    return {"messages": msgs, "user_name": name, "urgency": urgency}


# ── Node 2: Router ─────────────────────────────────────────────────────────────
def router_node(state: AgentState) -> dict:
    question = state["question"]
    msgs     = state.get("messages", [])
    recent   = "; ".join(
        f"{m['role']}: {m['content'][:60]}" for m in msgs[-3:-1]
    ) or "none"

    prompt = f"""You are a router for a Digital Safety Coach that protects senior citizens from online scams.

Routes available:
- retrieve: user is asking about a scam type, how to stay safe, or what to do — search the knowledge base
- memory_only: user is asking about something already discussed (e.g. 'what did you just say?', 'can you repeat that?')
- tool: user wants to look up a specific phone number, website, or real-time scam alert — search the web

Recent conversation: {recent}
Current question: {question}

Reply with ONLY one word: retrieve / memory_only / tool"""

    decision = llm.invoke(prompt).content.strip().lower()
    if "memory" in decision:   decision = "memory_only"
    elif "tool" in decision:   decision = "tool"
    else:                      decision = "retrieve"

    return {"route": decision}


# ── Node 3: Retrieval ──────────────────────────────────────────────────────────
def retrieval_node(state: AgentState) -> dict:
    q_emb   = embedder.encode([state["question"]]).tolist()
    results = collection.query(query_embeddings=q_emb, n_results=3)
    chunks  = results["documents"][0]
    topics  = [m["topic"] for m in results["metadatas"][0]]
    context = "\n\n---\n\n".join(
        f"[{topics[i]}]\n{chunks[i]}" for i in range(len(chunks))
    )
    scam_type = topics[0] if topics else "General"
    return {"retrieved": context, "sources": topics, "scam_type": scam_type}


def skip_retrieval_node(state: AgentState) -> dict:
    return {"retrieved": "", "sources": [], "scam_type": ""}


# ── Node 4: Tool (DuckDuckGo web search) ──────────────────────────────────────
def tool_node(state: AgentState) -> dict:
    question = state["question"]
    try:
        from duckduckgo_search import DDGS
        with DDGS() as ddgs:
            results = list(ddgs.text(
                f"India scam fraud {question} cybercrime",
                max_results=4,
                region="in-en",
            ))
        if results:
            tool_result = "\n\n".join(
                f"Source: {r['title']}\n{r['body'][:300]}"
                for r in results
            )
        else:
            tool_result = "No live results found. Please refer to cybercrime.gov.in or call 1930."
    except Exception as e:
        tool_result = (
            f"Web search unavailable ({e}). "
            "For live scam alerts, visit cybercrime.gov.in or call 1930."
        )
    return {"tool_result": tool_result}


# ── Node 5: Answer ─────────────────────────────────────────────────────────────
def answer_node(state: AgentState) -> dict:
    question     = state["question"]
    retrieved    = state.get("retrieved", "")
    tool_result  = state.get("tool_result", "")
    messages     = state.get("messages", [])
    eval_retries = state.get("eval_retries", 0)
    user_name    = state.get("user_name", "")
    urgency      = state.get("urgency", "normal")

    context_parts = []
    if retrieved:
        context_parts.append(f"KNOWLEDGE BASE:\n{retrieved}")
    if tool_result:
        context_parts.append(f"WEB SEARCH RESULTS:\n{tool_result}")
    context = "\n\n".join(context_parts)

    name_greeting = f" {user_name}" if user_name else ""

    # High-urgency prefix — someone is being actively scammed
    urgency_instruction = ""
    if urgency == "high":
        urgency_instruction = (
            "\n\nCRITICAL — The user may be in an active scam RIGHT NOW. "
            "Start your answer with a clear, calm STOP instruction. "
            f"Tell them to hang up / stop the transaction immediately. "
            f"Tell them to call {EMERGENCY_HELPLINE} right after."
        )

    retry_instruction = ""
    if eval_retries > 0:
        retry_instruction = (
            "\n\nIMPORTANT: Your previous answer did not meet quality standards. "
            "Answer using ONLY information explicitly stated in the context. "
            "Do NOT add anything from general knowledge."
        )

    if context:
        system_content = f"""You are a caring, patient Digital Safety Coach helping senior citizens in India protect themselves from online scams.

STRICT RULE: Answer using ONLY the information provided in the context below.
If the answer is not in the context, say: "I don't have specific information about that, but please call {EMERGENCY_HELPLINE} for immediate help."
Do NOT add information from your general training knowledge.

LANGUAGE RULES:
- Use very simple, clear language — explain as if to a 70-year-old who is new to smartphones.
- Use short sentences. Avoid technical jargon.
- Be warm, reassuring, and non-judgmental — never make the user feel foolish.
- If there is an emergency, put the action steps FIRST, explanations SECOND.
- Always end your answer with the National Cyber Crime Helpline: {EMERGENCY_HELPLINE}

{context}{urgency_instruction}{retry_instruction}"""
    else:
        system_content = f"""You are a caring, patient Digital Safety Coach helping senior citizens in India.
Answer based only on the conversation history.
Use simple, warm language. Never make the user feel foolish.
Always end with: If you need urgent help, call {EMERGENCY_HELPLINE}.{urgency_instruction}"""

    lc_msgs = [SystemMessage(content=system_content)]
    for msg in messages[:-1]:
        if msg["role"] == "user":
            lc_msgs.append(HumanMessage(content=msg["content"]))
        else:
            lc_msgs.append(AIMessage(content=msg["content"]))
    lc_msgs.append(HumanMessage(content=question))

    response = llm.invoke(lc_msgs)
    return {"answer": response.content}


# ── Node 6: Eval ───────────────────────────────────────────────────────────────
def eval_node(state: AgentState) -> dict:
    answer   = state.get("answer", "")
    context  = state.get("retrieved", "")[:500]
    retries  = state.get("eval_retries", 0)

    if not context:
        return {"faithfulness": 1.0, "eval_retries": retries + 1}

    prompt = f"""Rate faithfulness: does this answer use ONLY information from the context?
Reply with ONLY a number between 0.0 and 1.0.
1.0 = fully faithful. 0.5 = some content not in context. 0.0 = mostly from outside context.

Context: {context}
Answer: {answer[:300]}"""

    result = llm.invoke(prompt).content.strip()
    try:
        score = float(result.split()[0].replace(",", "."))
        score = max(0.0, min(1.0, score))
    except Exception:
        score = 0.5

    status = "PASS" if score >= FAITHFULNESS_THRESHOLD else "WARN"
    print(f"  [eval] Faithfulness: {score:.2f} [{status}]")
    return {"faithfulness": score, "eval_retries": retries + 1}


# ── Node 7: Save ───────────────────────────────────────────────────────────────
def save_node(state: AgentState) -> dict:
    messages = state.get("messages", [])
    messages = messages + [{"role": "assistant", "content": state["answer"]}]
    return {"messages": messages}


# ── Routing functions ──────────────────────────────────────────────────────────
def route_decision(state: AgentState) -> str:
    route = state.get("route", "retrieve")
    if route == "tool":        return "tool"
    if route == "memory_only": return "skip"
    return "retrieve"


def eval_decision(state: AgentState) -> str:
    score   = state.get("faithfulness", 1.0)
    retries = state.get("eval_retries", 0)
    if score >= FAITHFULNESS_THRESHOLD or retries >= MAX_EVAL_RETRIES:
        return "save"
    return "answer"


# ── Graph assembly ─────────────────────────────────────────────────────────────
def build_graph() -> tuple:
    graph = StateGraph(AgentState)

    graph.add_node("memory",   memory_node)
    graph.add_node("router",   router_node)
    graph.add_node("retrieve", retrieval_node)
    graph.add_node("skip",     skip_retrieval_node)
    graph.add_node("tool",     tool_node)
    graph.add_node("answer",   answer_node)
    graph.add_node("eval",     eval_node)
    graph.add_node("save",     save_node)

    graph.set_entry_point("memory")
    graph.add_edge("memory",  "router")

    graph.add_conditional_edges(
        "router", route_decision,
        {"retrieve": "retrieve", "skip": "skip", "tool": "tool"},
    )

    graph.add_edge("retrieve", "answer")
    graph.add_edge("skip",     "answer")
    graph.add_edge("tool",     "answer")
    graph.add_edge("answer",   "eval")

    graph.add_conditional_edges(
        "eval", eval_decision,
        {"answer": "answer", "save": "save"},
    )
    graph.add_edge("save", END)

    checkpointer = MemorySaver()
    app = graph.compile(checkpointer=checkpointer)
    return app, checkpointer


# Build the shared app instance
app, checkpointer = build_graph()


def ask(question: str, thread_id: str = "default") -> dict:
    """Run the agent and return the full result state."""
    config = {"configurable": {"thread_id": thread_id}}
    return app.invoke({"question": question}, config=config)


if __name__ == "__main__":
    import sys
    # Ensure stdout can handle Unicode on Windows
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print(f"[OK] Digital Safety Agent ready - {collection.count()} KB documents loaded")
    result = ask("Someone called me saying my UPI will be blocked. What should I do?")
    print(f"\nAnswer:\n{result['answer']}")
