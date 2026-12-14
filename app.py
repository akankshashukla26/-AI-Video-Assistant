import os
import tempfile
from datetime import datetime

import streamlit as st
from dotenv import load_dotenv

from utils.audio_processor import process_input
from core.transcriber import transcribe_all
from core.sammarize import summarize, generate_title
from core.extractor import (
    extract_action_items,
    extract_key_decisions,
    extract_questions,
)
from core.rag_engine import build_rag_chain, ask_question

load_dotenv()

# --------------------------------------------------------------------------
# Page config & styling
# --------------------------------------------------------------------------
st.set_page_config(
    page_title="AI Video Assistant",
    page_icon="🎬",
    layout="wide",
)

st.markdown(
    """
    <style>
    .block-container {padding-top: 2rem; max-width: 1100px;}
    .hero {
        padding: 1.4rem 1.6rem;
        border-radius: 14px;
        background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
        color: white;
        margin-bottom: 1.2rem;
    }
    .hero h1 {margin: 0; font-size: 1.9rem; color: white;}
    .hero p {margin: .3rem 0 0 0; opacity: .9;}
    .title-card {
        padding: 1rem 1.2rem;
        border-radius: 12px;
        border: 1px solid rgba(128,128,128,.25);
        margin-bottom: 1rem;
    }
    .title-card h2 {margin: 0; font-size: 1.5rem;}
    </style>
    """,
    unsafe_allow_html=True,
)

# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------
def to_text(value) -> str:
    """Render str / list / dict outputs as markdown-friendly text."""
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    if isinstance(value, (list, tuple)):
        return "\n".join(f"- {item}" for item in value)
    if isinstance(value, dict):
        return "\n".join(f"- **{k}**: {v}" for k, v in value.items())
    return str(value)


def build_report(result: dict) -> str:
    return (
        f"# {result['title']}\n\n"
        f"_Generated {datetime.now():%Y-%m-%d %H:%M}_\n\n"
        f"## Summary\n{to_text(result['summary'])}\n\n"
        f"## Action Items\n{to_text(result['action_items'])}\n\n"
        f"## Key Decisions\n{to_text(result['key_decisions'])}\n\n"
        f"## Open Questions\n{to_text(result['open_questions'])}\n\n"
        f"## Transcript\n{result['transcript']}\n"
    )


def run_pipeline_ui(source: str, language: str) -> dict:
    """Same steps as the CLI pipeline, with live progress in the UI."""
    with st.status("Processing your video...", expanded=True) as status:
        st.write("🎧 Downloading / preparing audio...")
        chunks = process_input(source)

        st.write("📝 Transcribing...")
        transcript = transcribe_all(chunks, language)

        st.write("🏷️ Generating title...")
        title = generate_title(transcript)

        st.write("📋 Summarizing...")
        summary = summarize(transcript)

        st.write("✅ Extracting action items...")
        action_items = extract_action_items(transcript)

        st.write("🔑 Extracting key decisions...")
        decisions = extract_key_decisions(transcript)

        st.write("❓ Finding open questions...")
        questions = extract_questions(transcript)

        st.write("🧠 Building chat index (RAG)...")
        rag_chain = build_rag_chain(transcript)

        status.update(label="Done!", state="complete", expanded=False)

    return {
        "title": title,
        "transcript": transcript,
        "summary": summary,
        "action_items": action_items,
        "key_decisions": decisions,
        "open_questions": questions,
        "rag_chain": rag_chain,
    }


# --------------------------------------------------------------------------
# Session state
# --------------------------------------------------------------------------
if "result" not in st.session_state:
    st.session_state.result = None
if "messages" not in st.session_state:
    st.session_state.messages = []

# --------------------------------------------------------------------------
# Sidebar
# --------------------------------------------------------------------------
with st.sidebar:
    st.header("⚙️ Input")
    input_type = st.radio("Source type", ["YouTube URL", "Upload file"], horizontal=True)
    language = st.selectbox("Language", ["english", "hinglish"])

    source = None
    temp_path = None

    if input_type == "YouTube URL":
        source = st.text_input("YouTube URL", placeholder="https://youtube.com/watch?v=...")
    else:
        uploaded = st.file_uploader(
            "Audio / video file",
            type=["mp3", "wav", "m4a", "mp4", "mkv", "mov", "webm", "ogg"],
        )
        if uploaded is not None:
            suffix = os.path.splitext(uploaded.name)[1]
            tmp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
            tmp.write(uploaded.getbuffer())
            tmp.close()
            temp_path = tmp.name
            source = temp_path

    analyze = st.button("🚀 Analyze", type="primary", use_container_width=True, disabled=not source)

    if st.session_state.result:
        if st.button("🗑️ Start over", use_container_width=True):
            st.session_state.result = None
            st.session_state.messages = []
            st.rerun()

    st.divider()
    st.caption("Powered by your transcription, summarization and RAG pipeline.")

# --------------------------------------------------------------------------
# Header
# --------------------------------------------------------------------------
st.markdown(
    """
    <div class="hero">
        <h1>🎬 AI Video Assistant</h1>
        <p>Turn any video or meeting into a summary, action items, decisions and a chat you can ask questions to.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# --------------------------------------------------------------------------
# Run pipeline
# --------------------------------------------------------------------------
if analyze and source:
    st.session_state.messages = []
    try:
        st.session_state.result = run_pipeline_ui(source.strip(), language)
    except Exception as e:
        st.session_state.result = None
        st.error(f"Something went wrong: {e}")
    finally:
        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                pass

# --------------------------------------------------------------------------
# Results
# --------------------------------------------------------------------------
result = st.session_state.result

if result is None:
    st.info("👈 Choose a YouTube URL or upload a file in the sidebar, then click **Analyze**.")
else:
    st.markdown(
        f'<div class="title-card"><h2>📌 {result["title"]}</h2></div>',
        unsafe_allow_html=True,
    )

    c1, c2, c3 = st.columns(3)
    c1.metric("Transcript words", f"{len(result['transcript'].split()):,}")
    c2.metric("Language", language.capitalize())
    c3.download_button(
        "⬇️ Download report",
        data=build_report(result),
        file_name="video_report.md",
        mime="text/markdown",
        use_container_width=True,
    )

    tab_summary, tab_actions, tab_decisions, tab_questions, tab_transcript, tab_chat = st.tabs(
        ["📋 Summary", "✅ Action Items", "🔑 Decisions", "❓ Open Questions", "📝 Transcript", "💬 Chat"]
    )

    with tab_summary:
        st.markdown(to_text(result["summary"]))

    with tab_actions:
        st.markdown(to_text(result["action_items"]) or "_No action items found._")

    with tab_decisions:
        st.markdown(to_text(result["key_decisions"]) or "_No key decisions found._")

    with tab_questions:
        st.markdown(to_text(result["open_questions"]) or "_No open questions found._")

    with tab_transcript:
        st.text_area("Full transcript", result["transcript"], height=420, label_visibility="collapsed")
        st.download_button(
            "⬇️ Download transcript",
            data=result["transcript"],
            file_name="transcript.txt",
            mime="text/plain",
        )

    with tab_chat:
        st.caption("Ask anything about the video. Answers come from the transcript.")

        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

        if question := st.chat_input("Ask a question about this video..."):
            st.session_state.messages.append({"role": "user", "content": question})
            with st.chat_message("user"):
                st.markdown(question)

            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    try:
                        answer = ask_question(result["rag_chain"], question)
                    except Exception as e:
                        answer = f"Sorry, I hit an error: {e}"
                st.markdown(answer)
            st.session_state.messages.append({"role": "assistant", "content": answer})