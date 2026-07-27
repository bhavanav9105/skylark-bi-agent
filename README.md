# Skylark Drones - Executive BI Agent

An AI-powered Business Intelligence Agent built for Skylark Drones executives and founders. This application connects dynamically to **Monday.com** boards (Deals Pipeline and Operational Work Orders), cleans and normalizes messy real-world data, and provides founder-level insights, cross-board synthesis, and automated leadership summaries via a conversational interface.

---

## 🌟 Key Features

* **Dynamic Monday.com Integration:** Queries live data across Deals and Work Orders boards using Monday's GraphQL API v2 (no hardcoded CSVs).
* **Data Resilience & Normalization:**
  * Handles messy currency formats (`$50,000` $\rightarrow$ `50000.0`).
  * Unifies sector taxonomy (e.g., standardizing *Solar*, *Wind*, and *Renewables* under *Energy*).
  * Automatically flags missing data points (such as incomplete dates or unrated deal values) and communicates caveats to leadership.
* **Conversational Executive Interface:** Ask natural-language questions about pipeline health, sector performance, operational bottlenecks, or account conversion.
* **One-Click Leadership Update:** Instantly synthesizes cross-board metrics into a high-level executive briefing with risks, top accounts, and strategic recommendations.

---

## 🛠️ Tech Stack

* **Frontend / UI:** Streamlit
* **AI Model Engine:** Google Gemini API (`gemini-3.6-flash`)
* **API Integration:** Monday.com GraphQL API v2
* **Data Processing:** Python, Pandas, NumPy

---

## 🚀 Quick Start & Local Setup

### Prerequisites

* Python 3.9+
* A Monday.com Personal Access Token ([How to get your API Token](https://developer.monday.com/api-reference/docs/authentication))
* A Google Gemini API Key ([Get a key on Google AI Studio](https://aistudio.google.com/))

### 1. Repository Setup

Clone or download the project files into your local directory:

```bash
cd skylark_project

2. Install Dependencies
Install the required packages using pip:

Bash
pip install streamlit google-genai requests pandas numpy python-dotenv
3. Environment Configuration
Create a .env file in the root directory:

Code snippet
GEMINI_API_KEY=your_gemini_api_key_here
MONDAY_API_KEY=your_monday_api_token_here
DEALS_BOARD_ID=your_deals_board_id
WORK_ORDERS_BOARD_ID=your_work_orders_board_id
Note: Find your DEALS_BOARD_ID and WORK_ORDERS_BOARD_ID directly from the URLs of your respective Monday.com boards (e.g., monday.com/boards/1234567890).

4. Running the Application
Launch the Streamlit app using:

Bash
streamlit run app.py
The application will launch automatically in your default browser at http://localhost:8501.

📁 Monday.com Board Configuration
Download the two raw dataset CSVs (Deal Funnel and Work Order Tracker).

Import both CSVs into Monday.com as separate boards:

Board 1: Deals Pipeline

Board 2: Work Orders

Ensure default column mappings (Item Name, Stage, Sector, Deal Value, Created Date, Collection Date, etc.) are intact.

📂 Project Architecture
Plaintext
├── app.py              # Main Streamlit UI & Gemini AI agent logic
├── monday_client.py    # Monday.com GraphQL API client & item fetching
├── data_cleaner.py     # Data resilience, date/currency normalization & caveats engine
├── DECISION_LOG.md     # Architectural trade-offs, assumptions & leadership report design
├── .env                # Local secrets (API keys & Board IDs)
└── README.md           # Documentation & setup instructions
📋 Sample Test Queries
Try entering these prompts into the agent interface:

"How is our energy sector pipeline looking this quarter?"

"Are there any operational bottlenecks in our work orders matching our top deals?"

"Which sales owner holds the highest risk/concentration of active revenue?"

"What data caveats should leadership be aware of when reviewing this quarter's numbers?"


<ElicitationsGroup message="What would you like to do next?">
<Elicitation label="Draft a template .env.example file" query="Draft a template .env.example file" query_intent="CLICKABLE_SUGGESTION" />
<Elicitation label="Generate submission checklist for project zip" query="Generate submission checklist for project zip" query_intent="CLICKABLE_SUGGESTION" />
<Elicitation label="Review final file directory structure" query="Review final file directory structure" query_intent="CLICKABLE_SUGGESTION" />
</ElicitationsGroup>
