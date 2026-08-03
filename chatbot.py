# chatbot.py

import streamlit as st
from groq import Groq

from config import (
    GROQ_API_KEY,
    MODEL_NAME,
    MAX_CHAT_HISTORY
)

from database import (
    save_chat,
    get_chats
)


client = Groq(api_key=GROQ_API_KEY)


# ===========================
# SESSION
# ===========================

def initialize_chat():

    if "messages" not in st.session_state:

        st.session_state.messages = []


# ===========================
# AI RESPONSE
# ===========================

def generate_answer(question):

    try:

        response = client.chat.completions.create(

            model=MODEL_NAME,

            messages=[

                {
                    "role": "system",
                    "content": "You are an AI Study Buddy. Explain concepts simply with examples."
                },

                {
                    "role": "user",
                    "content": question
                }

            ],

            temperature=0.5

        )

        return response.choices[0].message.content

    except Exception as e:

        return f"Error : {e}"


# ===========================
# MAIN
# ===========================

def show():

    initialize_chat()

    st.title("🤖 AI Study Buddy")

    user_id = st.session_state.get("user_id")

    # ---------------- Sidebar ----------------

    with st.sidebar:

        st.subheader("💬 Previous Chats")

        if user_id:
            chats = get_chats(user_id)

            for row in chats:

                with st.expander(row["created_at"]):

                    st.markdown("**Question**")
                    st.write(row["question"])

                    st.markdown("**Answer**")
                    st.write(row["answer"])

        if st.button("🗑 Clear Current Chat", key="clear_chat"):

            st.session_state.messages = []

            st.rerun()
    # ---------------- Current Chat ----------------

    for msg in st.session_state.messages:

        with st.chat_message(msg["role"]):

            st.markdown(msg["content"])

    prompt = st.chat_input("Ask anything...")

    if not prompt:

        return

    st.session_state.messages.append(

        {

            "role": "user",

            "content": prompt

        }

    )

    with st.chat_message("user"):

        st.markdown(prompt)

    with st.chat_message("assistant"):

        with st.spinner("Thinking..."):

            answer = generate_answer(prompt)

            st.markdown(answer)

    st.session_state.messages.append(

        {

            "role": "assistant",

            "content": answer

        }

    )

    if user_id:

        save_chat(

            user_id,

            prompt,

            answer

        )