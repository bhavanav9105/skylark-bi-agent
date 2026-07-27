import pandas as pd
import numpy as np

def clean_deals_data(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """
    Cleans and normalizes Deals board data.
    """
    if df.empty:
        return df, ["Deals board returned no data."]
    
    cleaned_df = df.copy()
    caveats = []
    
    # 1. Standardize column names (snake_case)
    cleaned_df.columns = [c.strip().lower().replace(" ", "_").replace("/", "_") for c in cleaned_df.columns]
    
    # 2. Currency/Numeric Normalization (e.g., "$50,000" or "50000" -> float)
    value_cols = [c for c in cleaned_df.columns if any(k in c for k in ['amount', 'value', 'deal', 'revenue', 'size'])]
    for col in value_cols:
        cleaned_df[col] = (
            cleaned_df[col]
            .astype(str)
            .str.replace(r'[\$,]', '', regex=True)
            .str.strip()
        )
        cleaned_df[col] = pd.to_numeric(cleaned_df[col], errors='coerce').fillna(0.0)

    # 3. Date Normalization
    date_cols = [c for c in cleaned_df.columns if 'date' in c or 'created' in c or 'close' in c]
    for col in date_cols:
        cleaned_df[col] = pd.to_datetime(cleaned_df[col], errors='coerce')

    # 4. Sector Normalization
    sector_col = next((c for c in cleaned_df.columns if 'sector' in c or 'service' in c), None)
    if sector_col:
        cleaned_df[sector_col] = cleaned_df[sector_col].fillna("Unassigned").str.strip().str.title()
        # Group overlapping variants into unified industry sectors
        sector_mappings = {
            'Renewables': 'Energy',
            'Solar': 'Energy',
            'Wind': 'Energy',
            'Oil & Gas': 'Energy',
            'Oil And Gas': 'Energy',
            'Power': 'Energy'
        }
        cleaned_df['normalized_sector'] = cleaned_df[sector_col].replace(sector_mappings)
    
    # 5. Missing Data Caveats
    missing_stages = cleaned_df['stage'].isnull().sum() if 'stage' in cleaned_df.columns else 0
    if missing_stages > 0:
        caveats.append(f"Deals: {missing_stages} deals are missing stage information.")
        
    return cleaned_df, caveats


def clean_work_orders_data(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """
    Cleans and normalizes Work Orders board data.
    """
    if df.empty:
        return df, ["Work Orders board returned no data."]
        
    cleaned_df = df.copy()
    caveats = []
    
    # 1. Standardize column names
    cleaned_df.columns = [c.strip().lower().replace(" ", "_").replace("/", "_") for c in cleaned_df.columns]
    
    # 2. Date Normalization
    date_cols = [c for c in cleaned_df.columns if 'date' in c or 'created' in c or 'collection' in c]
    for col in date_cols:
        cleaned_df[col] = pd.to_datetime(cleaned_df[col], errors='coerce')
        
    # 3. Numeric Normalization
    numeric_cols = [c for c in cleaned_df.columns if any(k in c for k in ['cost', 'amount', 'value', 'price', 'quantity', 'hours'])]
    for col in numeric_cols:
        cleaned_df[col] = (
            cleaned_df[col]
            .astype(str)
            .str.replace(r'[\$,]', '', regex=True)
            .str.strip()
        )
        cleaned_df[col] = pd.to_numeric(cleaned_df[col], errors='coerce').fillna(0.0)
        
    # 4. Status Normalization
    status_cols = [c for c in cleaned_df.columns if 'status' in c or 'stage' in c]
    for col in status_cols:
        cleaned_df[col] = cleaned_df[col].fillna("Unknown").str.strip()

    # Data Quality Caveats
    missing_dates = cleaned_df['collection_date'].isnull().sum() if 'collection_date' in cleaned_df.columns else 0
    if missing_dates > 0:
        caveats.append(f"Work Orders: {missing_dates} work orders have missing collection dates.")

    return cleaned_df, caveats


if __name__ == "__main__":
    from monday_client import MondayClient
    import os

    client = MondayClient()
    deals_raw = client.fetch_board_items(os.getenv("DEALS_BOARD_ID"))
    wo_raw = client.fetch_board_items(os.getenv("WORK_ORDERS_BOARD_ID"))

    deals_clean, deals_caveats = clean_deals_data(deals_raw)
    wo_clean, wo_caveats = clean_work_orders_data(wo_raw)

    print(f"Cleaned Deals Shape: {deals_clean.shape}")
    print(f"Deals Data Caveats: {deals_caveats}")
    print(f"Cleaned Work Orders Shape: {wo_clean.shape}")
    print(f"Work Orders Data Caveats: {wo_caveats}")