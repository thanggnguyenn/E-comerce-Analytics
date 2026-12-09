import streamlit as st
import altair as alt
import pandas as pd
import duckdb
import os

from threading import Lock
@st.cache_resource
def get_duckdb_connection():
    if not os.path.exists("ecommerce_analytics.duckdb"):
        raise FileNotFoundError("DuckDB database file 'ecommerce_analytics.duckdb' not found.")
    
    conn = duckdb.connect("ecommerce_analytics.duckdb", read_only=True)
    return conn, Lock()


def execute_query(conn, conn_lock: Lock, query: str):
    with conn_lock:
        return conn.sql(query)

'''
chart height = max(310, min(530, 33 * len(df) + 50))

if len(df) > 20, chart height = 530
if len(df) < 10, chart height = 310
if len(df) between 10 and 20, chart height = 33 * len(df) + 50
'''

def render_compact_bar_chart(df: pd.DataFrame, x_col: str, x_type:str, y_col: str, y_type:str,color_col: str = None):
    chart_height = max(310, min(530, 33 * len(df) + 50))
    chart = (
        alt.Chart(df)
        .mark_bar()
        .encode(
            x=alt.X(f"{x_col}:{x_type}", sort=alt.SortField(field=y_col, order="descending"), axis=alt.Axis(labels=False, ticks=False, domain=False, title=None)),
            y=alt.Y(f"{y_col}:{y_type}", title=None),
            color=alt.Color(f"{color_col}"),
            tooltip=[alt.Tooltip(f"{x_col}:{x_type}", title=x_col), alt.Tooltip(f"{y_col}:{y_type}", title=y_col)],
        )
        .properties(height=chart_height)
    )
    return chart

def render_compact_line_chart(df: pd.DataFrame, x_col: str, x_type: str, y_col: str, y_type: str, color: str = 'blue', chart_height: int = 150):
    chart = (
        alt.Chart(df)
        .mark_line(point=True)
        .encode(
            x=alt.X(f"{x_col}:{x_type}").axis(ticks=False, labels=False),
            y=alt.Y(f"{y_col}:{y_type}").axis(ticks=False, labels=False),
            color=alt.value(color),
            tooltip=[
                alt.Tooltip(f"{x_col}:{x_type}", title=x_col, format="%b %Y"),
                alt.Tooltip(f"{y_col}:{y_type}", title=y_col, format=",")
            ],
        )
        .properties(height=chart_height)
    )
    return chart