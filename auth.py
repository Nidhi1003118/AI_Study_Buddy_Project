# auth.py
"""
AI Study Buddy - FINAL Authentication Layer
Works with database.py
"""

import re
import bcrypt
import streamlit as st

from config import (
    DEFAULT_LEVEL,
    DEFAULT_INTEREST,
    DEFAULT_PROFILE_IMAGE,
)

from database import (
    create_user,
    get_user_by_username,
    get_user_by_email,
)


# ---------------- Session ---------------- #

def initialize_session():
    defaults = {
        "logged_in": False,
        "user_id": None,
        "username": "",
    }
    for k, v in defaults.items():
        st.session_state.setdefault(k, v)


# ---------------- Validation ---------------- #

EMAIL_PATTERN = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"


def _valid_email(email):
    return re.match(EMAIL_PATTERN, email) is not None


# ---------------- Password ---------------- #

def _hash_password(password):
    return bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    ).decode("utf-8")


def _verify_password(password, hashed):
    return bcrypt.checkpw(
        password.encode("utf-8"),
        hashed.encode("utf-8")
    )


# ---------------- Register ---------------- #

def register_user(
    username,
    email,
    password,
    confirm_password,
    level=DEFAULT_LEVEL,
    interest=DEFAULT_INTEREST,
    image=DEFAULT_PROFILE_IMAGE,
):
    username = username.strip()
    email = email.strip().lower()

    if len(username) < 3:
        return False, "Username must contain at least 3 characters."

    if not _valid_email(email):
        return False, "Enter a valid email."

    if len(password) < 8:
        return False, "Password must be at least 8 characters."

    if password != confirm_password:
        return False, "Passwords do not match."

    if get_user_by_username(username):
        return False, "Username already exists."

    if get_user_by_email(email):
        return False, "Email already exists."

    create_user(
        username,
        email,
        _hash_password(password),
        level,
        interest,
        image,
    )

    return True, "Registration successful."


# ---------------- Login ---------------- #

def login_user(username, password):
    user = get_user_by_username(username.strip())

    if user is None:
        return False

    if not _verify_password(password, user["password"]):
        return False

    st.session_state.logged_in = True
    st.session_state.user_id = user["id"]
    st.session_state.username = user["username"]

    return True


# ---------------- Logout ---------------- #

def logout():
    st.session_state.logged_in = False
    st.session_state.user_id = None
    st.session_state.username = ""


def is_logged_in():
    return st.session_state.get("logged_in", False)