import os

import httpx
import streamlit as st

API_URL = os.getenv("API_URL", "http://localhost:8000")

# configure standard page
st.set_page_config(page_title="Therapist vs. Logical Chat", layout="centered")
st.title("Chatbot: therapeutical or logical communication")
st.sidebar.image("./images/DDI.png")

# Initialize history 
if "history" not in st.session_state:
    st.session_state.history = []  # List of {"role", "content"}

# shows current conversation
for msg in st.session_state.history:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

prompt = st.chat_input("Insert message …")

if prompt:
    st.session_state.history.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    try:
        r = httpx.post(
            f"{API_URL}/chat",
            json={"messages": [
                {"role": "user", "content": m["content"]} if m["role"] == "user"
                else {"role": "assistant", "content": m["content"]}
                for m in st.session_state.history
            ]},
            timeout=60,
        )
        r.raise_for_status()
        data = r.json()
        reply = data["reply"]
        st.session_state.history.append({"role": "assistant", "content": reply})
        with st.chat_message("assistant"):
            st.markdown(reply)
            if data.get("message_type"):
                st.caption(f"classified as: {data['message_type']}")
    except httpx.HTTPError as e:
        st.error(f"API-Fehler: {e}")