"""
Utility to extract SQL view scripts by table name lookup.

This module parses a SQL file containing CREATE VIEW statements with the format:
    CREATE VIEW <dbnm>.<prefix>_eda_<system>_<table_name>_<suffix> AS ...

It extracts the table name (e.g., 'cfmast' from 'db.prefix_eda_bwc_cfmast_d_rg'),
matches against a list of table names from a .txt or .xlsx file, and stores results in JSON.

Supported suffixes: _d, _m, _y, _d_my, _d_rg, _m_my, _m_rg, _y_my, _y_rg

Usage:
    from utils.sql_script_extractor import extract_scripts, load_scripts_as_df

    # Extract and save (using .txt file - one table name per line)
    extract_scripts(
        sql_path='path/to/views.sql',
        table_list_path='path/to/tables.txt',
        output_path='output/view_scripts.json'
    )

    # Or using Excel file
    extract_scripts(
        sql_path='path/to/views.sql',
        table_list_path='path/to/tables.xlsx',
        output_path='output/view_scripts.json',
        column_name='Table_Name'  # Required for Excel
    )

    # Later retrieval
    df = load_scripts_as_df('output/view_scripts.json')
    script = df.loc['cfmast', 'script']
"""
import re
import json
import pandas as pd
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Known table suffixes (ordered by length descending to match longest first)
TABLE_SUFFIXES = [
    "_d_my", "_d_rg", "_m_my", "_m_rg", "_y_my", "_y_rg",  # 5 chars
    "_d", "_m", "_y"  # 2 chars
]


def extract_table_name(full_view_name: str) -> Optional[str]:
    """
    Extract the table name from a full view name.

    Format: <dbnm>.<table_prefix>_eda_<system_name>_<table_name>_<suffix>

    Examples:
        db.prefix_eda_bwc_cfmast_d_rg -> cfmast
        db.prefix_eda_clr_tcls_appdetails_d -> tcls_appdetails
        db.prefix_eda_kyc_customer_customer_link_m_my -> customer_customer_link

    Args:
        full_view_name: Full view name from CREATE VIEW statement

    Returns:
        Extracted table name (lowercase), or None if pattern doesn't match
    """
    full_view_name = full_view_name.lower()

    # Find _eda_ marker and capture system name (greedy) + remainder
    # Pattern: _eda_<system>_<table_name_with_suffix>
    eda_match = re.search(r'_eda_([a-z]+)_(.+)', full_view_name)
    if not eda_match:
        return None

    # system_name = eda_match.group(1)  # e.g., 'bwc', 'clr', 'kyc'
    remainder = eda_match.group(2)  # e.g., 'cfmast_d_rg', 'tcls_appdetails_d'

    # Strip known suffix (try longest first)
    table_name = remainder
    for suffix in TABLE_SUFFIXES:
        if remainder.endswith(suffix):
            table_name = remainder[:-len(suffix)]
            break

    return table_name


def strip_sql_comments(sql_text: str) -> str:
    """
    Remove SQL comment lines (lines starting with --) from SQL text.

    Args:
        sql_text: SQL text that may contain comment lines

    Returns:
        SQL text with comment lines removed
    """
    lines = sql_text.splitlines()
    clean_lines = [line for line in lines if not line.strip().startswith('--')]
    return '\n'.join(clean_lines).strip()


def parse_sql_views(sql_content: str) -> Dict[str, str]:
    """
    Parse SQL file content and extract CREATE VIEW statements.

    Args:
        sql_content: Raw SQL file content as string

    Returns:
        Dict mapping extracted table_name (lowercase) to full script including semicolon
    """
    statements = sql_content.split(';')
    views = {}

    for stmt in statements:
        stmt = stmt.strip()
        if not stmt:
            continue

        # Remove comment lines before processing
        clean_stmt = strip_sql_comments(stmt)
        if not clean_stmt:
            continue

        # Match CREATE VIEW (case-insensitive)
        match = re.search(r'create\s+view\s+(\S+)', clean_stmt, re.IGNORECASE)
        if match:
            full_view_name = match.group(1)
            table_name = extract_table_name(full_view_name)
            if table_name:
                # Store the clean version without comments
                views[table_name] = clean_stmt + ';'

    return views


def load_table_list_from_txt(txt_path: str) -> List[str]:
    """
    Load table names from a text file (one table name per line).

    Args:
        txt_path: Path to text file

    Returns:
        List of table names (lowercased for case-insensitive matching)
    """
    content = Path(txt_path).read_text(encoding='utf-8')
    tables = []
    for line in content.splitlines():
        line = line.strip()
        if line and not line.startswith('#'):  # Skip empty lines and comments
            tables.append(line.lower())
    return tables


def load_table_list_from_excel(
    excel_path: str,
    column_name: str,
    sheet_name: Optional[str] = None
) -> List[str]:
    """
    Load table names from Excel file.

    Args:
        excel_path: Path to Excel file
        column_name: Name of column containing table/view names
        sheet_name: Optional sheet name (defaults to first sheet)

    Returns:
        List of table names (lowercased for case-insensitive matching)

    Raises:
        ValueError: If column_name not found in Excel
    """
    df = pd.read_excel(excel_path, sheet_name=sheet_name or 0)
    if column_name not in df.columns:
        raise ValueError(f"Column '{column_name}' not found. Available: {list(df.columns)}")
    return df[column_name].dropna().str.lower().tolist()


def load_table_list(
    file_path: str,
    column_name: Optional[str] = None,
    sheet_name: Optional[str] = None
) -> List[str]:
    """
    Load table names from a file (auto-detects .txt or .xlsx).

    Args:
        file_path: Path to .txt or .xlsx file
        column_name: Column name (required for Excel, ignored for .txt)
        sheet_name: Sheet name (optional, for Excel only)

    Returns:
        List of table names (lowercased for case-insensitive matching)
    """
    file_path_lower = file_path.lower()

    if file_path_lower.endswith('.txt'):
        return load_table_list_from_txt(file_path)
    elif file_path_lower.endswith(('.xlsx', '.xls')):
        if not column_name:
            raise ValueError("column_name is required for Excel files")
        return load_table_list_from_excel(file_path, column_name, sheet_name)
    else:
        raise ValueError(f"Unsupported file type. Use .txt or .xlsx: {file_path}")


def extract_scripts(
    sql_path: str,
    table_list_path: str,
    output_path: str,
    column_name: Optional[str] = None,
    sheet_name: Optional[str] = None
) -> Dict[str, str]:
    """
    Extract matching view scripts from SQL file and save to JSON.

    Args:
        sql_path: Path to SQL file with CREATE VIEW statements
        table_list_path: Path to table list file (.txt or .xlsx)
        output_path: Path for output JSON file
        column_name: Column name (required for Excel, ignored for .txt)
        sheet_name: Optional Excel sheet name (defaults to first sheet)

    Returns:
        Dict of matched {table_name: script}

    Examples:
        # Using .txt file (one table name per line)
        extract_scripts('views.sql', 'tables.txt', 'output.json')

        # Using Excel file
        extract_scripts('views.sql', 'tables.xlsx', 'output.json', column_name='Table_Name')
    """
    # Read SQL file
    sql_content = Path(sql_path).read_text(encoding='utf-8')

    # Parse all views
    all_views = parse_sql_views(sql_content)

    # Load lookup list (auto-detects file type)
    table_list = load_table_list(table_list_path, column_name, sheet_name)

    # Match views (case-insensitive - both already lowercase)
    matched = {}
    not_found = []

    for table in table_list:
        if table in all_views:
            matched[table] = all_views[table]
        else:
            not_found.append(table)

    # Ensure output directory exists
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    # Save to JSON
    output_file.write_text(
        json.dumps(matched, indent=2, ensure_ascii=False),
        encoding='utf-8'
    )

    # Report results
    print(f"Matched: {len(matched)} views")
    print(f"Not found: {len(not_found)} views")
    if not_found:
        print(f"Missing: {not_found[:10]}{'...' if len(not_found) > 10 else ''}")
    print(f"Output saved to: {output_path}")

    return matched


def load_scripts_as_df(json_path: str) -> pd.DataFrame:
    """
    Load JSON scripts into a pandas DataFrame for easy querying.

    Args:
        json_path: Path to JSON file created by extract_scripts()

    Returns:
        DataFrame with table_name as index and 'script' column

    Usage:
        df = load_scripts_as_df('output.json')
        script = df.loc['cfmast', 'script']
    """
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    df = pd.DataFrame([
        {'table_name': k, 'script': v} for k, v in data.items()
    ])
    df.set_index('table_name', inplace=True)
    return df


def get_script(json_path: str, table_name: str) -> Optional[str]:
    """
    Convenience function to get a single script by table name.

    Args:
        json_path: Path to JSON file
        table_name: Name of table to retrieve (case-insensitive), e.g., 'cfmast'

    Returns:
        Script string if found, None otherwise
    """
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data.get(table_name.lower())
