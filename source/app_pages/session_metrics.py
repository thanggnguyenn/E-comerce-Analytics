from threading import Lock
import streamlit as st
import altair as alt
import pandas as pd

from app_pages.db_utils import get_duckdb_connection, execute_query, render_compact_line_chart, render_compact_bar_chart

def load_session_metrics(conn, conn_lock: Lock):
    query = """SELECT * FROM dev.session_metrics"""
    result = execute_query(conn, conn_lock, query)

    session_metrics_df = result.df()

    session_metrics_df['MONTH'] = pd.to_datetime(
        session_metrics_df['created_session_year'].astype(str)
        + '-'
        + session_metrics_df['created_session_month'].astype(str).str.zfill(2)
        + '-01'
    )

    # sort by date column
    session_metrics_df = session_metrics_df.sort_values('MONTH')
    session_metrics_df.drop(columns=['created_session_year', 'created_session_month'], inplace=True)
    # session_metrics_df.set_index('MONTH', inplace=True)
    session_metrics_df.rename(columns={'total_sessions_by_month': 'SESSION_COUNTS', 'total_users_by_month': 'USER_COUNTS','total_repeat_sessions_by_month': 'REPEAT_SESSION_COUNTS'}, inplace=True)

    return session_metrics_df

def show_session_metrics_summary(session_metrics_df):
    col_list = st.columns(3)
    metric_list = ['SESSION_COUNTS', 'USER_COUNTS', 'REPEAT_SESSION_COUNTS']

    for i, metric in enumerate(metric_list):
        col_list[i].metric(label=metric, value=session_metrics_df[metric].sum(), format="compact")

def show_session_metrics():
    st.set_page_config(page_title="Session Metrics", layout="wide")
    st.title("Session Metrics")
    st.sidebar.header("Session Metrics")

    try:
        conn, conn_lock = get_duckdb_connection()
    except Exception as error:
        st.error(f"Database connection failed: {error}")
        st.stop()

    session_metrics_df = load_session_metrics(conn, conn_lock)

    st.subheader("Session Metrics from March 2012 to March 2015")
    show_session_metrics_summary(session_metrics_df)

    session_counts_chart = render_compact_line_chart(session_metrics_df, 'MONTH', 'T', 'SESSION_COUNTS', 'Q', chart_height=530) 
    repeat_session_counts_chart = render_compact_line_chart(session_metrics_df, 'MONTH', 'T', 'REPEAT_SESSION_COUNTS', 'Q', color='red', chart_height=530)

    st.altair_chart(session_counts_chart + repeat_session_counts_chart, width='stretch')
    # st.altair_chart(user_counts_chart, width='stretch')
    # st.altair_chart(repeat_session_counts_chart, width='stretch')

show_session_metrics()