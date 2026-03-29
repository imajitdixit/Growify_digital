# Data Quality Report

## Issues Identified and Fixed

### Duplicate Rows
- **Campaigns**: Detected and removed 310 exact duplicate rows.
- **Sales**: Detected and removed 21 exact duplicate rows.
- *Strategy*: Exact duplicates were dropped using `pd.drop_duplicates()`.

### Date Formatting
- **Campaigns**: Converted 'Date' to standard datetime format, coercing errors to NaT.
- **Sales**: Converted 'Date', 'Transaction Timestamp', 'Order Created At' to standard datetime formats.

### Missing Values Handling
- *Strategy*: Numerical columns were filled with `0` (e.g., missing spend/clicks assumed 0). Categorical/String columns were filled with `'Unknown'` to retain the record while marking the absence of data explicitly.

### Outlier Spend Values
- **Campaigns**: Detected 98 rows with 'Amount Spent (INR)' above the 99th percentile (>271967.85). These are retained for accurate totals but flagged for awareness.

### String Normalisation
- Platforms ('Data Source name'), 'Country Funnel', and 'Sales Channel' converted to Title Case and stripped of whitespace.
- 'Campaign Effective Status' converted to UPPERCASE.

### Metric Recalculation
- Recalculated CTR (`Clicks / Impressions`), CPC (`Spend / Clicks`), CPM (`Spend / Impressions * 1000`), and ROAS (`Conversion Value / Spend`). Prevented division by zero and handled NaNs.
