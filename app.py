from openai import OpenAI

client = OpenAI(api_key="")

import streamlit as st
import requests

st.set_page_config(page_title="AI Study Buddy", layout="wide")

# ---------------- SESSION INIT ----------------
if "users" not in st.session_state:
    st.session_state.users = {}  # username: password

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "current_user" not in st.session_state:
    st.session_state.current_user = ""

if "chat" not in st.session_state:
    st.session_state.chat = []

if "mode" not in st.session_state:
    st.session_state.mode = "login"  # login or signup

# ---------------- AUTH SCREENS ----------------
if not st.session_state.logged_in:
    st.markdown("<h1 style='text-align:center;'>🤖 AI Study Buddy</h1>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1,2,1])
    with col2:
        if st.session_state.mode == "login":
            st.subheader("🔑 Login")
            u = st.text_input("Username")
            p = st.text_input("Password", type="password")

            if st.button("Login"):
                if u in st.session_state.users and st.session_state.users[u] == p:
                    st.session_state.logged_in = True
                    st.session_state.current_user = u
                    st.rerun()
                else:
                    st.error("Invalid username or password")

            st.markdown("Don't have an account?")
            if st.button("Go to Sign Up"):
                st.session_state.mode = "signup"
                st.rerun()

        else:
            st.subheader("📝 Sign Up")
            nu = st.text_input("Create Username")
            np = st.text_input("Create Password", type="password")

            if st.button("Create Account"):
                if nu.strip() and np.strip():
                    if nu in st.session_state.users:
                        st.error("Username already exists")
                    else:
                        st.session_state.users[nu] = np
                        st.success("Account created! Please login.")
                        st.session_state.mode = "login"
                        st.rerun()
                else:
                    st.error("Fill all fields")

    st.stop()

# ---------------- MAIN APP ----------------
st.markdown("""
<style>
body { background-color: #0e1117; color: white; }
.stTextInput>div>div>input { background-color: #1e1e1e; color: white; }
.stTextArea textarea { background-color: #1e1e1e; color: white; }
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.title("🤖 AI Study Buddy")
    st.write(f"👋 Welcome, **{st.session_state.current_user}**")

    level = st.selectbox("Learning Level", ["Beginner", "Intermediate", "Advanced"])
    interest = st.text_input("Your Interest", "Science")

    st.markdown("---")
    page = st.radio("Menu", ["Chat", "Summarize Notes", "Quiz Me"])

    if st.button("🚪 Logout"):
        st.session_state.logged_in = False
        st.session_state.current_user = ""
        st.session_state.chat = []
        st.session_state.mode = "login"
        st.rerun()

def fetch_topic(topic):
    topic = topic.strip()

    # 1️⃣ Wikipedia Summary API
    try:
        wiki_url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{topic.replace(' ', '_')}"
        r = requests.get(wiki_url, timeout=5)

        if r.status_code == 200:
            data = r.json()
            if "extract" in data and len(data["extract"]) > 50:
                return data["extract"]
    except:
        pass

    # 2️⃣ DuckDuckGo Instant Answer API
    try:
        ddg_url = "https://api.duckduckgo.com/"
        params = {
            "q": topic,
            "format": "json",
            "no_html": 1,
            "skip_disambig": 1
        }
        r = requests.get(ddg_url, params=params, timeout=5)
        data = r.json()

        if data.get("AbstractText"):
            return data["AbstractText"]
    except:
        pass

    # 3️⃣ Smart fallback (dynamic, not same for all)
    words = topic.split()

    if len(words) == 1:
        return f"'{topic}' is a common term used in daily life and studies. It can represent an object, idea, or concept. Learning about '{topic}' helps us understand the world around us in a better and more meaningful way."

    if topic.lower().startswith("what is"):
        real = topic[7:]
        return f"{real.capitalize()} is a topic that many students learn in their studies. It helps build basic understanding and is useful in real life, technology, and education."

    return f"{topic} is an interesting topic. It is studied to gain knowledge and improve understanding in that area. Exploring '{topic}' helps students think better and learn new things."



def personalize(text, level):
    if level == "Beginner":
        return f"In very simple words:\n\n{text[:500]}"
    elif level == "Intermediate":
        return f"In easy detail:\n\n{text[:800]}"
    else:
        return f"In detailed form:\n\n{text}"

# ---------------- PAGES ----------------
if page == "Chat":
    st.header("💬 Chat with Your Study Buddy")

    for role, msg in st.session_state.chat:
        if role == "user":
            st.markdown(f"**You:** {msg}")
        else:
            st.markdown(f"**Buddy:** {msg}")

    user_input = st.text_input("Type your topic or question")
    
    if st.button("Ask"):
        if user_input.strip():
            st.session_state.chat.append(("user", user_input))
            info = fetch_topic(user_input)
            reply = personalize(info, level)
            st.session_state.chat.append(("bot", reply))
            st.rerun()
    
    if st.button("🎤 Speak"):
        r = sr.Recognizer()

        status = st.empty()   # temporary UI box
        status.info("🎧 Listening... Speak now")

        with sr.Microphone() as source:
            audio = r.listen(source)

        status.empty()  # listening message हटवतो

        try:
            spoken_text = r.recognize_google(audio)

            st.session_state.chat.append(("user", spoken_text))

            info = fetch_topic(spoken_text)
            reply = personalize(info, level)
            st.session_state.chat.append(("bot", reply))

            st.rerun()

        except:
            st.error("Sorry, could not understand your voice.")



elif page == "Summarize Notes":
    st.header("📝 Summarize Your Notes")
    st.write("Paste your notes below. Summary will be generated automatically.")

    notes = st.text_area("Paste your notes here", height=300)

    if notes.strip():
        # Full text based smart summary
        sentences = notes.replace("\n", " ").split(".")
        clean = [s.strip() for s in sentences if len(s.strip()) > 25]

        if len(clean) > 8:
            clean = clean[:8]

        summary = "🔹 " + "\n🔹 ".join(clean)

        st.markdown("### 📌 Summary")
        st.write(summary)
    else:
        st.info("Paste your notes to see summary.")



elif page == "Quiz Me":
    st.header("🧠 Quiz Me")
    topic = st.text_input("Enter topic for quiz")

    def generate_quiz(topic):
        t = topic.lower()

        if t in ["dog", "cat", "cow", "lion", "tiger", "animal"]:
            return [
                {
                    "q": f"What is a {topic}?",
                    "options": ["An animal", "A machine", "A software", "A place"],
                    "ans": 0
                },
                {
                    "q": f"Why are {topic}s important?",
                    "options": ["They help humans", "They waste time", "No use", "Only for fun"],
                    "ans": 0
                },
                {
                    "q": f"Where do {topic}s mostly live?",
                    "options": ["Homes / Nature", "Hospitals", "Computers", "Factories"],
                    "ans": 0
                }
            ]

        elif "machine" in t or "ai" in t or "learning" in t:
            return [
                {
                    "q": f"What best defines {topic}?",
                    "options": ["A technology", "An animal", "A movie", "A food"],
                    "ans": 0
                },
                {
                    "q": f"Where is {topic} used most?",
                    "options": ["Technology", "Cooking", "Farming", "Sports"],
                    "ans": 0
                },
                {
                    "q": f"Why do people learn {topic}?",
                    "options": ["To build smart systems", "To waste time", "For fun only", "No reason"],
                    "ans": 0
                }
            ]

        else:
            return [
                {
                    "q": f"What is {topic}?",
                    "options": ["A concept", "A food", "A movie", "A game"],
                    "ans": 0
                },
                {
                    "q": f"Why is {topic} studied?",
                    "options": ["To gain knowledge", "For timepass", "No use", "Only for fun"],
                    "ans": 0
                },
                {
                    "q": f"Where is {topic} useful?",
                    "options": ["Education & life", "Nowhere", "Only movies", "Only games"],
                    "ans": 0
                }
            ]

    if "quiz" not in st.session_state:
        st.session_state.quiz = None
        st.session_state.answers = {}

    if st.button("Generate Quiz"):
        if topic.strip():
            st.session_state.quiz = generate_quiz(topic)
            st.session_state.answers = {}

    if st.session_state.quiz:
        for i, q in enumerate(st.session_state.quiz):
            st.subheader(f"Q{i+1}. {q['q']}")
            choice = st.radio(
                "Choose one:",
                q["options"],
                key=f"q{i}"
            )
            st.session_state.answers[i] = choice

        if st.button("Submit Quiz"):
            score = 0
            for i, q in enumerate(st.session_state.quiz):
                if st.session_state.answers.get(i) == q["options"][q["ans"]]:
                    score += 1

            st.success(f"Your Score: {score} / {len(st.session_state.quiz)}")
