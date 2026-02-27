# SQL View Script Extractor - Beginner's Guide

A step-by-step guide to extract CREATE VIEW scripts from SQL files and store them for easy retrieval.

---

## What This Tool Does

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   SQL File      │     │  Table List     │     │   JSON Output   │
│                 │     │  (.txt or .xlsx)│     │                 │
│ CREATE VIEW ... │  +  │ cfmast          │  =  │ {               │
│ CREATE VIEW ... │     │ lnmast          │     │   "cfmast": "..│
│ CREATE VIEW ... │     │ ...             │     │   "lnmast": "..│
│ ...             │     │                 │     │ }               │
└─────────────────┘     └─────────────────┘     └─────────────────┘
```

**Input:**
1. A `.sql` file containing multiple CREATE VIEW statements (separated by `;`)
2. A table list file - either:
   - **`.txt` file** (recommended) - one table name per line
   - **`.xlsx` file** - Excel with a column containing table names

**Output:**
- A JSON file with `{ "table_name": "full SQL script" }` for easy lookup later

---

## Prerequisites

Install required Python packages:

```bash
pip install pandas openpyxl python-dotenv
```

---

## Project Structure

```
sql_retriever_caller/
├── .env                        <-- Configuration (file paths)
├── .env.example                <-- Template for .env
├── retrieve_scripts.py         <-- Retrieve scripts from JSON → .sql
├── SQL_SCRIPT_EXTRACTOR_GUIDE.md
├── utils/
│   ├── __init__.py
│   └── sql_script_extractor.py <-- Core utility module
├── input/
│   └── tbl_list.txt            <-- Table list for retrieval
├── output/
│   ├── view_scripts.json       <-- Extracted scripts (generated)
│   └── retrieved_scripts.sql   <-- Retrieved scripts (generated)
└── test/
    ├── test_extract.py         <-- Test extraction script
    ├── sample_views.sql        <-- Sample SQL with 12 views
    └── table_list.txt          <-- Table list for testing
```

---

## Configuration (.env File)

All file paths are stored in `.env`:

```bash
# Input
SQL_FILE_PATH=test/sample_views.sql
TABLE_LIST_PATH=test/table_list.txt
EXCEL_COLUMN_NAME=Table_Name
EXCEL_SHEET_NAME=Sheet1

# Output
OUTPUT_JSON_PATH=output/view_scripts.json

# Retrieval
RETRIEVE_TABLE_LIST_PATH=input/tbl_list.txt
RETRIEVE_OUTPUT_SQL_PATH=output/retrieved_scripts.sql
```

---

## How to Use

### Step 1: Extract SQL Scripts into JSON

Run from the `sql_retriever_caller/` folder:

```bash
cd sql_retriever_caller
python test/test_extract.py
```

This reads the SQL file, matches tables from your list, and saves to `output/view_scripts.json`.

### Step 2: Retrieve Scripts from JSON

1. Edit `input/tbl_list.txt` with the tables you want:
   ```
   cfmast
   lnmast
   tcls_appdetails
   ```

2. Run the retrieval:
   ```bash
   python retrieve_scripts.py
   ```

3. Check `output/retrieved_scripts.sql` for the result.

---

## Table Name Extraction

The tool parses view names in this format:
```
CREATE VIEW <db>.<prefix>_eda_<system>_<table_name>_<suffix> AS
```

**Examples:**

| Full View Name | Table Name Extracted | Suffix |
|----------------|---------------------|--------|
| `db.prefix_eda_bwc_cfmast_d_rg` | `cfmast` | `_d_rg` |
| `db.prefix_eda_clr_tcls_appdetails_d` | `tcls_appdetails` | `_d` |
| `db.prefix_eda_kyc_customer_customer_link_m_my` | `customer_customer_link` | `_m_my` |

**Supported suffixes:** `_d`, `_m`, `_y`, `_d_my`, `_d_rg`, `_m_my`, `_m_rg`, `_y_my`, `_y_rg`

---

## Summary of Functions

| Function | Purpose | Returns |
|----------|---------|---------|
| `extract_scripts(sql_path, table_list_path, output_path, column_name, sheet_name)` | Extract scripts and save to JSON | Dict of `{table: script}` |
| `load_scripts_as_df(json_path)` | Load JSON into pandas DataFrame | DataFrame indexed by table_name |
| `get_script(json_path, table_name)` | Get single script by name | Script string or None |
