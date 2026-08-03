# database.py
"""
AI Study Buddy - FINAL Database Layer
Handles ONLY database operations.
No authentication/business logic here.
"""

import sqlite3
from contextlib import closing
from datetime import datetime

from config import DATABASE_PATH


def connect():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def create_tables():
    with closing(connect()) as conn:
        cur = conn.cursor()

        cur.execute("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            level TEXT,
            interest TEXT,
            image TEXT,
            created_at TEXT NOT NULL
        )
        """)

        cur.execute("""
        CREATE TABLE IF NOT EXISTS chats(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            question TEXT NOT NULL,
            answer TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
        )
        """)

        cur.execute("""
        CREATE TABLE IF NOT EXISTS notes(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
        )
        """)

        cur.execute("""
        CREATE TABLE IF NOT EXISTS quiz_history(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            topic TEXT NOT NULL,
            score INTEGER NOT NULL,
            total INTEGER NOT NULL,
            accuracy REAL NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
        )
        """)
        conn.commit()


# ---------- Users ----------

def create_user(username, email, password, level, interest, image):
    with closing(connect()) as conn:
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO users
            (username,email,password,level,interest,image,created_at)
            VALUES (?,?,?,?,?,?,?)
        """, (
            username, email, password, level,
            interest, image,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))
        conn.commit()
        return cur.lastrowid


def get_user_by_username(username):
    with closing(connect()) as conn:
        return conn.execute(
            "SELECT * FROM users WHERE username=?",
            (username,)
        ).fetchone()


def get_user_by_email(email):
    with closing(connect()) as conn:
        return conn.execute(
            "SELECT * FROM users WHERE email=?",
            (email,)
        ).fetchone()


def get_user(user_id):
    with closing(connect()) as conn:
        return conn.execute(
            "SELECT * FROM users WHERE id=?",
            (user_id,)
        ).fetchone()


# ---------- Chats ----------

def save_chat(user_id, question, answer):
    with closing(connect()) as conn:
        conn.execute("""
            INSERT INTO chats
            (user_id,question,answer,created_at)
            VALUES (?,?,?,?)
        """, (
            user_id,
            question,
            answer,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))
        conn.commit()


def get_chats(user_id):
    with closing(connect()) as conn:
        return conn.execute("""
            SELECT * FROM chats
            WHERE user_id=?
            ORDER BY id DESC
        """, (user_id,)).fetchall()


# ---------- Notes ----------

def add_note(user_id, title, content):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with closing(connect()) as conn:
        conn.execute("""
            INSERT INTO notes
            (user_id,title,content,created_at,updated_at)
            VALUES (?,?,?,?,?)
        """, (user_id, title, content, now, now))
        conn.commit()


def get_notes(user_id):
    with closing(connect()) as conn:
        return conn.execute("""
            SELECT * FROM notes
            WHERE user_id=?
            ORDER BY updated_at DESC
        """, (user_id,)).fetchall()


def delete_note(note_id):
    with closing(connect()) as conn:
        conn.execute("DELETE FROM notes WHERE id=?", (note_id,))
        conn.commit()


# ---------- Quiz ----------

def save_quiz(user_id, topic, score, total):
    accuracy = round((score / total) * 100, 2)
    with closing(connect()) as conn:
        conn.execute("""
            INSERT INTO quiz_history
            (user_id,topic,score,total,accuracy,created_at)
            VALUES (?,?,?,?,?,?)
        """, (
            user_id, topic, score, total,
            accuracy,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))
        conn.commit()


def get_quiz_history(user_id):
    with closing(connect()) as conn:
        return conn.execute("""
            SELECT * FROM quiz_history
            WHERE user_id=?
            ORDER BY id DESC
        """, (user_id,)).fetchall()