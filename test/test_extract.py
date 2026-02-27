"""
Test script for sql_script_extractor.
Uses .env file for configuration.
"""
import os
import sys
from dotenv import load_dotenv

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.sql_script_extractor import extract_scripts, load_scripts_as_df, get_script

# Load environment variables from .env file
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.env'))

# Read paths from environment variables
SQL_FILE = os.getenv('SQL_FILE_PATH')
TABLE_LIST = os.getenv('TABLE_LIST_PATH')
OUTPUT_FILE = os.getenv('OUTPUT_JSON_PATH')
COLUMN_NAME = os.getenv('EXCEL_COLUMN_NAME')
SHEET_NAME = os.getenv('EXCEL_SHEET_NAME')

# Display current configuration
print("=" * 50)
print("Configuration (from .env)")
print("=" * 50)
print(f"SQL File:     {SQL_FILE}")
print(f"Table List:   {TABLE_LIST}")
print(f"Output File:  {OUTPUT_FILE}")
if TABLE_LIST and TABLE_LIST.endswith('.xlsx'):
    print(f"Column Name:  {COLUMN_NAME}")
    print(f"Sheet Name:   {SHEET_NAME}")

# Run extraction
print("\n" + "=" * 50)
print("Running SQL Script Extraction")
print("=" * 50)

result = extract_scripts(
    sql_path=SQL_FILE,
    table_list_path=TABLE_LIST,
    output_path=OUTPUT_FILE,
    column_name=COLUMN_NAME if TABLE_LIST and TABLE_LIST.endswith('.xlsx') else None,
    sheet_name=SHEET_NAME if TABLE_LIST and TABLE_LIST.endswith('.xlsx') else None
)

print("\n" + "=" * 50)
print("Testing Retrieval")
print("=" * 50)

# Load as DataFrame
df = load_scripts_as_df(OUTPUT_FILE)
print(f"\nMatched tables: {df.index.tolist()}")

# Test single lookup
print("\n--- Sample script for 'cfmast' ---")
script = get_script(OUTPUT_FILE, 'cfmast')
if script:
    print(script[:200] + "..." if len(script) > 200 else script)

print("\n" + "=" * 50)
print("Test Complete!")
print("=" * 50)
