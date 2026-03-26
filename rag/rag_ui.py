# rag/rag_ui.py
# ─────────────────────────────────────────────
# WEEK 2 — RAG UI Component
# Paste this into app.py sidebar when ready
# Test: streamlit run app.py → toggle RAG → upload PDF
# ─────────────────────────────────────────────

import streamlit as st
import tempfile
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from rag.engine import ingest_pdf, ingest_text, query_rag, build_rag_message, list_indexed_docs, clear_db
from core.llm import call_ollama, build_messages


def render_rag_sidebar():
    """Call this inside your sidebar block in app.py"""
    st.markdown("### 📄 RAG Documents")

    # Upload PDF
    uploaded = st.file_uploader(
        "Upload PDF / Text file",
        type=["pdf", "txt"],
        help="Indexes your docs for search"
    )

    if uploaded:
        with tempfile.NamedTemporaryFile(delete=False, suffix=f".{uploaded.name.split('.')[-1]}") as tmp:
            tmp.write(uploaded.read())
            tmp_path = tmp.name

        with st.spinner(f"Indexing {uploaded.name}..."):
            if uploaded.name.endswith(".pdf"):
                n = ingest_pdf(tmp_path)
            else:
                text = open(tmp_path).read()
                n = ingest_text(text, uploaded.name)
        os.unlink(tmp_path)
        st.success(f"✅ Indexed {n} chunks from {uploaded.name}")

    # Paste text
    with st.expander("📝 Paste code/text to index"):
        paste_text = st.text_area("Paste content here", height=150)
        paste_name = st.text_input("Source name", value="pasted_snippet")
        if st.button("Index Text"):
            if paste_text.strip():
                n = ingest_text(paste_text, paste_name)
                st.success(f"✅ Indexed {n} chunks")

    # Show indexed docs
    docs = list_indexed_docs()
    if docs:
        st.markdown(f"**Indexed ({len(docs)}):**")
        for d in docs:
            st.caption(f"📎 {d}")
        if st.button("🗑️ Clear All Docs"):
            clear_db()
            st.rerun()


def rag_chat(user_input: str, history: list) -> dict:
    """RAG-augmented chat call — use in app.py instead of normal call_ollama"""
    augmented_msg, sources = build_rag_message(user_input)
    full_msgs = build_messages(history, augmented_msg)
    result = call_ollama(full_msgs)
    result["sources"] = sources
    return result


# ── STANDALONE TEST ───────────────────────────
if __name__ == "__main__":
    st.set_page_config(page_title="RAG Test", page_icon="📄")
    st.title("📄 RAG Engine Test")

    render_rag_sidebar()

    st.markdown("### Ask about your indexed docs")
    q = st.text_input("Question")
    if q:
        result = rag_chat(q, [])
        st.markdown(result["content"])
        if result.get("sources"):
            st.caption(f"📎 Sources: {', '.join(result['sources'])}")
