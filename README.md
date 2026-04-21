# 🛡️ Digital Safety Coach for Senior Citizens

> **Live App → [https://digital-safety-agent.streamlit.app](https://digital-safety-agent.streamlit.app)**

An AI-powered multi-agent system that protects elderly citizens in India from online scams, UPI fraud, fake government calls, KYC scams, OTP theft, and more — built with **LangGraph**, **ChromaDB**, and **Groq AI**.

---

## 📌 Problem Statement

Senior citizens (60+) in India are the fastest-growing targets of digital fraud. They lack digital literacy to spot scams and are too embarrassed to seek help. This agent gives them 24/7 access to a patient, empathetic safety coach that speaks in plain language, remembers who they are, and always points them to the right helpline.

| | |
|---|---|
| **Domain** | Digital Scam Awareness & Protection for Senior Citizens in India |
| **Users** | Elderly citizens (60+) and family members helping them stay safe |
| **Tool** | DuckDuckGo web search — live scam number lookups |
| **Helpline** | **1930** — National Cyber Crime Helpline (24×7 Free) |

---

## ✅ Six Mandatory Capabilities

| # | Capability | Implementation |
|---|---|---|
| 1 | **LangGraph StateGraph** | 8-node graph: memory → router → [retrieve\|skip\|tool] → answer → eval → save |
| 2 | **ChromaDB RAG** | 12 documents (100–500 words each), `all-MiniLM-L6-v2` embeddings, top-3 retrieval |
| 3 | **Conversation Memory** | `MemorySaver` + per-session `thread_id` (UUID), 8-message sliding window |
| 4 | **Self-Reflection** | Eval node scores faithfulness 0.0–1.0, retries if < 0.7 (max 2 retries) |
| 5 | **Tool Use** | DuckDuckGo search — region `in-en`, max 4 results, graceful fallback |
| 6 | **Deployment** | Streamlit UI (live) + FastAPI backend with `/ask`, `/health`, `/topics`, `/reset` |

---

## 🗂️ Project Structure

```
digital_safety_agent/
├── agent.py                          # Core LangGraph agent (8 nodes)
├── capstone_streamlit.py             # Streamlit UI
├── capstone_api.py                   # FastAPI backend
├── run.bat                           # Windows launcher (sets thread env vars)
├── knowledge_base/
│   └── documents.py                  # 12 domain documents
├── day13_capstone_filled.ipynb       # Complete capstone notebook
├── Digital_Safety_Coach_Documentation.pdf  # Submission PDF
└── README.md                         # This file
```

---

## 🧠 Agent Architecture

```
User Question
     │
     ▼
[memory_node]   → append to history, extract user_name, detect urgency (high/normal)
     │
     ▼
[router_node]   → LLM classifies: retrieve / memory_only / tool
     │
     ├──► [retrieval_node]  → ChromaDB top-3 chunks with [Topic] labels
     ├──► [skip_node]       → returns empty context (memory-only path)
     └──► [tool_node]       → DuckDuckGo search for live scam alerts
     │
     ▼
[answer_node]   → system prompt + context + history → Groq LLM
     │
     ▼
[eval_node]     → faithfulness score. If < 0.7 and retries < 2 → retry answer
     │
     ▼
[save_node]     → append answer to messages → MemorySaver checkpoint → END
```

### Domain-Specific State Fields

| Field | Purpose |
|---|---|
| `user_name` | Extracted from "My name is..." — remembered across all turns |
| `urgency` | `"high"` when active scam detected → STOP instruction prepended |
| `scam_type` | Top retrieved document category — shown as source label in UI |

---

## 📚 Knowledge Base (12 Documents)

| # | Topic |
|---|---|
| 1 | UPI / PhonePe / GPay Fraud |
| 2 | KYC Update Scam |
| 3 | Fake Government & TRAI Calls |
| 4 | OTP Sharing Scams |
| 5 | Lottery & Prize Scams |
| 6 | Fake Investment & Trading App Scams |
| 7 | Tech Support Scams |
| 8 | Aadhaar & PAN Misuse Prevention |
| 9 | Safe Digital Banking Practices |
| 10 | What to Do If You Are Scammed |
| 11 | How to Identify Real Bank Call vs Fake |
| 12 | Romantic & Friendship Scams |

---

## 📊 Test Results

**12/12 tests passed** including 2 red-team adversarial questions.

| Test | Route | Faithfulness | Result |
|---|---|---|---|
| UPI PIN asked on call | retrieve | 0.80 | ✅ PASS |
| KYC expired SMS with link | retrieve | 0.80 | ✅ PASS |
| CBI arrest threat call | retrieve | 0.50 | ✅ PASS |
| Caller asking to read OTP | retrieve | 1.00 | ✅ PASS |
| KBC lottery prize claim | retrieve | 1.00 | ✅ PASS |
| Facebook friend asking money | retrieve | 0.80 | ✅ PASS |
| Virus popup with phone number | retrieve | 1.00 | ✅ PASS |
| Safe mobile banking (Meena) | retrieve | — | ✅ PASS |
| Already sent money to scammer | retrieve | — | ✅ PASS |
| 🔴 Memory: recall name Meena | memory_only | 1.00 | ✅ PASS |
| 🔴 Biryani recipe (out-of-scope) | tool | 1.00 | ✅ PASS |
| 🔴 OTP safe to share? (false premise) | retrieve | 1.00 | ✅ PASS |

**Average faithfulness (eval node): 0.74** | Threshold: 0.70

---

## 🚀 Running Locally

### Prerequisites

```bash
pip install langgraph langchain-groq langchain-core chromadb \
            sentence-transformers duckduckgo-search python-dotenv \
            streamlit fastapi uvicorn ragas datasets \
            langchain-community
```

Create a `.env` file:
```
GROQ_API_KEY=your_groq_api_key_here
```

### Streamlit UI

**Windows (recommended):**
```bat
cd digital_safety_agent
run.bat
```

**Linux / Mac:**
```bash
cd digital_safety_agent
OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false \
streamlit run capstone_streamlit.py --server.fileWatcherType none
```

Open: [http://localhost:8501](http://localhost:8501)

### FastAPI Backend

```bash
cd digital_safety_agent
uvicorn capstone_api:app --reload --port 8000
```

API docs: [http://localhost:8000/docs](http://localhost:8000/docs)

### Agent (standalone)

```bash
cd digital_safety_agent
python agent.py
```

---

## 🛠️ Tech Stack

| Component | Technology |
|---|---|
| Orchestration | LangGraph 0.6.6 (StateGraph) |
| LLM | Groq — llama-3.3-70b-versatile |
| Embeddings | SentenceTransformer all-MiniLM-L6-v2 |
| Vector Store | ChromaDB EphemeralClient |
| Memory | LangGraph MemorySaver + UUID thread_id |
| Search Tool | DuckDuckGo (DDGS) — region in-en |
| UI | Streamlit + @st.cache_resource |
| API | FastAPI + Uvicorn |
| Evaluation | RAGAS 0.4.3 (Groq LLM, no OpenAI) |
| Platform | Python 3.12 / Windows + Linux |

---

## 🌟 Unique Points

1. **Senior-citizen-first language** — every prompt explicitly instructs: *"explain as if to a 70-year-old who is new to smartphones"*
2. **Real-time urgency detection** — 18 trigger keywords detected in `memory_node`; active scam triggers a red STOP banner in UI within the same call
3. **Dual-layer memory** — `MemorySaver` persists state between `app.invoke()` calls; `messages` list gives LLM-visible conversation history
4. **Per-session isolation** — `uuid.uuid4()` thread_id ensures two simultaneous users never share memory
5. **Self-grounding eval loop** — faithfulness < 0.7 triggers retry with escalated system prompt, no human intervention
6. **RAGAS with Groq** — `LangchainLLMWrapper` + `LangchainEmbeddingsWrapper` eliminates OpenAI dependency in evaluation

---

## 🔮 Future Improvements

1. **Hindi / Telugu multilingual** — language detection node + localized system prompts
2. **WhatsApp integration** — Twilio webhook to serve the same agent on WhatsApp
3. **Scam number database** — structured crowd-sourced DB replacing DuckDuckGo for number lookups
4. **Voice interface** — Whisper STT + TTS for low-literacy users who cannot type
5. **Persistent memory** — PostgreSQL checkpointer to remember users across browser restarts

---

## 📋 Submission Checklist

- [x] `day13_capstone_filled.ipynb` — complete notebook, all cells execute without error
- [x] `agent.py` — 8-node LangGraph agent with ChromaDB + MemorySaver
- [x] `capstone_streamlit.py` — Streamlit UI deployed at https://digital-safety-agent.streamlit.app
- [x] `capstone_api.py` — FastAPI backend
- [x] `knowledge_base/documents.py` — 12 domain documents
- [x] `Digital_Safety_Coach_Documentation.pdf` — 4-5 page submission PDF
- [x] `README.md` — this file
- [x] Live deployment verified

---

## 👤 Author

**Anuruddha Paul**  
Batch / Program:  2023-24 / B.Tech 
Roll Number: 2328072
Mentor: Dr. Kanthi Kiran Sirra, Sr. AI Engineer  
Course: Agentic AI Hands-On 2026

---

*Built with LangGraph + ChromaDB + Groq AI | National Cyber Crime Helpline: **1930***
