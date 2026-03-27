import streamlit as st
import os
from dotenv import load_dotenv
from langchain_openrouter import ChatOpenRouter
import sqlite3
from datetime import datetime

# ---------------- LOAD ENV ---------------- #
load_dotenv()

api_key = os.getenv("OPENROUTER_API_KEY")

if not api_key:
    st.error("❌ API Key not found. Please check your .env file")
    st.stop()

os.environ["OPENROUTER_API_KEY"] = api_key

# ---------------- DATABASE ---------------- #
def init_db():
    conn = sqlite3.connect("chat.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_query TEXT,
        ai_response TEXT,
        time TEXT
    )
    """)

    conn.commit()
    conn.close()

def save_chat(user_query, ai_response):
    conn = sqlite3.connect("chat.db")
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO messages (user_query, ai_response, time)
    VALUES (?, ?, ?)
    """, (user_query, ai_response, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))

    conn.commit()
    conn.close()

def get_history():
    conn = sqlite3.connect("chat.db")
    cursor = conn.cursor()

    cursor.execute("SELECT user_query, ai_response, time FROM messages ORDER BY id DESC LIMIT 5")

    rows = cursor.fetchall()
    conn.close()
    return rows

# Initialize DB
init_db()

# ---------------- MODEL ---------------- #
model = ChatOpenRouter(
    model="nvidia/nemotron-3-super-120b-a12b:free",
    temperature=0
)

# ---------------- HELPER ---------------- #
def is_sql_query(text):
    sql_keywords = ["select", "insert", "update", "delete", "create", "drop", "alter"]
    text = text.lower()
    return any(keyword in text for keyword in sql_keywords)

# ---------------- FUNCTION ---------------- #
def optimize_sql(user_input):
    prompt = f"""
You are a professional SQL Optimization Assistant.

Your job:
- Analyze the given SQL query
- Improve performance
- Follow best practices

Rules:
- Replace SELECT * with required columns
- Convert subqueries into JOINs if better
- Suggest indexing where useful
- Optimize WHERE conditions
- Keep query clean and readable
- Do NOT change the logic of the query

If the input is NOT a valid SQL query:
Respond politely and ask the user to provide a SQL query.

Return output strictly in this format:

OPTIMIZED_QUERY:
<optimized SQL>

IMPROVEMENTS:
- point 1
- point 2

BEST_PRACTICES:
- point 1
- point 2

User Input:
{user_input}
"""

    response = model.invoke([
        {"role": "user", "content": prompt}
    ])
    return response.content

# ---------------- UI CONFIG ---------------- #
st.set_page_config(page_title="SQL Optimizer", page_icon="📊", layout="wide")

# ---------------- CUSTOM CSS ---------------- #
st.markdown("""
<style>
body {
    background-color: #0E1117;
}
.main {
    background-color: #0E1117;
}
.title {
    text-align: center;
    font-size: 32px;
    font-weight: 700;
    margin-bottom: 10px;
}
.subtitle {
    text-align: center;
    font-size: 16px;
    color: #9aa0a6;
    margin-bottom: 30px;
}
.card {
    background-color: #161B22;
    padding: 20px;
    border-radius: 10px;
    margin-top: 10px;
}
</style>
""", unsafe_allow_html=True)

# ---------------- HEADER ---------------- #
st.markdown('<div class="title">⚡ AI-Powered SQL Optimization Assistant</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Enhance performance with AI-driven insights</div>', unsafe_allow_html=True)

# ---------------- INPUT ---------------- #
user_input = st.text_area("📝 Enter your SQL query or message:", height=200)

# ---------------- BUTTON ---------------- #
if st.button("🚀 Submit"):

    if not user_input.strip():
        st.warning("⚠️ Please enter something")
    else:
        with st.spinner("Processing..."):

            # 🧠 Check if SQL
            if not is_sql_query(user_input):
                response = """
👋 Hello! I am your SQL Optimization Assistant.

I can help you improve SQL queries for better performance 🚀

👉 Please enter a valid SQL query (SELECT, INSERT, UPDATE, etc.)
and I will optimize it for you.
"""
            else:
                response = optimize_sql(user_input)

            # ✅ Save chat
            save_chat(user_input, response)

            optimized = ""
            improvements = ""
            best = ""

            # -------- PARSING -------- #
            if "OPTIMIZED_QUERY:" in response:
                parts = response.split("OPTIMIZED_QUERY:")
                if len(parts) > 1:
                    rest = parts[1]

                    if "IMPROVEMENTS:" in rest:
                        sections = rest.split("IMPROVEMENTS:")
                        optimized = sections[0]

                        if len(sections) > 1:
                            sub = sections[1]

                            if "BEST_PRACTICES:" in sub:
                                sub_parts = sub.split("BEST_PRACTICES:")
                                improvements = sub_parts[0]
                                if len(sub_parts) > 1:
                                    best = sub_parts[1]
                            else:
                                improvements = sub
                    else:
                        optimized = rest

        # ---------------- OUTPUT ---------------- #
        st.success("✅ Done")

        col1, col2 = st.columns(2)

        # LEFT
        with col1:
            if optimized.strip():
                st.markdown("### ⚡ Optimized Query")
                st.code(optimized.strip(), language="sql")

        # RIGHT
        with col2:
            if improvements.strip():
                st.markdown("### 🔧 Improvements")
                st.markdown(improvements.strip())

            if best.strip():
                st.markdown("### 📌 Best Practices")
                st.markdown(best.strip())

        # 👉 If not SQL → show full response
        if not optimized.strip():
            st.markdown(response)

# ---------------- HISTORY ---------------- #
st.markdown("### 🕘 Recent Queries")

history = get_history()

for q, r, t in history:
    with st.expander(f"🕒 {t}"):
        st.write("**You:**", q)
        st.write("**Bot:**", r)