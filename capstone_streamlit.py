"""
Digital Safety Coach for Senior Citizens
Streamlit UI — Run: streamlit run capstone_streamlit.py
"""

import uuid
import sys
import os

# Prevent HuggingFace tokenizer parallelism deadlock in Streamlit's threaded env
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

sys.path.insert(0, os.path.dirname(__file__))

import streamlit as st

st.set_page_config(
    page_title="Digital Safety Coach",
    page_icon="🛡️",
    layout="centered",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .main { background-color: #f8f9fa; }
    .stChatMessage { border-radius: 12px; margin-bottom: 8px; }
    .urgency-banner {
        background-color: #ff4444;
        color: white;
        padding: 12px 16px;
        border-radius: 8px;
        font-size: 18px;
        font-weight: bold;
        margin-bottom: 12px;
    }
    .helpline-box {
        background: linear-gradient(135deg, #ff1a1a 0%, #cc0000 100%);
        border: 2px solid #ff4444;
        border-radius: 10px;
        padding: 14px 16px;
        margin-top: 8px;
        box-shadow: 0 0 12px rgba(255, 0, 0, 0.45);
    }
    .sos-badge {
        display: inline-block;
        background-color: white;
        color: #cc0000;
        font-weight: 900;
        font-size: 13px;
        letter-spacing: 2px;
        padding: 2px 8px;
        border-radius: 4px;
        margin-bottom: 6px;
    }
    .helpline-title {
        color: #ffffff;
        font-size: 15px;
        font-weight: 700;
        margin: 4px 0 2px 0;
    }
    .helpline-number {
        color: #ffffff;
        font-size: 26px;
        font-weight: 900;
        letter-spacing: 2px;
        display: block;
        margin: 2px 0;
    }
    .helpline-sub {
        color: #ffcccc;
        font-size: 12px;
        margin-top: 2px;
    }
    .faith-badge {
        font-size: 12px;
        color: #888;
        margin-top: 4px;
    }
</style>
""", unsafe_allow_html=True)


# ── Load agent (cached — loads only once per session) ─────────────────────────
@st.cache_resource
def load_agent():
    from agent import app, collection
    return app, collection


try:
    agent_app, kb_collection = load_agent()
    kb_ready = True
except Exception as e:
    st.error(f"Failed to load agent: {e}")
    st.stop()


# ── Session state ──────────────────────────────────────────────────────────────
if "messages"   not in st.session_state: st.session_state.messages   = []
if "thread_id"  not in st.session_state: st.session_state.thread_id  = str(uuid.uuid4())[:8]
if "user_name"  not in st.session_state: st.session_state.user_name  = ""
if "scam_count" not in st.session_state: st.session_state.scam_count = 0


# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.image("https://img.icons8.com/color/96/shield.png", width=64)
    st.title("🛡️ Digital Safety Coach")
    st.caption("Protecting senior citizens from online fraud")

    st.markdown("""
    <div class="helpline-box">
        <span class="sos-badge">🚨 SOS</span>
        <div class="helpline-title">Emergency Helpline</div>
        <span class="helpline-number">1930</span>
        <div class="helpline-sub">National Cyber Crime &nbsp;|&nbsp; 24 × 7 Free</div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.markdown("**Topics I can help with:**")
    topics = [
        "💳 UPI / PhonePe / GPay Fraud",
        "📋 KYC Update Scams",
        "📞 Fake Government Calls",
        "🔑 OTP Sharing Scams",
        "🎰 Lottery & Prize Scams",
        "📈 Fake Investment Apps",
        "💻 Tech Support Scams",
        "🪪 Aadhaar / PAN Misuse",
        "🏦 Safe Banking Practices",
        "❤️ Friendship / Romance Scams",
        "🚨 I've Already Been Scammed",
        "☎️ Real Bank Call vs Fake",
    ]
    for t in topics:
        st.markdown(f"• {t}")

    st.divider()

    name_input = st.text_input("Your name (optional)", value=st.session_state.user_name)
    if name_input:
        st.session_state.user_name = name_input

    st.caption(f"Session ID: {st.session_state.thread_id}")

    if st.button("🗑️ Start new conversation", use_container_width=True):
        st.session_state.messages   = []
        st.session_state.thread_id  = str(uuid.uuid4())[:8]
        st.session_state.scam_count = 0
        st.rerun()


# ── Header ─────────────────────────────────────────────────────────────────────
greeting = f", {st.session_state.user_name}" if st.session_state.user_name else ""
st.title(f"🛡️ Hello{greeting}!")
st.markdown(
    "I am your **Digital Safety Coach**. I help senior citizens in India stay safe "
    "from online scams. Ask me anything — no question is too basic."
)

if kb_ready:
    st.success(f"✅ Safety knowledge base loaded — {kb_collection.count()} topics covered")

st.divider()

# ── Display chat history ───────────────────────────────────────────────────────
for msg in st.session_state.messages:
    with st.chat_message(msg["role"], avatar="👴" if msg["role"] == "user" else "🛡️"):
        st.write(msg["content"])
        if msg["role"] == "assistant" and "faith" in msg:
            st.markdown(
                f'<div class="faith-badge">Accuracy score: {msg["faith"]:.0%} | '
                f'Source: {msg.get("source", "Knowledge base")}</div>',
                unsafe_allow_html=True,
            )

# ── Chat input ─────────────────────────────────────────────────────────────────
placeholder = (
    "Describe the suspicious call or message you received..."
    if not st.session_state.messages
    else "Ask your next question..."
)

if user_input := st.chat_input(placeholder):
    # Check for urgency keywords before calling agent
    urgency_words = ["right now", "on the call", "should i send", "should i share",
                     "they are calling", "he is asking", "i already sent", "just paid"]
    is_urgent = any(w in user_input.lower() for w in urgency_words)

    if is_urgent:
        st.markdown(
            '<div class="urgency-banner">🚨 STOP! Do NOT send money or share any OTP. '
            'Hang up the call immediately. Call 1930 right now.</div>',
            unsafe_allow_html=True,
        )

    with st.chat_message("user", avatar="👴"):
        st.write(user_input)
    st.session_state.messages.append({"role": "user", "content": user_input})

    with st.chat_message("assistant", avatar="🛡️"):
        with st.spinner("Checking safety information..."):
            config = {"configurable": {"thread_id": st.session_state.thread_id}}
            # Inject user name if set in sidebar
            question = user_input
            if st.session_state.user_name and "my name is" not in user_input.lower():
                # Pass name context silently via thread
                pass

            result = agent_app.invoke({"question": question}, config=config)
            answer = result.get("answer", "I'm sorry, I could not generate a response. Please call 1930.")

        st.write(answer)

        faith   = result.get("faithfulness", 0.0)
        sources = result.get("sources", [])
        route   = result.get("route", "retrieve")
        source_label = ", ".join(sources[:2]) if sources else ("Web search" if route == "tool" else "Knowledge base")

        st.markdown(
            f'<div class="faith-badge">Accuracy score: {faith:.0%} | '
            f'Source: {source_label}</div>',
            unsafe_allow_html=True,
        )

        # Update user name from agent state
        agent_name = result.get("user_name", "")
        if agent_name:
            st.session_state.user_name = agent_name

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer,
        "faith": faith,
        "source": source_label,
    })

    st.session_state.scam_count += 1

# ── Footer ─────────────────────────────────────────────────────────────────────
st.divider()
st.markdown(
    '<div style="text-align:center; color:#888; font-size:13px;">'
    '🛡️ Digital Safety Coach — Powered by LangGraph + ChromaDB + Groq AI<br>'
    'For urgent help: <strong>1930</strong> | Report fraud: '
    '<a href="https://cybercrime.gov.in" target="_blank">cybercrime.gov.in</a>'
    '</div>',
    unsafe_allow_html=True,
)
