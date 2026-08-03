# quiz.py

import json
import streamlit as st
from groq import Groq

from config import (
    GROQ_API_KEY,
    MODEL_NAME,
    TOTAL_QUESTIONS
)

from database import (
    save_quiz,
    get_quiz_history
)

client = Groq(api_key=GROQ_API_KEY)


# ===========================
# GENERATE QUIZ
# ===========================

def generate_quiz(topic):

    prompt = f"""
Create {TOTAL_QUESTIONS} multiple choice questions.

Topic: {topic}

Return ONLY valid JSON.

Format:

[
  {{
    "question":"Question",
    "options":["A","B","C","D"],
    "answer":"Correct Option"
  }}
]
"""

    try:

        response = client.chat.completions.create(

            model=MODEL_NAME,

            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],

            temperature=0.4

        )

        return json.loads(
            response.choices[0].message.content
        )

    except Exception:

        return []


# ===========================
# HISTORY
# ===========================

def history():

    user_id = st.session_state.get("user_id")

    if not user_id:
        return

    rows = get_quiz_history(user_id)

    if not rows:
        return

    st.subheader("📊 Previous Attempts")

    for row in rows:

        st.write(

            f"{row['created_at']} | "

            f"{row['topic']} | "

            f"{row['score']}/{row['total']} "

            f"({row['accuracy']}%)"

    )

# ===========================
# MAIN
# ===========================

def show():

    st.title("🎯 AI Quiz")

    topic = st.text_input(
        "Enter Topic"
    )

    if st.button("Generate Quiz"):

        if not topic:

            st.warning("Enter topic")

            return

        questions = generate_quiz(topic)

        if not questions:

            st.error("Quiz generation failed.")

            return

        score = 0

        answers = []

        st.session_state.quiz = questions

        st.session_state.answers = answers

    if "quiz" not in st.session_state:

        history()

        return

    quiz = st.session_state.quiz

    user_answers = []

    for i, q in enumerate(quiz):

        st.write(f"### Q{i+1}. {q['question']}")

        ans = st.radio(

            "",

            q["options"],

            key=i

        )

        user_answers.append(ans)

    if st.button("Submit Quiz"):

        score = 0

        for ans, q in zip(

            user_answers,

            quiz

        ):

            if ans == q["answer"]:

                score += 1

        st.success(

            f"Score : {score}/{len(quiz)}"

        )

        user_id = st.session_state.get("user_id")

        if user_id:

            save_quiz(

                user_id,

                topic,

                score,

                len(quiz)

            )

        del st.session_state.quiz

        st.rerun()