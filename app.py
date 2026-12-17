"""Sanskriti Connect - AI-powered career guidance chatbot for cultural & creative fields.

Run:  streamlit run app.py
"""
import os
from datetime import datetime

import streamlit as st
from dotenv import load_dotenv

from llm import DEFAULT_MODELS, ENV_KEYS, get_reply
from prompts import APP_NAME, CAREER_FIELDS, QUICK_PROMPTS, TAGLINE, build_system_prompt

load_dotenv()

st.set_page_config(page_title=APP_NAME, page_icon="🪔", layout="wide")

# ---------- session state ----------
if "messages" not in st.session_state:
    st.session_state.messages = []
if "pending" not in st.session_state:
    st.session_state.pending = None

# ---------- sidebar ----------
with st.sidebar:
    st.title("🪔 " + APP_NAME)
    st.caption(TAGLINE)

    st.subheader("Your profile")
    interests = st.multiselect("Cultural interests", list(CAREER_FIELDS.keys()))
    education = st.selectbox(
        "Education level",
        ["Class 8-10", "Class 11-12", "Undergraduate", "Postgraduate", "Working professional", "Other"],
        index=2,
    )
    location = st.text_input("Your city / state (optional)")
    language = st.selectbox("Reply language", ["English", "Hindi", "Hinglish"])

    st.subheader("AI settings")
    provider = st.radio("Provider", ["Offline demo", "Groq", "Gemini", "OpenAI"])
    if provider == "Offline demo":
        api_key = ""
        st.info("No key needed. Answers come from built-in knowledge (not a live AI).")
    else:
        env_key = os.getenv(ENV_KEYS[provider])
        api_key = st.text_input(
            f"{provider} API key",
            type="password",
            value="",
            placeholder="Loaded from .env" if env_key else "Paste your key",
        )
    model = st.text_input("Model", value=DEFAULT_MODELS[provider])
    temperature = st.slider("Creativity", 0.0, 1.0, 0.7, 0.1)

    col1, col2 = st.columns(2)
    if col1.button("Clear chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
    if st.session_state.messages:
        transcript = "\n\n".join(
            f"{m['role'].upper()}: {m['content']}" for m in st.session_state.messages
        )
        col2.download_button(
            "Save chat",
            transcript,
            file_name=f"sanskriti_connect_{datetime.now():%Y%m%d_%H%M}.txt",
            use_container_width=True,
        )

# ---------- main area ----------
st.title("🪔 " + APP_NAME)
st.markdown(f"**{TAGLINE}**")
st.caption(
    "Ask about careers in dance, music, art, heritage, literature, film, design and more. "
    "AI guidance can be wrong - verify fees, dates and eligibility on official websites."
)

if not st.session_state.messages:
    st.markdown("#### Try asking:")
    cols = st.columns(2)
    for i, q in enumerate(QUICK_PROMPTS):
        if cols[i % 2].button(q, key=f"quick_{i}", use_container_width=True):
            st.session_state.pending = q
            st.rerun()

for m in st.session_state.messages:
    with st.chat_message(m["role"], avatar="🧑" if m["role"] == "user" else "🪔"):
        st.markdown(m["content"])

user_input = st.chat_input("Tell me about your passion or ask a career question...")
if st.session_state.pending:
    user_input = st.session_state.pending
    st.session_state.pending = None

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user", avatar="🧑"):
        st.markdown(user_input)

    system_prompt = build_system_prompt(interests, education, location, language)
    with st.chat_message("assistant", avatar="🪔"):
        with st.spinner("Exploring possibilities..."):
            try:
                # keep the last 20 turns to control cost
                history = st.session_state.messages[-20:]
                reply = get_reply(
                    provider, history, system_prompt,
                    api_key=api_key or None, model=model, temperature=temperature,
                )
            except Exception as e:  # show friendly error, keep app alive
                reply = f"⚠️ Sorry, I couldn't get a response.\n\n`{e}`"
        st.markdown(reply)
    st.session_state.messages.append({"role": "assistant", "content": reply})
