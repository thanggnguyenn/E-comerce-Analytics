from threading import Lock
import streamlit as st
import altair as alt
import pandas as pd

from app_pages.db_utils import get_duckdb_connection, execute_query, render_compact_line_chart, render_compact_bar_chart

def load_utm_metrics(conn, conn_lock: Lock):
    query = """SELECT * FROM dev.utm_metrics"""
    result = execute_query(conn, conn_lock, query)

    utm_metrics_df = result.df()
    utm_metrics_df.rename(columns={'total_sessions_by_utm': 'SESSION COUNTS', 'utm_content': 'UTM CONTENT', 'utm_campaign': 'UTM CAMPAIGN', 'utm_source': 'UTM SOURCE'}, inplace=True)

    return utm_metrics_df

def show_utm_metrics():
    st.set_page_config(page_title="UTM Metrics", layout="wide")
    st.title("UTM Metrics")
    st.sidebar.header("UTM Metrics")

    try:
        conn, conn_lock = get_duckdb_connection()
    except Exception as error:
        st.error(f"Database connection failed: {error}")
        st.stop()

    utm_metrics_df = load_utm_metrics(conn, conn_lock)

    # display utm metrics
    st.subheader('UTM Metrics')
    top_utm_metrics_df = utm_metrics_df.sort_values('SESSION COUNTS', ascending=False)

    utm_table_col, utm_chart_col = st.columns(2)
    with utm_table_col:
        st.dataframe(top_utm_metrics_df, \
                        width='stretch', \
                        hide_index=True)

    with utm_chart_col:
        st.altair_chart(render_compact_bar_chart(top_utm_metrics_df, 'UTM CONTENT', 'N', 'SESSION COUNTS', 'Q', 'UTM CAMPAIGN'), width='stretch')

show_utm_metrics()