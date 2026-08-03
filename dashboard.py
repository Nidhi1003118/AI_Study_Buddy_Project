"""
dashboard.py - FINAL
AI Study Buddy
"""

import pandas as pd
import plotly.express as px
import streamlit as st

from database import (
    get_user,
    get_chats,
    get_notes,
    get_quiz_history,
)


def _current_user():
    return st.session_state.get("user_id")


def _profile():
    user = get_user(_current_user())
    if user is None:
        st.warning("User profile not found.")
        return

    c1, c2 = st.columns([1, 4])

    with c1:
        if user["image"]:
            try:
                st.image(user["image"], width=120)
            except Exception:
                pass

    with c2:
        st.subheader(user["username"])
        st.write(f"📧 {user['email']}")
        st.write(f"🎯 Level: {user['level']}")
        st.write(f"💡 Interest: {user['interest']}")
        st.caption(f"Joined: {user['created_at']}")


def _stats():
    chats = get_chats(_current_user())
    notes = get_notes(_current_user())
    quizzes = get_quiz_history(_current_user())

    avg = 0
    if quizzes:
        avg = round(
            sum(q["accuracy"] for q in quizzes) / len(quizzes),
            2
        )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("💬 Chats", len(chats))
    c2.metric("📝 Notes", len(notes))
    c3.metric("🎯 Quizzes", len(quizzes))
    c4.metric("📈 Avg Accuracy", f"{avg}%")

    return quizzes, chats


def _chart(quizzes):

    st.write(quizzes)
    return

    if not quizzes:
        st.info("No quiz history available.")
        return

    df = pd.DataFrame(
        quizzes,
        columns=[
            "topic",
            "score",
            "total",
            "accuracy",
            "created_at"
        ]
    )

    fig = px.bar(
        df,
        x="topic",
        y="accuracy",
        text="accuracy",
        title="Quiz Accuracy"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

def _recent_chats(chats):
    st.subheader("Recent Chats")

    if not chats:
        st.info("No chat history.")
        return

    for row in chats[:5]:
        with st.expander(row["created_at"]):
            st.markdown("**Question**")
            st.write(row["question"])
            st.markdown("**Answer**")
            st.write(row["answer"])


def show():

    if not _current_user():
        st.warning("Please login first.")
        return

    st.title("🏠 Dashboard")

    _profile()

    st.divider()

    quizzes, chats = _stats()

    st.divider()

    _chart(quizzes)

    st.divider()

    _recent_chats(chats)