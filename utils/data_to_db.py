import os
import sqlite3
import pandas as pd
from preprocessing import preprocess_data

obj = preprocess_data()

def _ensure_df(obj):
    """Accept a DataFrame or a (df, ...) tuple and return the DataFrame."""
    return obj[0] if isinstance(obj, tuple) else obj

def save_dataframe_to_sqlite(
    df_or_tuple,
    db_path: str = "data/nba.db",
    table_name: str = "nba_stats",
    if_exists: str = "replace",  # 'fail' | 'replace' | 'append'
    create_indexes: bool = True,
):
    """
    Save a DataFrame (or (df, ...) tuple) to a SQLite DB.
    - Converts datetime columns to ISO automatically.
    - Creates simple indexes for common lookup columns.
    """
    df = _ensure_df(df_or_tuple)

    # Ensure parent folder exists
    os.makedirs(os.path.dirname(db_path), exist_ok=True)

    # Write to SQLite
    with sqlite3.connect(db_path) as conn:
        df.to_sql(table_name, conn, if_exists=if_exists, index=False)

        if create_indexes:
            # Create a few helpful indexes if columns exist
            for col in ("player_encoded", "team_encoded", "season_type_encoded", "year"):
                if col in df.columns:
                    conn.execute(f'CREATE INDEX IF NOT EXISTS idx_{table_name}_{col} ON "{table_name}"("{col}")')

    return db_path, table_name

#============ RUNS CODE TO CREATE DATABASE ===========
def main():
    # If your preprocess_data returns just a DataFrame, this still works.
    processed = preprocess_data()  # or preprocess_data(return_mappings=True)
    db_path, table = save_dataframe_to_sqlite(processed, db_path="data/nba.db", table_name="nba_stats")
    print(f"Saved to {db_path} (table: {table})")

if __name__ == "__main__":
    main()
