# app.py  ← REPLACES your old app.py
# ─────────────────────────────────────────────
# WEEK 1 — JambuGPT Streamlit App
# Run: streamlit run app.py
# Test: chat works with coding questions
# ─────────────────────────────────────────────

import streamlit as st
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from core.llm import call_ollama, build_messages

# ── PAGE CONFIG ───────────────────────────────
st.set_page_config(
    page_title="JambuGPT — Dev Assistant",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── CUSTOM CSS ────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=Syne:wght@700;800&display=swap');

/* Dark background */
.stApp { background: #0a0a0f; color: #e8e8f0; }

/* Sidebar */
section[data-testid="stSidebar"] {
    background: #111118 !important;
    border-right: 1px solid rgba(255,255,255,0.07);
}

/* Chat messages */
.stChatMessage { background: transparent !important; }
.stChatMessage[data-testid="stChatMessageContent"] { font-family: 'Space Mono', monospace; }

/* Input box */
.stChatInput textarea {
    background: #1a1a25 !important;
    color: #e8e8f0 !important;
    border: 1px solid rgba(124,111,255,0.4) !important;
    font-family: 'Space Mono', monospace !important;
}

/* Buttons */
.stButton button {
    background: linear-gradient(135deg, #7c6fff, #ff6fbb) !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    font-family: 'Space Mono', monospace !important;
}

/* Code blocks */
code { background: #070710 !important; color: #7fd8ff !important; }
pre  { background: #070710 !important; border: 1px solid rgba(255,255,255,0.07) !important; }

/* Headers */
h1,h2,h3 { font-family: 'Syne', sans-serif !important; }

/* Hide Streamlit branding */
#MainMenu, footer, header { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# ── SESSION STATE ─────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []
if "rag_enabled" not in st.session_state:
    st.session_state.rag_enabled = False
if "tools_enabled" not in st.session_state:
    st.session_state.tools_enabled = False

# ── SIDEBAR ───────────────────────────────────
with st.sidebar:
    st.markdown("# ⚡ JambuGPT")
    st.markdown("*Elite Coding Assistant*")
    st.divider()

    st.markdown("### 🔧 Features")
    rag_on   = st.toggle("📄 RAG (Doc Search)", value=False, help="Upload docs and search them — Week 2")
    tools_on = st.toggle("🛠️ Tools (Run Code)", value=False, help="Execute code safely — Week 3")

    st.divider()
    st.markdown("### 📊 Session Stats")
    st.metric("Messages", len(st.session_state.messages))

    st.divider()
    st.markdown("### 🚀 Quick Prompts")
    prompts = [
        "Debug this Python error: ...",
        "Review my code for issues",
        "Explain async/await simply",
        "Best way to structure a FastAPI project",
        "Write unit tests for this function",
        "What's the difference between REST and GraphQL?",
    ]
    for p in prompts:
        if st.button(p, use_container_width=True):
            st.session_state.pending_prompt = p

    st.divider()
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.divider()
    st.markdown("### ⚙️ Status")
    st.success("🟢 Ollama: Running")
    st.info("🧠 Model: llama3")
    st.caption("Week 1 of 4 — Base Chat")

# ── MAIN CHAT ─────────────────────────────────
st.markdown("## ⚡ JambuGPT — Coding Assistant")
st.caption("Ask me anything about code, debugging, architecture, or developer tools.")

# Welcome message
if not st.session_state.messages:
    st.markdown("""
    <div style="
        background: #111118;
        border: 1px solid rgba(124,111,255,0.3);
        border-radius: 16px;
        padding: 2rem;
        margin: 1rem 0;
        text-align: center;
    ">
        <h2 style="font-family: Syne; background: linear-gradient(90deg,#7c6fff,#ff6fbb);
            -webkit-background-clip:text; -webkit-text-fill-color:transparent;">
            Hey, I'm JambuGPT ⚡
        </h2>
        <p style="color:#6e6e8a; font-family: Space Mono; font-size:0.85rem;">
            Your elite coding assistant. Ask me to debug, explain, review, or build anything.
        </p>
    </div>
    """, unsafe_allow_html=True)

    cols = st.columns(3)
    chips = [
        ("🐛", "Debug", "I'm getting this Python error: AttributeError: 'NoneType' object has no attribute 'split'. How do I fix it?"),
        ("📐", "Architecture", "Design a scalable REST API architecture for a SaaS product with 10k users"),
        ("⚡", "Optimize", "How do I make my Python code run 10x faster? Give me practical tips"),
    ]
    for col, (icon, label, prompt) in zip(cols, chips):
        with col:
            if st.button(f"{icon} {label}", use_container_width=True):
                st.session_state.pending_prompt = prompt

# Display chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"], avatar="👤" if msg["role"] == "user" else "⚡"):
        st.markdown(msg["content"])
        if msg.get("elapsed"):
            st.caption(f"⏱️ {msg['elapsed']}s")

# Handle quick prompt buttons
if "pending_prompt" in st.session_state:
    prompt = st.session_state.pop("pending_prompt")
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar="👤"):
        st.markdown(prompt)

    with st.chat_message("assistant", avatar="⚡"):
        with st.spinner("JambuGPT is thinking..."):
            history = [{"role": m["role"], "content": m["content"]} for m in st.session_state.messages[:-1]]
            full_msgs = build_messages(history, prompt)
            result = call_ollama(full_msgs)
        st.markdown(result["content"])
        st.caption(f"⏱️ {result['elapsed']}s · 🧠 {result['model']}")

    st.session_state.messages.append({
        "role": "assistant",
        "content": result["content"],
        "elapsed": result["elapsed"]
    })
    st.rerun()

# Main chat input
if user_input := st.chat_input("Ask JambuGPT anything about code..."):
    st.session_state.messages.append({"role": "user", "content": user_input})

    with st.chat_message("user", avatar="👤"):
        st.markdown(user_input)

    with st.chat_message("assistant", avatar="⚡"):
        with st.spinner("Thinking..."):
            history = [{"role": m["role"], "content": m["content"]} for m in st.session_state.messages[:-1]]
            full_msgs = build_messages(history, user_input)

            # Week 2: RAG injection (placeholder)
            if rag_on:
                st.info("📄 RAG active — add docs in Week 2 setup")

            # Week 3: Tools (placeholder)
            if tools_on:
                st.info("🛠️ Tools active — code execution in Week 3 setup")

            result = call_ollama(full_msgs)

        st.markdown(result["content"])
        st.caption(f"⏱️ {result['elapsed']}s · 🧠 {result['model']}")

    st.session_state.messages.append({
        "role": "assistant",
        "content": result["content"],
        "elapsed": result["elapsed"]
    })
