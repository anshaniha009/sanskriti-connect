"""Sanskriti Connect - Phase 2 (no AI API). Run: streamlit run app.py"""
import streamlit as st

from chatbot import Chatbot

st.set_page_config(page_title="Sanskriti Connect (Phase 2)", page_icon="🪔")
st.title("🪔 Sanskriti Connect - Phase 2")
st.caption("Rule-based knowledge agent. Works offline. Ask 'Why?' after any answer.")

if "bot" not in st.session_state:
    st.session_state.bot = Chatbot()
    st.session_state.messages = []

with st.sidebar:
    st.subheader("What the bot remembers")
    for f in sorted(st.session_state.bot.facts):
        st.code(str(f))
    if st.button("Clear chat"):
        st.session_state.bot.reset()
        st.session_state.messages = []
        st.rerun()

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

if text := st.chat_input("e.g. I love kathak and I am in class 12"):
    st.session_state.messages.append({"role": "user", "content": text})
    answer = st.session_state.bot.reply(text)
    st.session_state.messages.append({"role": "assistant", "content": answer})
    st.rerun()
