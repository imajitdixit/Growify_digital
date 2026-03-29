import streamlit as st
import sqlite3
import pandas as pd
import os
import re

# We use the openai package which could point to OpenAI, or compatible APIs (like Local LLMs)
from openai import OpenAI

st.set_page_config(page_title="Growify AI Insight Tool", layout="wide")
st.title("💡 Growify AI Insight Tool")
st.markdown("Ask marketing performance questions in plain English, and the AI will find the answer from the SQL database.")

api_key = st.sidebar.text_input("Enter OpenAI API Key", type="password")
db_path = os.path.join(os.path.dirname(__file__), "..", "data", "cleaned_database.db")

# Initialize session state for memory
if "history" not in st.session_state:
    st.session_state.history = []

def get_schema():
    conn = sqlite3.connect(db_path)
    schema = ""
    # We mainly expose vw_campaign_performance to the LLM for simplicity
    schema += "Table: vw_campaign_performance (A denormalized view of campaign performance and sales)\n"
    schema += "Columns: full_date, year, month, campaign_name, platform, region, amount_spent, clicks, impressions, conversions, conversion_value, cpc, ctr\n\n"
    
    schema += "Table: fact_sales\n"
    schema += "Columns: order_id, date_key, campaign_id, sales_channel, gross_sales, net_sales, total_sales, orders, returns\n\n"
    conn.close()
    return schema

def generate_sql(question, schema):
    client = OpenAI(api_key=api_key)
    prompt = f"""You are a SQLite SQL expert. Given the following database schema:
{schema}

Write a SQL query to answer the user's question. 
Rules:
- Output ONLY the valid SQLite SQL query, with no markdown formatting, no backticks, and no explanations.
- Prefer using the `vw_campaign_performance` view for campaign-related questions.
- For date filtering, use the `full_date` column in the view.
- E.g. "Which campaign had the worst CPC in March?" -> SELECT campaign_name, cpc FROM vw_campaign_performance WHERE month = 3 ORDER BY cpc DESC LIMIT 1;
- Assume year 2024 if not specified, or just look across all data.

Question: {question}"""
    
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}],
        temperature=0
    )
    sql = response.choices[0].message.content.strip()
    return re.sub(r"^```sql|```$", "", sql).strip()

def run_query(sql):
    try:
        conn = sqlite3.connect(db_path)
        df = pd.read_sql_query(sql, conn)
        conn.close()
        return df, None
    except Exception as e:
        return None, str(e)

def generate_insight(question, sql, df):
    client = OpenAI(api_key=api_key)
    data_str = df.to_string(index=False)
    
    prompt = f"""You are a Data Analyst at Growify.
The user asked: "{question}"
To answer this, a SQL query was executed: `{sql}`
The resulting data is:
{data_str}

Please provide a concise, natural language answer summarizing the insight based strictly on the data above. Do not describe the SQL query, just answer the question in plain English.
"""
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3
    )
    return response.choices[0].message.content.strip()

question = st.text_input("What would you like to know about your campaign performance?", placeholder="e.g. Summarise UK region performance")

if st.button("Generate Insight"):
    if not api_key:
        st.error("Please enter your API Key in the sidebar.")
    elif not os.path.exists(db_path):
        st.error(f"Database not found at {db_path}. Please run data_cleaning.py first.")
    else:
        with st.spinner("Translating question to SQL..."):
            schema = get_schema()
            sql_query = generate_sql(question, schema)
            
            st.info(f"**Generated SQL Query:**\n```sql\n{sql_query}\n```")
            
        with st.spinner("Executing query..."):
            df, err = run_query(sql_query)
            
            if err:
                st.error(f"SQL Error: {err}")
            elif df is None or df.empty:
                st.warning("The query returned no results.")
            else:
                st.dataframe(df)
                
                with st.spinner("Generating insight..."):
                    insight = generate_insight(question, sql_query, df)
                    st.success(f"**Insight:** {insight}")
                    
                    st.session_state.history.append({"question": question, "sql": sql_query, "insight": insight})

if st.session_state.history:
    st.subheader("Conversation History")
    for item in reversed(st.session_state.history):
         st.markdown(f"**Q: {item['question']}**\n> *{item['insight']}*")
