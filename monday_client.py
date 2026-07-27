import os
import requests
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

class MondayClient:
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("MONDAY_API_KEY")
        if not self.api_key:
            raise ValueError("Missing MONDAY_API_KEY in environment or .env file.")
        
        self.api_url = "https://api.monday.com/v2"
        self.headers = {
            "Authorization": self.api_key,
            "Content-Type": "application/json",
            "API-Version": "2023-10"
        }

    def fetch_board_items(self, board_id: str) -> pd.DataFrame:
        """
        Dynamically fetches all items and column values from a monday.com board
        and converts them into a clean Pandas DataFrame.
        """
        query = """
        query ($board_id: [ID!]) {
          boards(ids: $board_id) {
            name
            items_page(limit: 500) {
              items {
                id
                name
                column_values {
                  column {
                    title
                  }
                  text
                }
              }
            }
          }
        }
        """
        
        variables = {"board_id": [str(board_id)]}
        
        response = requests.post(
            self.api_url,
            json={"query": query, "variables": variables},
            headers=self.headers
        )
        
        if response.status_code != 200:
            raise Exception(f"GraphQL request failed with status code {response.status_code}: {response.text}")
            
        res_json = response.json()
        
        if "errors" in res_json:
            raise Exception(f"Monday API Error: {res_json['errors']}")
            
        boards = res_json.get("data", {}).get("boards", [])
        if not boards:
            raise ValueError(f"No board found with ID: {board_id}")
            
        items = boards[0].get("items_page", {}).get("items", [])
        
        rows = []
        for item in items:
            row_data = {
                "Item_ID": item.get("id"),
                "Item_Name": item.get("name")
            }
            for col_val in item.get("column_values", []):
                col_title = col_val.get("column", {}).get("title")
                val_text = col_val.get("text")
                if col_title:
                    row_data[col_title] = val_text
            rows.append(row_data)
            
        return pd.DataFrame(rows)

# Quick verification block
if __name__ == "__main__":
    deals_id = os.getenv("DEALS_BOARD_ID")
    work_orders_id = os.getenv("WORK_ORDERS_BOARD_ID")
    
    client = MondayClient()
    
    if deals_id:
        print(f"Fetching Deals Board ({deals_id})...")
        deals_df = client.fetch_board_items(deals_id)
        print("Deals Preview:")
        print(deals_df.head(2))
        print("-" * 40)
        
    if work_orders_id:
        print(f"Fetching Work Orders Board ({work_orders_id})...")
        wo_df = client.fetch_board_items(work_orders_id)
        print("Work Orders Preview:")
        print(wo_df.head(2))