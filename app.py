import streamlit as st
import os
from dotenv import load_dotenv
from langchain_openrouter import ChatOpenRouter

# ---------------- LOAD ENV ---------------- #
load_dotenv()

api_key = os.getenv("OPENROUTER_API_KEY")
os.environ["OPENROUTER_API_KEY"] = api_key

# ---------------- MODEL ---------------- #
model = ChatOpenRouter(
    model="nvidia/nemotron-3-super-120b-a12b:free",
    temperature=0
)

# ---------------- FUNCTION ---------------- #
def optimize_sql(user_input):
    prompt = f"""
You are a Snowflake SQL expert.

Strict rules:
- ALWAYS fully optimize the query
- NEVER keep functions on columns in WHERE
- ALWAYS remove subqueries using JOIN
- NEVER use SELECT *
- Convert date filters into ranges

OUTPUT FORMAT (STRICT):

OPTIMIZED_QUERY:
<write fully optimized SQL query>

IMPROVEMENTS:
- Write 3 to 5 clear improvements explaining what was fixed
- Each point must be meaningful and specific

BEST_PRACTICES:
- Write 3 to 5 Snowflake best practices
- Keep them practical and performance-focused

IMPORTANT:
- DO NOT write the word "points"
- DO NOT leave any section empty
- ALWAYS generate real content

Query:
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
user_input = st.text_area("📝 Enter your SQL query below:", height=200)

# ---------------- BUTTON ---------------- #
if st.button("🚀 Optimize Query"):

    if not user_input.strip():
        st.warning("⚠️ Please enter a SQL query")
    else:
        with st.spinner("Analyzing and optimizing your query..."):

            response = optimize_sql(user_input)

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

        st.success("✅ Optimization Complete")

        col1, col2 = st.columns(2)

        # LEFT SIDE
        with col1:
            if optimized.strip():
                st.markdown("### ⚡ Optimized Query")
                st.code(optimized.strip(), language="sql")

        # RIGHT SIDE
        with col2:
            if improvements.strip():
                st.markdown("### 🔧 Improvements")
                st.markdown(improvements.strip())

            if best.strip():
                st.markdown("### ❄️ Snowflake Best Practices")
                st.markdown(best.strip())

        # FALLBACK
        if not optimized.strip():
            st.markdown(response)