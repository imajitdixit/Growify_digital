-- ==========================================
-- TASK 3: SQL Schema & Queries
-- ==========================================

-- 1. Date Dimension Table
-- A separate date dimension table as requested.
CREATE TABLE IF NOT EXISTS dim_date (
    date_key TEXT PRIMARY KEY,
    full_date DATE,
    year INTEGER,
    quarter INTEGER,
    month INTEGER,
    week_of_year INTEGER
);

-- Populate the date dimension from the existing dates in sales and campaigns.
INSERT OR IGNORE INTO dim_date (date_key, full_date, year, quarter, month, week_of_year)
SELECT 
    strftime('%Y-%m-%d', date) as date_key,
    date as full_date,
    CAST(strftime('%Y', date) AS INTEGER) as year,
    CAST((strftime('%m', date) + 2) / 3 AS INTEGER) as quarter,
    CAST(strftime('%m', date) AS INTEGER) as month,
    CAST(strftime('%W', date) AS INTEGER) as week_of_year
FROM campaign_raw_cleaned
WHERE date IS NOT NULL
UNION
SELECT 
    strftime('%Y-%m-%d', date) as date_key,
    date as full_date,
    CAST(strftime('%Y', date) AS INTEGER) as year,
    CAST((strftime('%m', date) + 2) / 3 AS INTEGER) as quarter,
    CAST(strftime('%m', date) AS INTEGER) as month,
    CAST(strftime('%W', date) AS INTEGER) as week_of_year
FROM sales_raw_cleaned
WHERE date IS NOT NULL;

-- 2. Campaign Dimension Table
-- Used as a dimension table in our star schema model.
CREATE TABLE IF NOT EXISTS dim_campaign (
    campaign_id TEXT PRIMARY KEY,
    campaign_name TEXT,
    platform TEXT,
    status TEXT,
    country_funnel TEXT,
    geo_location_segment TEXT
);

INSERT OR IGNORE INTO dim_campaign (campaign_id, campaign_name, platform, status, country_funnel, geo_location_segment)
SELECT DISTINCT 
    campaign_name,
    campaign_name,
    data_source_name,
    campaign_effective_status,
    country_funnel,
    geo_location_segment
FROM campaign_raw_cleaned
WHERE campaign_name != 'Unknown';

-- 3. Sales Fact Table
-- Fact table as requested, linking to dim_campaign and dim_date.
CREATE TABLE IF NOT EXISTS fact_sales (
    order_id TEXT PRIMARY KEY,
    date_key TEXT,
    campaign_id TEXT,
    sales_channel TEXT,
    gross_sales REAL,
    net_sales REAL,
    total_sales REAL,
    orders INTEGER,
    returns REAL,
    FOREIGN KEY(date_key) REFERENCES dim_date(date_key),
    FOREIGN KEY(campaign_id) REFERENCES dim_campaign(campaign_id)
);

INSERT OR IGNORE INTO fact_sales
SELECT 
    order_id,
    strftime('%Y-%m-%d', date) as date_key,
    NULL as campaign_id,
    sales_channel,
    gross_sales_inr,
    net_sales_inr,
    total_sales_inr,
    orders,
    returns_inr
FROM sales_raw_cleaned
WHERE order_id IS NOT NULL;

-- 4. Campaign Performance Fact Table
-- Holds facts associated with each campaign
CREATE TABLE IF NOT EXISTS fact_campaign (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date_key TEXT,
    campaign_id TEXT,
    amount_spent REAL,
    clicks INTEGER,
    impressions INTEGER,
    purchases INTEGER,
    conversion_value REAL,
    FOREIGN KEY(date_key) REFERENCES dim_date(date_key),
    FOREIGN KEY(campaign_id) REFERENCES dim_campaign(campaign_id)
);

INSERT INTO fact_campaign (date_key, campaign_id, amount_spent, clicks, impressions, purchases, conversion_value)
SELECT 
    strftime('%Y-%m-%d', date),
    campaign_name,
    amount_spent_inr,
    clicks_all,
    impressions,
    purchases,
    purchases_conversion_value_inr
FROM campaign_raw_cleaned;

-- ==========================================
-- INDEXES
-- ==========================================
CREATE INDEX IF NOT EXISTS idx_dim_date_month ON dim_date(month, year);
CREATE INDEX IF NOT EXISTS idx_dim_camp_platform ON dim_campaign(platform);
CREATE INDEX IF NOT EXISTS idx_dim_camp_country ON dim_campaign(country_funnel);
CREATE INDEX IF NOT EXISTS idx_fact_camp_date ON fact_campaign(date_key);
CREATE INDEX IF NOT EXISTS idx_fact_sales_date ON fact_sales(date_key);

-- ==========================================
-- QUERIES
-- ==========================================

-- QUERY 1: FOR POWER BI
-- Aggregated performance by platform, channel, region, and month.
/*
SELECT 
    d.year,
    d.month,
    c.platform,
    d.week_of_year,
    c.country_funnel as region,
    SUM(fc.amount_spent) as total_spend,
    SUM(fc.clicks) as total_clicks,
    SUM(fc.purchases) as total_conversions,
    SUM(fc.conversion_value) as total_revenue
FROM fact_campaign fc
JOIN dim_date d ON fc.date_key = d.date_key
JOIN dim_campaign c ON fc.campaign_id = c.campaign_id
GROUP BY d.year, d.month, d.week_of_year, c.platform, c.country_funnel;
*/

-- QUERY 2: FOR AI TOOL
-- View providing a denormalized structure that the AI tool can easily filter:
CREATE VIEW IF NOT EXISTS vw_campaign_performance AS
SELECT 
    d.full_date,
    d.year,
    d.month,
    c.campaign_name,
    c.platform,
    c.country_funnel as region,
    fc.amount_spent,
    fc.clicks,
    fc.impressions,
    fc.purchases as conversions,
    fc.conversion_value,
    CASE WHEN fc.clicks > 0 THEN fc.amount_spent / fc.clicks ELSE 0 END AS cpc,
    CASE WHEN fc.impressions > 0 THEN CAST(fc.clicks AS FLOAT) / fc.impressions ELSE 0 END AS ctr
FROM fact_campaign fc
JOIN dim_date d ON fc.date_key = d.date_key
JOIN dim_campaign c ON fc.campaign_id = c.campaign_id;
