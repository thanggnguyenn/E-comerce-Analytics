import duckdb
from pathlib import Path


if __name__ == "__main__":

    con = duckdb.connect("../ecommerce_analytics.duckdb")
    con.execute("CREATE SCHEMA IF NOT EXISTS prod")

    dir_path = Path(__file__).parent / "data"
    files = [f.stem for f in dir_path.iterdir() if f.is_file()]

    for f in files:
        con.execute(f"""
            CREATE OR REPLACE TABLE prod.{f} AS
            SELECT * FROM read_csv('data/{f}.csv')
        """)

    con.close()

    
