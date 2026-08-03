import streamlit as st
from groq import Groq
from PyPDF2 import PdfReader

from config import (
    GROQ_API_KEY,
    MODEL_NAME,
    MAX_SUMMARY_LENGTH
)

client = Groq(api_key=GROQ_API_KEY)


# ===========================
# READ PDF
# ===========================

def extract_text(file):

    reader = PdfReader(file)

    text = ""

    for page in reader.pages:

        page_text = page.extract_text()

        if page_text:

            text += page_text + "\n"

    return text


# ===========================
# SUMMARY
# ===========================

def generate_summary(text):

    prompt = f"""
Summarize the following notes.

Maximum {MAX_SUMMARY_LENGTH} characters.

{text}
"""

    response = client.chat.completions.create(

        model=MODEL_NAME,

        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]

    )

    return response.choices[0].message.content


# ===========================
# ASK PDF
# ===========================

def ask_pdf(text, question):

    prompt = f"""
Study Material

{text}

Question

{question}

Answer only from the study material.
"""

    response = client.chat.completions.create(

        model=MODEL_NAME,

        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]

    )

    return response.choices[0].message.content


# ===========================
# MAIN
# ===========================

def show():

    st.title("📄 PDF Study Assistant")

    uploaded = st.file_uploader(

        "Upload PDF",

        type=["pdf"]

    )

    if uploaded is None:

        return

    with st.spinner("Reading PDF..."):

        text = extract_text(uploaded)

    tab1, tab2 = st.tabs(

        [

            "Summary",

            "Ask PDF"

        ]

    )

    with tab1:

        if st.button("Generate Summary"):

            summary = generate_summary(text)

            st.success("Done")

            st.write(summary)

            st.download_button(

                "Download Summary",

                summary,

                file_name="summary.txt"

            )

    with tab2:

        question = st.text_input(

            "Ask anything"

        )

        if st.button("Ask"):

            answer = ask_pdf(

                text,

                question

            )

            st.write(answer)