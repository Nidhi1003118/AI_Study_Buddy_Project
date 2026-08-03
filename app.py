import streamlit as st

from config import PAGE_TITLE, PAGE_ICON, LAYOUT
from database import create_tables
from auth import (
    initialize_session,
    login_user,
    register_user,
    logout,
    is_logged_in,
)

import dashboard
import chatbot
import notes
import quiz
import pdf_utils


st.set_page_config(
    page_title=PAGE_TITLE,
    page_icon=PAGE_ICON,
    layout=LAYOUT,
)

create_tables()
initialize_session()


def login_page():
    st.title("🤖 AI Study Buddy")

    tab1, tab2 = st.tabs(["Login", "Register"])

    with tab1:
        user = st.text_input("Username", key="login_user")
        pwd = st.text_input("Password", type="password", key="login_pwd")

        if st.button("Login", use_container_width=True):
            if login_user(user, pwd):
                st.success("Login Successful")
                st.rerun()
            else:
                st.error("Invalid username or password.")

    with tab2:
        username = st.text_input("Username")
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        confirm = st.text_input("Confirm Password", type="password")

        level = st.selectbox(
            "Level",
            ["Beginner", "Intermediate", "Advanced"]
        )

        interest = st.text_input(
            "Interest",
            value="Artificial Intelligence"
        )

        if st.button("Create Account", use_container_width=True):
            ok, msg = register_user(
                username,
                email,
                password,
                confirm,
                level,
                interest,
            )
            if ok:
                st.success(msg)
            else:
                st.error(msg)


def main_app():
    st.sidebar.title("🎓 AI Study Buddy")

    page = st.sidebar.radio(
        "Navigation",
        [
            "🏠 Dashboard",
            "🤖 AI Chat",
            "📝 Notes",
            "🎯 Quiz",
            "📄 PDF Assistant",
        ],
    )

    st.sidebar.markdown("---")
    st.sidebar.write(
        f"👤 {st.session_state.get('username','')}"
    )

    if st.sidebar.button("🚪 Logout"):
        logout()
        st.rerun()

    if page == "🏠 Dashboard":
        dashboard.show()

    elif page == "🤖 AI Chat":
        chatbot.show()

    elif page == "📝 Notes":
        notes.show()

    elif page == "🎯 Quiz":
        quiz.show()

    elif page == "📄 PDF Assistant":
        pdf_utils.show()


if is_logged_in():
    main_app()
else:
    login_page()