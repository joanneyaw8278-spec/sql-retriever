"""
Retrieve SQL scripts from view_scripts.json by table list.
Reads table names from input/tbl_list.txt and outputs to .sql file.
"""
import os
import json
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configuration (from .env)
TABLE_LIST_PATH = os.getenv('RETRIEVE_TABLE_LIST_PATH', 'input/tbl_list.txt')
JSON_PATH = os.getenv('OUTPUT_JSON_PATH', 'output/view_scripts.json')
OUTPUT_SQL_PATH = os.getenv('RETRIEVE_OUTPUT_SQL_PATH', 'output/retrieved_scripts.sql')


def load_table_list(txt_path: str) -> list:
    """Load table names from text file (one per line)."""
    content = Path(txt_path).read_text(encoding='utf-8')
    tables = []
    for line in content.splitlines():
        line = line.strip()
        if line and not line.startswith('#'):
            tables.append(line.lower())
    return tables


def load_scripts(json_path: str) -> dict:
    """Load scripts from JSON file."""
    with open(json_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def retrieve_scripts(table_list: list, scripts: dict) -> tuple:
    """Retrieve scripts for the given table list."""
    result = {}
    not_found = []

    for table in table_list:
        if table in scripts:
            result[table] = scripts[table]
        else:
            not_found.append(table)

    return result, not_found


def write_sql_file(result: dict, output_path: str):
    """Write retrieved scripts to a .sql file."""
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("-- Retrieved SQL Scripts\n")
        f.write(f"-- Generated from: {JSON_PATH}\n")
        f.write(f"-- Table list: {TABLE_LIST_PATH}\n")
        f.write(f"-- Total scripts: {len(result)}\n")
        f.write("\n")

        for table_name, script in result.items():
            f.write(f"-- ========== {table_name.upper()} ==========\n")
            f.write(script)
            f.write("\n\n")


def main():
    print("=" * 60)
    print("SQL Script Retrieval")
    print("=" * 60)
    print(f"Table list:   {TABLE_LIST_PATH}")
    print(f"Scripts from: {JSON_PATH}")
    print(f"Output to:    {OUTPUT_SQL_PATH}")
    print()

    # Load data
    table_list = load_table_list(TABLE_LIST_PATH)
    scripts = load_scripts(JSON_PATH)

    print(f"Tables requested: {len(table_list)}")
    print(f"Tables in JSON:   {len(scripts)}")
    print()

    # Retrieve matching scripts
    result, not_found = retrieve_scripts(table_list, scripts)

    # Display results
    print("=" * 60)
    print(f"Retrieved: {len(result)} scripts")

    # Show not found tables
    if not_found:
        print()
        print(f"Table not found list: {', '.join(not_found)}")

    print("=" * 60)

    # Write to SQL file
    if result:
        write_sql_file(result, OUTPUT_SQL_PATH)
        print(f"\nScripts saved to: {OUTPUT_SQL_PATH}")

    # Display retrieved scripts
    for table_name, script in result.items():
        print(f"\n{'─' * 60}")
        print(f"TABLE: {table_name}")
        print(f"{'─' * 60}")
        print(script)

    print(f"\n{'=' * 60}")
    print("Retrieval Complete!")
    print("=" * 60)

    return result, not_found


if __name__ == '__main__':
    main()
