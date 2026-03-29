# Growify AI Insight Tool

This tool is a Streamlit application that answers natural language questions about campaign and sales performance by dynamically querying the SQLite database using an LLM (OpenAI API).

## Setup Steps
1. Ensure you have Python installed.
2. Install the required dependencies:
   ```bash
   pip install streamlit pandas openai
   ```
3. Navigate to the `ai_tool` directory and run the app:
   ```bash
   streamlit run app.py
   ```
4. Enter your OpenAI API Key in the sidebar when prompted.

## Design Decisions
- **LLM Choice:** Used the standard `openai` python package for maximum flexibility (defaults to OpenAI `gpt-3.5-turbo` for fast and reliable SQL generation).
- **SQL Pipeline:** The LLM does not receive the raw CSV data to avoid context token limits and privacy issues. Instead, it generates a SQLite query based on a provided schema subset (`vw_campaign_performance` and `fact_sales`).
- **Query Execution:** The Python app executes the LLM-generated SQL against the single source of truth: `data/cleaned_database.db`.
- **Insight Generation:** The result set of the SQL query is parsed into a string and passed back to the LLM to generate a plain-English conversational insight summarizing the data block.
- **Bonus Feature (Memory):** Implemented a conversation history log inside Streamlit session state to keep track of past questions and insights.

## 10 Example Questions
1. Which campaign had the worst CPC in March?
2. Summarise UK region performance across all campaigns.
3. What is the total spend and total conversions for Brand A?
4. Which platform has the highest ROAS?
5. Show me the top 5 campaigns by total purchases.
6. What was the total CTR across all campaigns?
7. How many organic orders were placed through the Online Store sales channel?
8. Compare the total amoount spent between Google Ads and Facebook Ads.
9. Filter the campaigns that have a conversion value greater than 0 in India.
10. Which campaign achieved the highest CPC but the lowest number of impressions?
