import pandas as pd
import sqlite3
import os
import re

def clean_data():
    os.makedirs('data', exist_ok=True)
    os.makedirs('python', exist_ok=True)
    
    # Load raw data
    campaigns = pd.read_csv('Dummy Data/Campaign_Raw.csv')
    sales = pd.read_csv('Dummy Data/Raw_Shopify_Sales.csv')
    
    report = []
    report.append("# Data Quality Report\n")
    report.append("## Issues Identified and Fixed\n")

    # 1. Duplicates
    camp_dupes = campaigns.duplicated().sum()
    sales_dupes = sales.duplicated().sum()
    campaigns = campaigns.drop_duplicates()
    sales = sales.drop_duplicates()
    report.append(f"### Duplicate Rows\n- **Campaigns**: Detected and removed {camp_dupes} exact duplicate rows.\n- **Sales**: Detected and removed {sales_dupes} exact duplicate rows.\n- *Strategy*: Exact duplicates were dropped using `pd.drop_duplicates()`.\n")

    # 2. Date Formatting
    campaigns['Date'] = pd.to_datetime(campaigns['Date'], errors='coerce')
    sales['Date'] = pd.to_datetime(sales['Date'], errors='coerce')
    sales['Transaction Timestamp'] = pd.to_datetime(sales['Transaction Timestamp'], errors='coerce')
    sales['Order Created At'] = pd.to_datetime(sales['Order Created At'], errors='coerce')
    report.append("### Date Formatting\n- **Campaigns**: Converted 'Date' to standard datetime format, coercing errors to NaT.\n- **Sales**: Converted 'Date', 'Transaction Timestamp', 'Order Created At' to standard datetime formats.\n")

    # 3. Missing Values Strategy
    # Fill numerical missing with 0, string missing with "Unknown"
    num_cols_camp = campaigns.select_dtypes(include=['float64', 'int64']).columns
    str_cols_camp = campaigns.select_dtypes(include=['object']).columns
    campaigns[num_cols_camp] = campaigns[num_cols_camp].fillna(0)
    campaigns[str_cols_camp] = campaigns[str_cols_camp].fillna("Unknown")

    num_cols_sales = sales.select_dtypes(include=['float64', 'int64']).columns
    str_cols_sales = sales.select_dtypes(include=['object']).columns
    sales[num_cols_sales] = sales[num_cols_sales].fillna(0)
    sales[str_cols_sales] = sales[str_cols_sales].fillna("Unknown")
    report.append("### Missing Values Handling\n- *Strategy*: Numerical columns were filled with `0` (e.g., missing spend/clicks assumed 0). Categorical/String columns were filled with `'Unknown'` to retain the record while marking the absence of data explicitly.\n")

    # 4. Outliers Handling
    # Outlier spend values
    q99 = campaigns['Amount Spent (INR)'].quantile(0.99)
    outliers_count = (campaigns['Amount Spent (INR)'] > q99).sum()
    report.append(f"### Outlier Spend Values\n- **Campaigns**: Detected {outliers_count} rows with 'Amount Spent (INR)' above the 99th percentile (>{q99:.2f}). These are retained for accurate totals but flagged for awareness.\n")

    # 5. String Normalisation
    if 'Data Source name' in campaigns.columns:
        campaigns['Data Source name'] = campaigns['Data Source name'].astype(str).str.title().str.strip()
    if 'Campaign Effective Status' in campaigns.columns:
        campaigns['Campaign Effective Status'] = campaigns['Campaign Effective Status'].astype(str).str.upper().str.strip()
    if 'Country Funnel' in campaigns.columns:
        campaigns['Country Funnel'] = campaigns['Country Funnel'].astype(str).str.title().str.strip()
    
    if 'Sales Channel' in sales.columns:
        sales['Sales Channel'] = sales['Sales Channel'].astype(str).str.title().str.strip()
        
    report.append("### String Normalisation\n- Platforms ('Data Source name'), 'Country Funnel', and 'Sales Channel' converted to Title Case and stripped of whitespace.\n- 'Campaign Effective Status' converted to UPPERCASE.\n")

    # 6. Recalculate Metrics
    # Ensure no division by zero
    campaigns['Calculated_CTR'] = (campaigns['Clicks (all)'] / campaigns['Impressions']).replace([float('inf'), -float('inf')], 0).fillna(0)
    campaigns['Calculated_CPC'] = (campaigns['Amount Spent (INR)'] / campaigns['Clicks (all)']).replace([float('inf'), -float('inf')], 0).fillna(0)
    campaigns['Calculated_CPM'] = (campaigns['Amount Spent (INR)'] / campaigns['Impressions'] * 1000).replace([float('inf'), -float('inf')], 0).fillna(0)
    campaigns['Calculated_ROAS'] = (campaigns['Purchases Conversion Value (INR)'] / campaigns['Amount Spent (INR)']).replace([float('inf'), -float('inf')], 0).fillna(0)
    
    report.append("### Metric Recalculation\n- Recalculated CTR (`Clicks / Impressions`), CPC (`Spend / Clicks`), CPM (`Spend / Impressions * 1000`), and ROAS (`Conversion Value / Spend`). Prevented division by zero and handled NaNs.\n")

    # Write Quality Report
    with open('python/data_quality_report.md', 'w') as f:
        f.write("\n".join(report))
        
    # Standardise column names for SQL
    campaigns.columns = [re.sub(r'[^a-zA-Z0-9]+', '_', c).strip('_').lower() for c in campaigns.columns]
    sales.columns = [re.sub(r'[^a-zA-Z0-9]+', '_', c).strip('_').lower() for c in sales.columns]

    # Load to SQLite
    conn = sqlite3.connect('data/cleaned_database.db')
    campaigns.to_sql('campaign_raw_cleaned', conn, if_exists='replace', index=False)
    sales.to_sql('sales_raw_cleaned', conn, if_exists='replace', index=False)
    conn.close()

if __name__ == '__main__':
    clean_data()
    print("Data cleaning completed. Database and report generated.")
