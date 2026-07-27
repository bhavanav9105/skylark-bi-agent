# Decision Log: Monday.com Business Intelligence Agent
**Candidate:** Skylark Drones Technical Assignment  
**Tech Stack:** Python, Streamlit, Monday.com GraphQL API v2, Google Gemini 3.6 Flash  

---

## 1. Key Assumptions Made

* **Data Storage & Query Model:** Assumed read-only access to Monday.com boards. Rather than syncing data into an external SQL database, board items are fetched dynamically via GraphQL and cached in-memory using Pandas DataFrames to ensure sub-second response times for executive queries.
* **Sector Classification & Grouping:** The input data contained overlapping sector names (e.g., "Renewables", "Solar", "Wind", "Oil & Gas"). Assumed an executive querying "Energy" expects a unified view; normalized these under a single `Energy` sector taxonomy during the data resilience pass.
* **Quarterly Metrics:** Defaulted to standard calendar quarters (Q1–Q4) based on `Created Date` and `Close Date` attributes unless specified otherwise by the user prompt.
* **Missing Value Treatments:** Zero values in monetary fields were preserved as `0.0` rather than dropped, allowing data quality caveats to explicitly inform leadership about masked or unrated deals.

---

## 2. Trade-offs Chosen & Why

| Choice | Selected Approach | Alternative Considered | Justification / Trade-off |
| :--- | :--- | :--- | :--- |
| **API Integration** | Direct GraphQL API v2 | Self-hosted MCP Server | **Zero Infrastructure Overhead:** Direct GraphQL integration allows instantaneous deployment on Streamlit Community Cloud without hosting separate MCP server containers. |
| **Data Engine** | In-Memory Pandas + Gemini Context | Text-to-SQL Pipeline | **Robustness over Complexity:** Eliminates SQL parsing errors or schema hallucination risks on messy CSV structures while providing immediate data normalization. |
| **Cache Strategy** | 5-Minute In-Memory TTL | Real-time API Call per Query | **Rate Limit Protection:** Prevents exceeding Monday.com API rate limits during rapid chat interactions while keeping pipeline metrics fresh. |

---

## 3. Interpretation of "Leadership Updates"

* **Core Philosophy:** Executives and founders do not need raw table dumps; they require strategic context, risk identification, and actionable insights.
* **Implementation Strategy:**
  1. **Cross-Board Correlation:** Synthesizes pipeline opportunities (Deals) against operational execution records (Work Orders) to evaluate account conversion history.
  2. **Automated Risk & Hygiene Alerts:** Highlights revenue concentration (e.g., single owner holding >50% of pipeline) and data gaps (e.g., zero-value deals).
  3. **One-Click Generation:** Provided a dedicated UI trigger (`📋 Generate Leadership Update`) that immediately renders a structured executive briefing.

---

## 4. What I Would Do Differently With More Time

1. **Monday.com Webhooks:** Replace TTL polling with real-time webhooks so data invalidates only when board items change.
2. **Dynamic Charting:** Embed interactive Altair/Plotly financial funnel charts directly within the chat stream.
3. **Automated Schema Mapping:** Build a drag-and-drop admin interface to map custom Monday.com board columns to standard BI parameters dynamically.