"""
SQL Executor module.
Connects to MySQL and executes validated SELECT queries.
Returns results as a list of dicts (JSON-serializable).
"""

import os
import time
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    """Create and return a MySQL connection using .env config."""
    return mysql.connector.connect(
        host=os.getenv('DB_HOST', 'localhost'),
        port=int(os.getenv('DB_PORT', 3306)),
        database=os.getenv('DB_NAME', 'CompanyDB'),
        user=os.getenv('DB_USER', 'root'),
        password=os.getenv('DB_PASSWORD', ''),
        connection_timeout=10,
    )


def execute_query(sql: str) -> dict:
    """
    Executes a SQL SELECT query on MySQL.

    Args:
        sql: A validated SELECT query string.

    Returns:
        dict with keys:
            - success (bool)
            - columns (list of str)
            - rows (list of list)
            - row_count (int)
            - execution_time (float) in seconds
            - error (str | None)
    """
    connection = None
    cursor = None
    start_time = time.time()

    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute(sql)

        columns = [desc[0] for desc in cursor.description] if cursor.description else []
        raw_rows = cursor.fetchall()

        # Convert all values to strings for safe JSON serialization
        rows = []
        for row in raw_rows:
            serialized_row = []
            for val in row:
                if val is None:
                    serialized_row.append('NULL')
                else:
                    serialized_row.append(str(val))
            rows.append(serialized_row)

        execution_time = round(time.time() - start_time, 4)

        return {
            'success': True,
            'columns': columns,
            'rows': rows,
            'row_count': len(rows),
            'execution_time': execution_time,
            'error': None,
        }

    except Error as e:
        execution_time = round(time.time() - start_time, 4)
        return {
            'success': False,
            'columns': [],
            'rows': [],
            'row_count': 0,
            'execution_time': execution_time,
            'error': str(e),
        }

    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


def get_table_schema() -> dict:
    """
    Fetches the actual table structure from MySQL for the ER diagram viewer.
    Returns a dict of table_name -> list of column info dicts.
    """
    connection = None
    cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        # Get all tables
        cursor.execute("SHOW TABLES")
        tables = [list(row.values())[0] for row in cursor.fetchall()]

        schema = {}
        for table in tables:
            cursor.execute(f"DESCRIBE `{table}`")
            columns = cursor.fetchall()
            schema[table] = columns

        return {'success': True, 'schema': schema, 'error': None}

    except Error as e:
        return {'success': False, 'schema': {}, 'error': str(e)}

    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()
