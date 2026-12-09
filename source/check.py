
import duckdb
from pathlib import Path

if __name__ == "__main__":
    con = duckdb.connect("ecommerce_analytics.duckdb")
    query = """SELECT * FROM dev.orders_report"""

    df = con.sql(query).df()
    print("=====Table orders_report in dev schema=====")
    print(df.head())
    print(df.dtypes)





    # # check if the DuckDB database file exists
    # dir_path = Path(__file__).parent / "data"
    # files = [f.stem for f in dir_path.iterdir() if f.is_file()]


    # with duckdb.connect("ecommerce_analytics.duckdb") as con:
    #     print("DuckDB connection established.")

    #     # # check files in prod schema
    #     # for f in files:
    #     #     print(f"=====Table {f} in prod schema=====")
    #     #     con.table(f"prod.{f}").show()
    #     #     con.sql(f"SELECT COUNT(*) FROM prod.{f};").show()
    #     #     print(f"=====End of Table {f}=====")

    
    #     # # check files in dev schema
    #     query = """SELECT * FROM dev.sessions_orders"""
    #     df = con.sql(query).df()
    #     print("=====Table sessions_orders in dev schema=====")
    #     print(df.head())