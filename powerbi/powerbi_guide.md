# Power BI Setup & DAX Guide

This guide provides the necessary steps to connect Power BI to the SQLite database and the exact DAX formulas needed to build the 3-page report.

## 1. Connecting Power BI to SQLite
Since Power BI runs on Windows, connecting to a local SQLite file requires an ODBC driver.
1. Download and install the **SQLite ODBC Driver** from [here](http://www.ch-werner.de/sqliteodbc/).
2. In Windows, open **ODBC Data Sources (64-bit)** and add a new System DSN using the SQLite3 ODBC Driver. Point it to the `data/cleaned_database.db` file.
3. In Power BI Desktop, click **Get Data** > **More...** > **ODBC**.
4. Select the DSN you just created.
5. In the Navigator, select the following tables and click **Load**:
   - `dim_date`
   - `dim_campaign`
   - `fact_sales`
   - `fact_campaign`

## 2. Data Modeling
Go to the **Model View** in Power BI and establish the following relationships:
- `dim_campaign` (1) to `fact_campaign` (*) via `campaign_id`
- `dim_campaign` (1) to `fact_sales` (*) via `campaign_id` *(Note: Some sales might not correspond to a specific campaign)*
- `dim_date` (1) to `fact_campaign` (*) via `date_key`
- `dim_date` (1) to `fact_sales` (*) via `date_key`

Ensure the relationships are set to **Active** and have a Single cross-filter direction.

## 3. DAX Measures
Create a new table (e.g., `_Measures`) to hold these calculated measures.

### Total Spend
```dax
Total Spend = SUM(fact_campaign[amount_spent])
```

### Total Sales
```dax
Total Sales = SUM(fact_sales[total_sales])
```

### Total Conversions
```dax
Total Conversions = SUM(fact_campaign[purchases])
```

### CTR %
```dax
CTR % = DIVIDE(SUM(fact_campaign[clicks]), SUM(fact_campaign[impressions]), 0)
```
*(Format as Percentage)*

### CPC
```dax
CPC = DIVIDE([Total Spend], SUM(fact_campaign[clicks]), 0)
```
*(Format as Currency)*

### ROAS (Return on Ad Spend)
```dax
ROAS = DIVIDE(SUM(fact_campaign[conversion_value]), [Total Spend], 0)
```
*(Format as Decimal or Currency depending on preference)*

### ROI (Return on Investment)
```dax
ROI = DIVIDE([Total Sales] - [Total Spend], [Total Spend], 0)
```
*(Format as Percentage)*

### MoM Spend Change
Depending on how the date dimension is configured. Using Time Intelligence, assuming `dim_date[full_date]` is marked as a Date Table:
```dax
MoM Spend Change = 
VAR CurrentSpend = [Total Spend]
VAR PreviousSpend = CALCULATE([Total Spend], PREVIOUSMONTH(dim_date[full_date]))
RETURN DIVIDE(CurrentSpend - PreviousSpend, PreviousSpend, 0)
```
*(Format as Percentage)*

---

### Dashboard Pages Guidelines

**Page 1 — Executive summary**
- **KPI Cards:** Total Spend, Total Sales, ROAS, CTR %, MoM Spend Change.
- **Line Chart (Spend vs Conversions Trend):** Axis = `dim_date[full_date]`, Values = `Total Spend` & `Total Conversions`.
- **Top 5 Campaigns Table:** Campaign Name from `dim_campaign`, sorting by `Total Conversions` or `ROAS` descending.

**Page 2 — Channel breakdown**
- **Bar Chart:** Performance (`Total Spend` & `ROAS`) by `platform`.
- **Donut Chart:** Spend Mix by `platform`.
- **Matrix:** Region (`country_funnel`) -> Platform with values `Total Spend`, `Total Sales`, and `ROAS`.

**Page 3 — Audience insights**
- **Scatter Chart:** X-Axis = `Total Spend`, Y-Axis = `Total Conversions`, Details = `campaign_name`.
- **Table / Bar Chart:** Conversion rate (or ROAS) by `geo_location_segment`.

**Filters:**
- Add a cross-page slicer for **Date** (from `dim_date[full_date]`) and **Brand Name** (`platform` or `campaign_name`).
- Make sure interactions are enabled across pages.
