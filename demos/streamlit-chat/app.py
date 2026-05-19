"""Streamlit chat demo — "client meeting Tuesday, working demo Wednesday".

A streaming chat UI in ~60 lines, built on `lib/` and the conversation
pattern. It shows the things a client meeting actually needs: a real
conversation with memory, live token streaming, and a running cost figure.

Run:  streamlit run demos/streamlit-chat/app.py
"""

from __future__ import annotations

import streamlit as st
from dotenv import load_dotenv

from lib.observability import CostTracker
from lib.providers import Message, Role, get_provider
from lib.utils.streaming import collect_stream

load_dotenv()

st.set_page_config(page_title="AI Solutions — Chat Demo", page_icon="💬")
st.title("💬 Chat demo")

# --- Session state: conversation history + cost tracker ---------------------
if "history" not in st.session_state:
    st.session_state.history = []  # list[Message]
    st.session_state.tracker = CostTracker(session_id="streamlit-demo")

with st.sidebar:
    st.header("Settings")
    provider = st.selectbox("Provider", ["anthropic", "openai", "bedrock", "vertex"])
    system_prompt = st.text_area("System prompt", "You are a helpful, concise assistant.")
    st.caption("Provider swaps with zero code change — see lib/providers.")
    st.metric("Session cost (USD)", f"${st.session_state.tracker.session_total_usd:.4f}")

# --- Replay the conversation so far -----------------------------------------
for msg in st.session_state.history:
    with st.chat_message("user" if msg.role is Role.USER else "assistant"):
        st.markdown(msg.content)

# --- Handle a new turn ------------------------------------------------------
if prompt := st.chat_input("Ask something..."):
    st.session_state.history.append(Message(Role.USER, prompt))
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        placeholder = st.empty()
        buffer: list[str] = []

        def render(delta: str) -> None:
            buffer.append(delta)
            placeholder.markdown("".join(buffer))

        llm = get_provider(provider)
        response = collect_stream(
            llm.stream(st.session_state.history, system=system_prompt),
            on_text=render,
            model=llm.default_model,
            provider=provider,
        )

    st.session_state.history.append(Message(Role.ASSISTANT, response.text))
    st.session_state.tracker.record(response.usage, response.model, provider,
                                    label="streamlit-chat")
    st.rerun()  # refresh the sidebar cost metric
