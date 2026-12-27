import hashlib, logging, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import streamlit as st
from app import agent, mcp_client, voice
from app.config import EMPLOYEE_ID

st.set_page_config(page_title="HR/IT Helpdesk", page_icon="💬")
st.title("HR/IT Helpdesk Agent")
st.caption(f"Demo login: {EMPLOYEE_ID}")
state = st.session_state
state.setdefault("history", [])

typed = st.chat_input("Ask an HR or IT question")
recording = st.audio_input("Or ask by voice")
question, spoken = typed, False
if not question and recording:
    audio = recording.getvalue()
    digest = hashlib.sha256(audio).hexdigest()
    if digest != state.get("last_audio"):
        state["last_audio"] = digest
        try:
            question, spoken = voice.transcribe(audio), True
        except Exception:
            logging.exception("speech to text failed")
            st.error("Could not transcribe. Check GROQ_API_KEY and try again.")

if question:
    try:
        with st.spinner("Working..."):
            result = agent.ask(question, EMPLOYEE_ID)
            wav = None
            if spoken:
                try:
                    wav = voice.speak(result["answer"])
                except Exception:
                    logging.exception("text to speech failed")
        state.history.append((question, result, wav))
        state.pending = result.get("pending_ticket")
    except Exception:
        logging.exception("request failed")
        st.error("Something went wrong (API limit or database down). See the terminal log.")

for i, (q, r, wav) in enumerate(state.history):
    st.chat_message("user").write(q)
    with st.chat_message("assistant"):
        st.write(r["answer"])
        if r.get("sources"):
            st.caption("Sources: " + "; ".join(r["sources"]))
        if wav:
            st.audio(wav, format="audio/wav", autoplay=i == len(state.history) - 1)
        with st.expander("How this was answered"):
            st.write(r["trace"])

if state.get("pending"):
    yes, no = st.columns(2)
    if yes.button("Create ticket"):
        st.success(mcp_client.call_tool(EMPLOYEE_ID, "create_ticket", {"title": state.pending}))
        state.pending = None
    if no.button("Cancel"):
        state.pending = None
        st.rerun()
