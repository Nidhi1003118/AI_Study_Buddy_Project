"""
notes.py - FINAL
AI Study Buddy
"""

import streamlit as st

from database import (
    add_note,
    get_notes,
    delete_note,
)


def _current_user():
    return st.session_state.get("user_id")


def create_note():
    st.subheader("➕ Create Note")

    title = st.text_input("Title")
    content = st.text_area("Content", height=180)

    if st.button("💾 Save Note", use_container_width=True):
        if not title.strip() or not content.strip():
            st.warning("Title and content are required.")
            return

        add_note(
            _current_user(),
            title.strip(),
            content.strip()
        )

        st.success("Note saved successfully.")
        st.rerun()


def list_notes():

    notes = get_notes(_current_user())

    search = st.text_input("🔍 Search Notes")

    if search:
        keyword = search.lower()
        notes = [
            n for n in notes
            if keyword in n["title"].lower()
            or keyword in n["content"].lower()
        ]

    st.subheader(f"📝 My Notes ({len(notes)})")

    if not notes:
        st.info("No notes found.")
        return

    for note in notes:

        with st.expander(note["title"]):

            st.caption(
                f"Updated: {note['updated_at']}"
            )

            st.write(note["content"])

            c1, c2 = st.columns(2)

            with c1:
                st.download_button(
                    "⬇ Download",
                    data=note["content"],
                    file_name=f"{note['title']}.txt",
                    mime="text/plain",
                    key=f"d_{note['id']}"
                )

            with c2:
                if st.button(
                    "🗑 Delete",
                    key=f"del_{note['id']}"
                ):
                    delete_note(note["id"])
                    st.success("Note deleted.")
                    st.rerun()


def show():

    if not _current_user():
        st.warning("Please login first.")
        return

    st.title("📝 Notes")

    create_note()

    st.divider()

    list_notes()