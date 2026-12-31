import sqlite3
import duckdb
import json
import os

# Ensure the script runs in the correct directory
DB_DIR = os.path.dirname(os.path.abspath(__file__))

print("Creating FMCG Mock Databases...")

# =====================================================================
# 1. OPERATIONAL SQL DATABASE (SQLite)
# =====================================================================
sqlite_db_path = os.path.join(DB_DIR, "operational.db")
conn = sqlite3.connect(sqlite_db_path)
cursor = conn.cursor()

# Create Tables
cursor.executescript("""
DROP TABLE IF EXISTS item_catalog;
DROP TABLE IF EXISTS inventory_logistics;
DROP TABLE IF EXISTS suppliers;
DROP TABLE IF EXISTS employees;

CREATE TABLE item_catalog (
    sku TEXT PRIMARY KEY,
    product_name TEXT NOT NULL,
    category TEXT,
    unit_weight_kg REAL,
    shelf_life_days INTEGER,
    storage_requirements TEXT
);

CREATE TABLE inventory_logistics (
    location_id TEXT,
    sku TEXT,
    current_stock INTEGER,
    reorder_threshold INTEGER,
    last_restock_date TEXT,
    transit_status TEXT,
    PRIMARY KEY (location_id, sku)
);

CREATE TABLE suppliers (
    supplier_id TEXT PRIMARY KEY,
    supplier_name TEXT NOT NULL,
    compliance_tier INTEGER,
    defect_rate_percentage REAL,
    active_slas TEXT
);

CREATE TABLE employees (
    employee_id TEXT PRIMARY KEY,
    employee_name TEXT NOT NULL,
    department TEXT,
    role TEXT,
    clearance_level INTEGER
);
""")

# Seed Data
cursor.executescript("""
INSERT INTO item_catalog VALUES
    ('SKU-101', '500ml Bottled Water', 'Beverages', 0.52, 365, 'Ambient'),
    ('SKU-102', 'Organic Energy Drink', 'Beverages', 0.35, 180, 'Ambient'),
    ('SKU-103', 'Eco-Friendly Soap Pack', 'Personal Care', 0.25, 730, 'Ambient'),
    ('SKU-104', 'Premium Earl Grey Tea', 'Dry Grocery', 0.10, 500, 'Ambient'),
    ('SKU-105', 'Whole Dairy Milk 1L', 'Dairy', 1.05, 14, 'Cold Chain');

INSERT INTO inventory_logistics VALUES
    ('DC-NORTH', 'SKU-101', 14500, 5000, '2026-07-28', 'In Stock'),
    ('DC-SOUTH', 'SKU-101', 8200, 3000, '2026-07-25', 'In Stock'),
    ('DC-EAST',  'SKU-103', 1200, 4000, '2026-07-20', 'Low Stock Delay'),
    ('DC-WEST',  'SKU-105', 300, 1500, '2026-08-01', 'Restock In Transit');

INSERT INTO suppliers VALUES
    ('SUP-01', 'Alpha Packaging Solutions', 1, 0.8, 'Guaranteed 48hr turnaround'),
    ('SUP-02', 'Global Palm Oil Co.', 2, 4.2, 'Standard 14-day SLA'),
    ('SUP-03', 'EcoKraft Cartons', 1, 1.1, 'Tier-1 Certified Green SLA'),
    ('SUP-04', 'AgriWheat Suppliers', 3, 6.5, 'Standard SLA - 3 Misses reported');

INSERT INTO employees VALUES
    ('EMP-101', 'John Doe', 'Procurement', 'Procurement Analyst', 1),
    ('EMP-102', 'Jane Smith', 'Logistics', 'Operations Director', 3),
    ('EMP-103', 'Alex Vance', 'Executive', 'VP Operations', 5);
""")

conn.commit()
conn.close()
print(" Operational SQL DB created: operational.db")


# =====================================================================
# 2. MARKET RESEARCH & ANALYTICS DATABASE (DuckDB)
# =====================================================================
duck_db_path = os.path.join(DB_DIR, "analytics.duckdb")
duck_conn = duckdb.connect(duck_db_path)

duck_conn.execute("""
CREATE OR REPLACE TABLE historical_sales (
    transaction_id VARCHAR PRIMARY KEY,
    sku VARCHAR,
    sale_date DATE,
    region VARCHAR,
    units_sold INT,
    gross_revenue DECIMAL(10,2),
    cogs_per_unit DECIMAL(10,2)
);

CREATE OR REPLACE TABLE profit_and_loss (
    record_id VARCHAR PRIMARY KEY,
    fiscal_quarter VARCHAR,
    division VARCHAR,
    forecasted_budget DECIMAL(15,2),
    actual_spend DECIMAL(15,2),
    net_profit_margin DECIMAL(5,2)
);

CREATE OR REPLACE TABLE market_research (
    trend_id VARCHAR PRIMARY KEY,
    product_category VARCHAR,
    competitor_name VARCHAR,
    competitor_promotion VARCHAR,
    consumer_sentiment_score INT
);
""")

duck_conn.execute("""
INSERT INTO historical_sales VALUES
    ('TX-9001', 'SKU-101', '2026-06-15', 'Urban Supermarkets', 50000, 25000.00, 0.15),
    ('TX-9002', 'SKU-104', '2026-07-10', 'Urban Supermarkets', 12000, 36000.00, 1.20),
    ('TX-9003', 'SKU-102', '2026-07-18', 'Retail Chains', 22000, 44000.00, 0.80);

INSERT INTO profit_and_loss VALUES
    ('PL-2026-Q2-PC', '2026-Q2', 'Personal Care', 500000.00, 540000.00, 18.5),
    ('PL-2026-Q2-BEV', '2026-Q2', 'Beverages', 1200000.00, 1150000.00, 24.2),
    ('PL-2026-Q3-PC', '2026-Q3', 'Personal Care', 550000.00, 550000.00, 19.0);

INSERT INTO market_research VALUES
    ('TR-01', 'Personal Care', 'CleanSoap Ltd', 'Buy-One-Get-One-Free', 82),
    ('TR-02', 'Beverages', 'HydrateMax', '10% Price Reduction', 75);
""")

duck_conn.close()
print(" Analytics DuckDB created: analytics.duckdb")


# =====================================================================
# 3. POLICY & DOCUMENT DATABASE (JSON Mock Vector Store)
# =====================================================================
policy_data = [
    {
        "doc_id": "POL-ESG-001",
        "title": "Corporate Environmental & ESG Policy",
        "document_type": "Corporate Policy",
        "clearance_level_required": 1,
        "content": "All active packaging vendors must hold Tier-1 sustainability certifications. Suppliers failing to meet ESG criteria for two consecutive quarters will be flagged for contract termination."
    },
    {
        "doc_id": "POL-QUAL-002",
        "title": "Food Product Safety and Raw Material SLA",
        "document_type": "Food Safety Regulation",
        "clearance_level_required": 2,
        "content": "Strict cold-chain logistics must be maintained for dairy items (SKU-105). Any transit temperature fluctuation exceeding 4 degrees Celsius invalidates the shipment."
    },
    {
        "doc_id": "POL-PROC-003",
        "title": "Procurement SLA and Vendor Penalty Clause",
        "document_type": "Procurement Policy",
        "clearance_level_required": 1,
        "content": "Suppliers missing delivery SLAs three or more times within a 30-day window are subjected to an automatic 15% billing penalty and temporary suspension."
    }
]

policy_json_path = os.path.join(DB_DIR, "policy_vector_db.json")
with open(policy_json_path, "w") as f:
    json.dump(policy_data, f, indent=4)

print(" Policy Vector Store created: policy_vector_db.json")
print("\nAll mock databases successfully generated!")