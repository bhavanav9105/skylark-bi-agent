import os
import json
import streamlit as st
import pandas as pd
from dotenv import load_dotenv
from google import genai
from google.genai.errors import APIError

from monday_client import MondayClient
from data_cleaner import clean_deals_data, clean_work_orders_data

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="Skylark Drones - BI Agent",
    page_icon="🛸",
    layout="wide"
)

st.title("🛸 Skylark Drones - Executive BI Agent")
st.caption("Powered by Monday.com GraphQL API & Gemini 3.6 Flash")

# ---------------------------------------------------------
# Data Loading and Caching
# ---------------------------------------------------------
@st.cache_data(ttl=300)  # Cache for 5 minutes
def load_and_clean_board_data():
    client = MondayClient()
    deals_id = os.getenv("DEALS_BOARD_ID")
    wo_id = os.getenv("WORK_ORDERS_BOARD_ID")
    
    if not deals_id or not wo_id:
        st.error("Please ensure DEALS_BOARD_ID and WORK_ORDERS_BOARD_ID are set in your .env file.")
        st.stop()
        
    raw_deals = client.fetch_board_items(deals_id)
    raw_wo = client.fetch_board_items(wo_id)
    
    deals_df, deals_caveats = clean_deals_data(raw_deals)
    wo_df, wo_caveats = clean_work_orders_data(raw_wo)
    
    all_caveats = deals_caveats + wo_caveats
    return deals_df, wo_df, all_caveats

# Load data
with st.spinner("Fetching and normalizing live data from Monday.com..."):
    try:
        deals_df, wo_df, data_caveats = load_and_clean_board_data()
    except Exception as e:
        st.error(f"Failed to connect to Monday.com: {e}")
        st.stop()

# ---------------------------------------------------------
# Sidebar Summary & Caveats
# ---------------------------------------------------------
with st.sidebar:
    st.header("📊 Board Data Overview")
    st.metric("Total Deals Loaded", len(deals_df))
    st.metric("Total Work Orders Loaded", len(wo_df))
    
    st.subheader("⚠️ Data Quality & Caveats")
    if data_caveats:
        for caveat in data_caveats:
            st.warning(caveat)
    else:
        st.success("All data fields normalized cleanly.")
        
    if st.button("🔄 Refresh Data"):
        st.cache_data.clear()
        st.rerun()

# ---------------------------------------------------------
# Gemini Agent Logic
# ---------------------------------------------------------
def query_bi_agent(user_prompt: str, is_leadership_update: bool = False) -> str:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return "Error: GEMINI_API_KEY is missing from environment variables."

    client = genai.Client(api_key=api_key)
    
    # Prepare concise JSON context from DataFrames
    deals_summary = deals_df.head(100).to_json(orient="records")
    wo_summary = wo_df.head(100).to_json(orient="records")
    
    system_instruction = f"""
    You are an executive Business Intelligence AI Agent for Skylark Drones, assisting founders and C-level executives.
    
    Data Context:
    1. Deals Data (Sales Pipeline): {deals_summary}
    2. Work Orders Data (Operations): {wo_summary}
    3. Active Data Quality Caveats: {json.dumps(data_caveats)}
    
    Rules for your response:
    - Always provide founder-level strategic context, key metrics, and insights (not raw unformatted tables).
    - Cross-analyze Deals and Work Orders when answering operational vs sales questions.
    - Explicitly state relevant data caveats or missing fields if they affect the metrics.
    - If a query is ambiguous, state your reasonable assumptions clearly.
    """

    if is_leadership_update:
        prompt = """
        Generate a high-level Leadership Update Executive Summary containing:
        1. 📈 Pipeline & Revenue Health (Active deals, key sectors)
        2. ⚙️ Operational Execution Metrics (Work orders status and execution speed)
        3. 🎯 Sectoral Performance Highlights
        4. ⚠️ Key Operational & Pipeline Risks / Bottlenecks
        5. 📝 Data Quality Caveats
        """
    else:
        prompt = user_prompt

    try:
        response = client.models.generate_content(
            model="gemini-3.6-flash",
            contents=f"{system_instruction}\n\nUser Question: {prompt}"
        )
        return response.text
    except APIError as e:
        return f"Gemini API Error: {e}"
    except Exception as e:
        return f"Unexpected Error: {e}"

# ---------------------------------------------------------
# Conversational UI
# ---------------------------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []

# Header actions
col1, col2 = st.columns([3, 1])
with col2:
    if st.button("📋 Generate Leadership Update"):
        with st.spinner("Synthesizing leadership summary..."):
            update_text = query_bi_agent("", is_leadership_update=True)
            st.session_state.messages.append({"role": "user", "content": "Generate Leadership Update"})
            st.session_state.messages.append({"role": "assistant", "content": update_text})

# Render conversation history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# User Chat Input
if user_input := st.chat_input("Ask a business question (e.g., 'How is our energy sector pipeline looking?')"):
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)
        
    with st.chat_message("assistant"):
        with st.spinner("Analyzing pipeline & operational metrics..."):
            reply = query_bi_agent(user_input)
            st.markdown(reply)
            st.session_state.messages.append({"role": "assistant", "content": reply})