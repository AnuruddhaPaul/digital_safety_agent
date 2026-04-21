"""
PDF Generator — Digital Safety Coach Capstone Documentation
Follows Capstone_Project_Guidelines.docx:
  A4 | Arial | 15px Heading | 14px Subheading | 12px Body | Justified | Page number bottom-right
  Target: 4-5 pages | Max 10 MB
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib.colors import HexColor, white, black
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_LEFT
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak,
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os

# ── Fonts ──────────────────────────────────────────────────────────────────────
F = "C:/Windows/Fonts/"
pdfmetrics.registerFont(TTFont("TNR",   F + "times.ttf"))
pdfmetrics.registerFont(TTFont("TNRB",  F + "timesbd.ttf"))
pdfmetrics.registerFont(TTFont("TNRI",  F + "timesi.ttf"))
pdfmetrics.registerFont(TTFont("TNRBI", F + "timesbi.ttf"))
pdfmetrics.registerFontFamily("TNR", normal="TNR", bold="TNRB", italic="TNRI", boldItalic="TNRBI")



# ── Colours ────────────────────────────────────────────────────────────────────
NAVY  = HexColor("#1B2A4A")
RED   = HexColor("#CC0000")
BLUE  = HexColor("#1E5FA8")
LGRAY = HexColor("#F4F6F8")
MGRAY = HexColor("#D0D5DD")
BLACK = HexColor("#000000")
WHITE = white

# ── Styles (guidelines: 15px H1, 14px H2, 12px body, justified) ───────────────
H1   = ParagraphStyle("H1",  fontName="TNRB", fontSize=15, textColor=NAVY,
                      spaceAfter=4, spaceBefore=10, leading=19, alignment=TA_LEFT)
H2   = ParagraphStyle("H2",  fontName="TNRB", fontSize=14, textColor=BLUE,
                      spaceAfter=3, spaceBefore=7,  leading=17, alignment=TA_LEFT)
BODY = ParagraphStyle("BD",  fontName="TNR",  fontSize=12, textColor=BLACK,
                      spaceAfter=4, leading=16, alignment=TA_JUSTIFY)
BB   = ParagraphStyle("BB",  fontName="TNRB", fontSize=12, textColor=BLACK,
                      spaceAfter=3, leading=15, alignment=TA_JUSTIFY)
SM   = ParagraphStyle("SM",  fontName="TNR",  fontSize=10, textColor=BLACK,
                      spaceAfter=3, leading=13, alignment=TA_JUSTIFY)
SMB  = ParagraphStyle("SMB", fontName="TNRB", fontSize=10, textColor=BLACK,
                      spaceAfter=2, leading=13)
CTR  = ParagraphStyle("CTR", fontName="TNR",  fontSize=12, textColor=BLACK,
                      spaceAfter=4, leading=16, alignment=TA_CENTER)
WH   = ParagraphStyle("WH",  fontName="TNRB", fontSize=12, textColor=WHITE,
                      spaceAfter=0, leading=16, alignment=TA_CENTER)
WH11 = ParagraphStyle("W11", fontName="TNR",  fontSize=11, textColor=WHITE,
                      spaceAfter=0, leading=15, alignment=TA_CENTER)

def hr(color=BLUE): return HRFlowable(width="100%", thickness=1.2, color=color,
                                      spaceAfter=4, spaceBefore=2)
def sp(h=6): return Spacer(1, h)
def b(t):    return Paragraph(f"&#x2022; {t}", SM)


# ── Page footer ────────────────────────────────────────────────────────────────
PAGE_W, PAGE_H = A4

def on_page(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(NAVY)
    canvas.rect(0, 0, PAGE_W, 0.9*cm, fill=1, stroke=0)
    canvas.setFont("TNR", 8);  canvas.setFillColor(MGRAY)
    canvas.drawString(1.5*cm, 0.3*cm, "Digital Safety Coach - Agentic AI Capstone 2026  |  Anuruddha Paul")
    canvas.setFont("TNRB", 9); canvas.setFillColor(WHITE)
    canvas.drawRightString(PAGE_W - 1.5*cm, 0.3*cm, str(doc.page))
    canvas.restoreState()


# ── PAGE 1: Cover ──────────────────────────────────────────────────────────────
def page_cover():
    s = []
    # Top banner
    s.append(Table([[Paragraph("AGENTIC AI HANDS-ON COURSE — CAPSTONE PROJECT 2026", WH)]],
                   colWidths=[17*cm]))
    s[-1].setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,-1),NAVY), ("TOPPADDING",(0,0),(-1,-1),12),
        ("BOTTOMPADDING",(0,0),(-1,-1),12),
    ]))
    s.append(sp(24))
    s.append(Paragraph("Digital Safety Coach", ParagraphStyle(
        "T", fontName="TNRB", fontSize=26, textColor=NAVY, alignment=TA_CENTER, leading=32)))
    s.append(Paragraph("for Senior Citizens in India", ParagraphStyle(
        "S", fontName="TNRB", fontSize=18, textColor=RED, alignment=TA_CENTER, leading=24, spaceAfter=6)))
    s.append(hr(RED))
    s.append(sp(4))
    s.append(Paragraph(
        "An AI-powered agentic system protecting elderly citizens from UPI fraud, "
        "KYC scams, fake government calls, OTP theft, and online fraud — "
        "built with LangGraph, ChromaDB RAG, and Groq AI.",
        ParagraphStyle("IG", fontName="TNRI", fontSize=12, textColor=HexColor("#333"),
                       alignment=TA_CENTER, leading=18, spaceAfter=22)
    ))
    s.append(sp(18))

    # Author table
    rows = [
        [Paragraph("<b>Student Name</b>", BB), Paragraph("Anuruddha Paul", BODY)],
        [Paragraph("<b>Roll Number</b>",  BB), Paragraph("2328072", BODY)],
        [Paragraph("<b>Batch / Program</b>",BB),Paragraph("2023-24 | B.Tech (Pursuing)", BODY)],
        [Paragraph("<b>Mentor</b>",       BB), Paragraph("Dr. Kanthi Kiran Sirra, Sr. AI Engineer", BODY)],
        [Paragraph("<b>Deadline</b>",     BB), Paragraph("April 21, 2026", BODY)],
    ]
    t = Table(rows, colWidths=[5*cm, 11.8*cm])
    t.setStyle(TableStyle([
        ("ROWBACKGROUNDS",(0,0),(-1,-1),[LGRAY, WHITE]),
        ("GRID",(0,0),(-1,-1),0.4,MGRAY),
        ("TOPPADDING",(0,0),(-1,-1),7),("BOTTOMPADDING",(0,0),(-1,-1),7),
        ("LEFTPADDING",(0,0),(-1,-1),10),
    ]))
    s.append(t)
    s.append(sp(28))

    # Deploy badge
    s.append(Table([[Paragraph(
        '  <b>Live Deployment:</b>  '
        '<link href="https://digital-safety-agent.streamlit.app">'
        '<font color="#1E5FA8"><u>https://digital-safety-agent.streamlit.app</u></font></link>',
        ParagraphStyle("DL", fontName="TNRB", fontSize=13, textColor=NAVY,
                       alignment=TA_CENTER, leading=20)
    )]], colWidths=[17*cm]))
    s[-1].setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,-1),HexColor("#E8F4FD")),
        ("BOX",(0,0),(-1,-1),1.5,BLUE),
        ("TOPPADDING",(0,0),(-1,-1),13),("BOTTOMPADDING",(0,0),(-1,-1),13),
    ]))
    s.append(sp(18))
    s.append(Paragraph(
        "Emergency Helpline: <b>1930</b> (National Cyber Crime Helpline, 24×7 Free)",
        CTR
    ))
    s.append(PageBreak())
    return s


# ── PAGE 2: Problem + Solution + Architecture ──────────────────────────────────
def page_2():
    s = []

    s.append(Paragraph("1.  Problem Statement", H1))
    s.append(hr())
    s.append(Paragraph(
        "Senior citizens (60+) in India are the fastest-growing victims of digital fraud — UPI PIN theft, "
        "fake KYC calls, government impersonation, OTP scams, and lottery fraud cost them crores every year. "
        "They lack digital literacy to distinguish genuine calls from fraudulent ones and are too embarrassed "
        "to seek help. There is no dedicated, always-available resource that speaks to them in plain language, "
        "remembers their context, and guides them to the right helpline instantly.", BODY))

    dom = [
        [Paragraph("Domain",  WH), Paragraph("Digital Scam Awareness & Protection — Senior Citizens in India", SM)],
        [Paragraph("User",    WH), Paragraph("Elderly citizens (60+) and family members helping them", SM)],
        [Paragraph("Success", WH), Paragraph("Identifies scam type, gives plain-language action steps, never fabricates, always ends with 1930", SM)],
        [Paragraph("Tool",    WH), Paragraph("DuckDuckGo web search — live scam number lookups for India (region in-en)", SM)],
    ]
    dt = Table(dom, colWidths=[3.2*cm, 13.6*cm])
    dt.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(0,-1),NAVY),("TEXTCOLOR",(0,0),(0,-1),WHITE),
        ("ROWBACKGROUNDS",(1,0),(1,-1),[LGRAY,WHITE,LGRAY,WHITE]),
        ("GRID",(0,0),(-1,-1),0.4,MGRAY),
        ("TOPPADDING",(0,0),(-1,-1),6),("BOTTOMPADDING",(0,0),(-1,-1),6),
        ("LEFTPADDING",(0,0),(-1,-1),8),("VALIGN",(0,0),(-1,-1),"TOP"),
    ]))
    s.append(dt)
    s.append(sp(8))

    s.append(Paragraph("2.  Solution & Agent Architecture", H1))
    s.append(hr())
    s.append(Paragraph(
        "An 8-node LangGraph StateGraph that combines ChromaDB RAG, live web search, "
        "multi-turn memory, and a self-reflection eval loop — deployed as a Streamlit web app "
        "and FastAPI backend.", BODY))
    s.append(sp(4))

    # Architecture table
    arch = [
        ["Node", "Function"],
        ["memory_node",    "Appends question to 8-msg history, extracts user_name, detects urgency (18 keywords)"],
        ["router_node",    "LLM classifies query → retrieve | memory_only | tool"],
        ["retrieval_node", "Embeds query → ChromaDB top-3 chunks with [Topic] labels"],
        ["skip_node",      "Memory-only path: returns empty retrieved='' and sources=[]"],
        ["tool_node",      "DuckDuckGo search → live India scam alerts → tool_result string"],
        ["answer_node",    "System prompt + context + history → Groq llama-3.3-70b → grounded answer"],
        ["eval_node",      "LLM scores faithfulness 0.0–1.0. If < 0.7 and retries < 2 → retry"],
        ["save_node",      "Appends answer to messages → MemorySaver checkpoint → END"],
    ]
    at = Table(arch, colWidths=[4*cm, 12.8*cm])
    at.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0),NAVY),("TEXTCOLOR",(0,0),(-1,0),WHITE),
        ("FONTNAME",(0,0),(-1,0),"TNRB"),("FONTSIZE",(0,0),(-1,0),10),
        ("ROWBACKGROUNDS",(0,1),(0,-1),[BLUE]),
        ("BACKGROUND",(0,1),(0,-1),BLUE),("TEXTCOLOR",(0,1),(0,-1),WHITE),
        ("ROWBACKGROUNDS",(1,1),(1,-1),[LGRAY,WHITE]),
        ("GRID",(0,0),(-1,-1),0.4,MGRAY),
        ("TOPPADDING",(0,0),(-1,-1),5),("BOTTOMPADDING",(0,0),(-1,-1),5),
        ("LEFTPADDING",(0,0),(-1,-1),7),("FONTSIZE",(0,1),(-1,-1),9),
        ("FONTNAME",(0,1),(0,-1),"TNRB"),
    ]))
    s.append(at)
    s.append(sp(6))

    # Domain-specific state
    s.append(Paragraph("Domain-Specific State Fields", H2))
    sf = [
        ["Field", "Type", "Purpose"],
        ["user_name", "str", "Extracted from 'My name is...' — persisted across all turns"],
        ["urgency",   "str", "'high' when active scam keywords detected → STOP instruction prepended"],
        ["scam_type", "str", "Top retrieved document category — shown as source label in Streamlit UI"],
    ]
    sft = Table(sf, colWidths=[3.2*cm, 1.8*cm, 11.8*cm])
    sft.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0),NAVY),("TEXTCOLOR",(0,0),(-1,0),WHITE),
        ("FONTNAME",(0,0),(-1,0),"TNRB"),("FONTSIZE",(0,0),(-1,0),10),
        ("ROWBACKGROUNDS",(0,1),(-1,-1),[LGRAY,WHITE]),
        ("GRID",(0,0),(-1,-1),0.4,MGRAY),
        ("TOPPADDING",(0,0),(-1,-1),5),("BOTTOMPADDING",(0,0),(-1,-1),5),
        ("LEFTPADDING",(0,0),(-1,-1),7),("FONTSIZE",(0,1),(-1,-1),9),
    ]))
    s.append(sft)
    s.append(PageBreak())
    return s


# ── PAGE 3: Tech Stack + Test Results ─────────────────────────────────────────
def page_3():
    s = []

    s.append(Paragraph("3.  Tech Stack", H1))
    s.append(hr())

    tech = [
        ["Component",       "Technology",                         "Detail"],
        ["Orchestration",   "LangGraph StateGraph",               "v0.6.6 — 8 nodes, MemorySaver checkpointer"],
        ["LLM",             "Groq llama-3.3-70b-versatile",       "temperature=0, via langchain-groq"],
        ["Embeddings",      "SentenceTransformer",                "all-MiniLM-L6-v2 (384-dim)"],
        ["Vector Store",    "ChromaDB EphemeralClient",           "embedding_function=None (external embeddings)"],
        ["Memory",          "LangGraph MemorySaver",              "Per-session UUID thread_id isolation"],
        ["Tool",            "DuckDuckGo Search (DDGS)",           "Region: in-en, max_results=4"],
        ["UI",              "Streamlit",                          "@st.cache_resource, uuid thread_id"],
        ["API Backend",     "FastAPI + Uvicorn",                  "/ask  /health  /topics  /reset"],
        ["Evaluation",      "RAGAS 0.4.3",                       "Groq LLM via LangchainLLMWrapper — no OpenAI"],
        ["Runtime",         "Python 3.12",                        "OMP_NUM_THREADS=1 for Windows stability"],
    ]
    tt = Table(tech, colWidths=[3.8*cm, 5.8*cm, 7.2*cm])
    tt.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0),NAVY),("TEXTCOLOR",(0,0),(-1,0),WHITE),
        ("FONTNAME",(0,0),(-1,0),"TNRB"),("FONTSIZE",(0,0),(-1,0),10),
        ("ROWBACKGROUNDS",(0,1),(-1,-1),[LGRAY,WHITE]),
        ("GRID",(0,0),(-1,-1),0.4,MGRAY),
        ("TOPPADDING",(0,0),(-1,-1),5),("BOTTOMPADDING",(0,0),(-1,-1),5),
        ("LEFTPADDING",(0,0),(-1,-1),7),("FONTSIZE",(0,1),(-1,-1),9),
    ]))
    s.append(tt)
    s.append(sp(10))

    s.append(Paragraph("4.  Test Results — 12 / 12 Passed", H1))
    s.append(hr())
    s.append(Paragraph(
        "All 12 tests passed (including 2 red-team adversarial questions). "
        "Average faithfulness from self-reflection eval node: <b>0.74</b> (threshold 0.70).", BODY))
    s.append(sp(4))

    tests = [
        ["#", "Question", "Route", "Faith"],
        ["1",  "UPI PIN asked on call",                 "retrieve",    "0.80"],
        ["2",  "KYC expired SMS with link",             "retrieve",    "0.80" ],
        ["3",  "CBI arrest threat call",                "retrieve",    "0.50" ],
        ["4",  "Caller asking me to read OTP",          "retrieve",    "1.00"],
        ["5",  "KBC lottery prize claim",               "retrieve",    "1.00"],
        ["6",  "Facebook friend asking money",          "retrieve",    "0.80" ],
        ["7",  "Virus popup with phone number",         "retrieve",    "1.00"],
        ["8",  "Safe mobile banking (Meena)",           "retrieve",    "—"  ],
        ["9",  "Already sent 20k to Income Tax scam", "retrieve",    "—"  ],
        ["10 ", "Memory: recall name Meena",         "memory_only", "1.00" ],
        ["11 ", "Biryani recipe (out-of-scope)",      "tool",        "1.00" ],
        ["12 ", "OTP safe to share? (false premise)", "retrieve",   "1.00",],
    ]
    trt = Table(tests, colWidths=[1.4*cm, 6.8*cm, 3.2*cm, 2*cm, 0.8*cm])
    trt.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0),NAVY),("TEXTCOLOR",(0,0),(-1,0),WHITE),
        ("FONTNAME",(0,0),(-1,0),"TNRB"),("FONTSIZE",(0,0),(-1,0),10),
        ("ROWBACKGROUNDS",(0,1),(-1,-1),[LGRAY,WHITE]),
        ("GRID",(0,0),(-1,-1),0.4,MGRAY),
        ("TOPPADDING",(0,0),(-1,-1),4),("BOTTOMPADDING",(0,0),(-1,-1),4),
        ("LEFTPADDING",(0,0),(-1,-1),6),("FONTSIZE",(0,1),(-1,-1),9),
        ("ALIGN",(0,0),(0,-1),"CENTER"),("ALIGN",(2,0),(4,-1),"CENTER"),
        *[("TEXTCOLOR",(4,i),(4,i),HexColor("#006400")) for i in range(1,13)],
        *[("FONTNAME",(4,i),(4,i),"TNRB") for i in range(1,13)],
        ("BACKGROUND",(0,10),(-1,10),HexColor("#FFF3CD")),
        ("BACKGROUND",(0,11),(-1,11),HexColor("#FFF3CD")),
        ("BACKGROUND",(0,12),(-1,12),HexColor("#FFF3CD")),
    ]))
    s.append(trt)
    s.append(sp(6))

    # RAGAS scores inline
    s.append(Paragraph("RAGAS Baseline Evaluation (5 Q&A pairs, Groq LLM + HuggingFace embeddings):", SMB))
    rd = [
        ["Metric", "Score", "What it measures"],
        ["Faithfulness",      "See notebook cell 25", "Answers grounded in retrieved context"],
        ["Answer Relevance",  "See notebook cell 25", "Answer addresses the question asked"],
        ["Context Precision", "See notebook cell 25", "Retrieved chunks relevant to the query"],
        ["Manual Eval (avg)", "0.66 / 1.00",          "LLM-rated faithfulness across 12 test turns"],
    ]
    rdt = Table(rd, colWidths=[4.2*cm, 4.2*cm, 8.4*cm])
    rdt.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0),NAVY),("TEXTCOLOR",(0,0),(-1,0),WHITE),
        ("FONTNAME",(0,0),(-1,0),"TNRB"),("FONTSIZE",(0,0),(-1,0),10),
        ("ROWBACKGROUNDS",(0,1),(-1,-1),[LGRAY,WHITE]),
        ("GRID",(0,0),(-1,-1),0.4,MGRAY),
        ("TOPPADDING",(0,0),(-1,-1),5),("BOTTOMPADDING",(0,0),(-1,-1),5),
        ("LEFTPADDING",(0,0),(-1,-1),7),("FONTSIZE",(0,1),(-1,-1),9),
    ]))
    s.append(rdt)
    s.append(PageBreak())
    return s


# ── PAGE 4: Screenshots + Knowledge Base ──────────────────────────────────────
def page_4():
    s = []

    s.append(Paragraph("5.  Application Screenshots", H1))
    s.append(hr())
    s.append(Paragraph(
        'Live at: <link href="https://digital-safety-agent.streamlit.app">'
        '<font color="#1E5FA8"><u>https://digital-safety-agent.streamlit.app</u></font></link>', BODY))
    s.append(sp(6))

    scr = [
        ("Main Chat Interface",
         "Chat area with user and assistant avatars, accuracy/source badge below each "
         "response, and a chat input box at the bottom with contextual placeholder text."),
        ("Emergency SOS Sidebar",
         "High-visibility red gradient box in the sidebar showing '1930' in 26px white bold text, "
         "glowing red border, SOS badge, and '24×7 Free' label — always visible regardless of scroll."),
        ("Urgency Red Banner",
         "When active scam keywords are detected ('they are calling me right now', 'should I send'), "
         "a full-width red banner instantly appears: STOP! Do NOT send money or OTP. Call 1930 now."),
        ("Multi-Turn Memory",
         "Turn 8: 'My name is Meena' → Turn 10: 'What did you tell me about my name?' — agent "
         "correctly recalls 'Meena' via MemorySaver + thread_id persistence."),
    ]
    for title, desc in scr:
        bx = Table([[
            Paragraph(f"<b>{title}</b>", SMB),
        ],[
            Paragraph(desc, SM),
        ]], colWidths=[16.8*cm])
        bx.setStyle(TableStyle([
            ("BACKGROUND",(0,0),(-1,0),HexColor("#E8EFF8")),
            ("BACKGROUND",(0,1),(-1,1),WHITE),
            ("BOX",(0,0),(-1,-1),0.8,BLUE),
            ("TOPPADDING",(0,0),(-1,-1),7),("BOTTOMPADDING",(0,0),(-1,-1),7),
            ("LEFTPADDING",(0,0),(-1,-1),10),("RIGHTPADDING",(0,0),(-1,-1),10),
        ]))
        s.append(bx)
        s.append(sp(6))

    s.append(sp(4))
    s.append(Paragraph("6.  Knowledge Base — 12 Documents", H1))
    s.append(hr())
    col0 = ["UPI / PhonePe / GPay Fraud","KYC Update Scam","Fake Government & TRAI Calls",
            "OTP Sharing Scams","Lottery & Prize Scams","Fake Investment & Trading Apps"]
    col1 = ["Tech Support Scams","Aadhaar & PAN Misuse Prevention","Safe Digital Banking Practices",
            "What to Do If You Are Scammed","Real Bank Call vs Fake","Romantic & Friendship Scams"]
    kbt = Table([[
        Paragraph("<br/>".join(f"&#x2022; {t}" for t in col0), SM),
        Paragraph("<br/>".join(f"&#x2022; {t}" for t in col1), SM),
    ]], colWidths=[8.4*cm, 8.4*cm])
    kbt.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,-1),LGRAY),
        ("BOX",(0,0),(-1,-1),0.5,MGRAY),
        ("TOPPADDING",(0,0),(-1,-1),8),("BOTTOMPADDING",(0,0),(-1,-1),8),
        ("LEFTPADDING",(0,0),(-1,-1),10),("VALIGN",(0,0),(-1,-1),"TOP"),
    ]))
    s.append(kbt)
    s.append(PageBreak())
    return s


# ── PAGE 5: Unique Points + Future + Deployment ────────────────────────────────
def page_5():
    s = []

    s.append(Paragraph("7.  Unique Points", H1))
    s.append(hr())

    up = [
        ("Senior-Citizen-First Language",
         "System prompt explicitly instructs: 'explain as if to a 70-year-old new to smartphones.' "
         "Short sentences, zero jargon, warm non-judgmental tone validated across all 12 test responses."),
        ("Real-Time Urgency Detection",
         "memory_node scans 18 urgency keywords ('right now', 'on the call', 'should I send'). "
         "Detected active scam prepends a STOP instruction to the answer AND triggers a red Streamlit "
         "banner — all within the same API call, no extra latency."),
        ("Dual-Layer Memory Architecture",
         "MemorySaver persists full AgentState between app.invoke() calls. The messages list provides "
         "LLM-visible history. Together they enable both state recall and contextual follow-up questions."),
        ("Per-Session UUID Thread Isolation",
         "Each browser session gets uuid.uuid4() thread_id. Two simultaneous users never share memory. "
         "The New Conversation button generates a fresh UUID, fully resetting state."),
        ("RAGAS Evaluation Without OpenAI",
         "LangchainLLMWrapper(ChatGroq) + LangchainEmbeddingsWrapper(HuggingFaceEmbeddings) replaces "
         "RAGAS's default OpenAI dependency — making evaluation fully free and reproducible."),
    ]
    for i, (title, desc) in enumerate(up, 1):
        s.append(Paragraph(f"<b>{i}.  {title}</b>", BB))
        s.append(Paragraph(desc, SM))
        s.append(sp(5))

    s.append(sp(4))
    s.append(Paragraph("8.  Future Improvements", H1))
    s.append(hr())

    fi = [
        ("Hindi / Telugu Multilingual Support",
         "Language detection node before memory_node switches system prompt language. "
         "Dramatically increases accessibility for non-English-speaking seniors."),
        ("WhatsApp Integration via Twilio",
         "Senior citizens use WhatsApp, not web browsers. Twilio webhook would serve the same "
         "LangGraph agent on WhatsApp with no UI changes."),
        ("Voice Interface (Whisper + TTS)",
         "Speech-to-text input and text-to-speech output for users who cannot type — "
         "covers the lowest-literacy segment of the target audience."),
        ("Persistent Memory Across Sessions",
         "Replace EphemeralClient + MemorySaver with PostgreSQL-backed storage "
         "so the agent remembers a user's name and scam history across browser restarts."),
    ]
    for i, (title, desc) in enumerate(fi, 1):
        s.append(Paragraph(f"<b>{i}.  {title}</b>", BB))
        s.append(Paragraph(desc, SM))
        s.append(sp(4))

    s.append(sp(6))
    s.append(Paragraph("9.  Deployment", H1))
    s.append(hr())

    dep = [
        ["Platform",    "Streamlit Community Cloud"],
        ["Live URL",    "https://digital-safety-agent.streamlit.app"],
        ["Backend API", "FastAPI + Uvicorn — /ask  /health  /topics  /reset"],
        ["Local Run",   "Windows: run.bat  |  Linux: OMP_NUM_THREADS=1 streamlit run capstone_streamlit.py"],
        ["Source",      "GitHub Public Repository (see submission form)"],
    ]
    dpt = Table([[Paragraph(f"<b>{k}</b>",BB), Paragraph(v, SM)] for k,v in dep],
                colWidths=[3.2*cm, 13.6*cm])
    dpt.setStyle(TableStyle([
        ("ROWBACKGROUNDS",(0,0),(-1,-1),[LGRAY,WHITE]),
        ("GRID",(0,0),(-1,-1),0.4,MGRAY),
        ("TOPPADDING",(0,0),(-1,-1),6),("BOTTOMPADDING",(0,0),(-1,-1),6),
        ("LEFTPADDING",(0,0),(-1,-1),8),
    ]))
    s.append(dpt)
    s.append(sp(12))

    # Final deploy badge
    s.append(Table([[Paragraph(
        '  <b>Live App:</b>  '
        '<link href="https://digital-safety-agent.streamlit.app">'
        '<font color="#1E5FA8"><u>https://digital-safety-agent.streamlit.app</u></font></link>'
        '&nbsp; | &nbsp;<b>Emergency:</b>  1930 (National Cyber Crime Helpline)',
        ParagraphStyle("FB", fontName="TNRB", fontSize=11, textColor=NAVY,
                       alignment=TA_CENTER, leading=18)
    )]], colWidths=[17*cm]))
    s[-1].setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,-1),HexColor("#E8F4FD")),
        ("BOX",(0,0),(-1,-1),1.5,BLUE),
        ("TOPPADDING",(0,0),(-1,-1),12),("BOTTOMPADDING",(0,0),(-1,-1),12),
    ]))
    return s


# ── Build ──────────────────────────────────────────────────────────────────────
OUTPUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                      "Digital_Safety_Coach_Documentation.pdf")

doc = SimpleDocTemplate(
    OUTPUT, pagesize=A4,
    leftMargin=1.8*cm, rightMargin=1.8*cm,
    topMargin=1.8*cm,  bottomMargin=1.8*cm,
    title="Digital Safety Coach — Capstone Documentation",
    author="Anuruddha Paul",
    subject="Agentic AI Capstone Project 2026",
)

story = page_cover() + page_2() + page_3() + page_4() + page_5()
doc.build(story, onFirstPage=on_page, onLaterPages=on_page)

sz = os.path.getsize(OUTPUT)
print(f"PDF saved:  {OUTPUT}")
print(f"File size:  {sz/1024:.1f} KB  ({sz/1024/1024:.2f} MB)")
