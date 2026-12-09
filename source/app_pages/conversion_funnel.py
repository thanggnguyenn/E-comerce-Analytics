from threading import Lock
import streamlit as st
import altair as alt
import pandas as pd

from app_pages.db_utils import get_duckdb_connection, execute_query, render_compact_line_chart

def load_conversion_funnel(conn, conn_lock: Lock):
    query = """SELECT * FROM dev.conversion_funnel"""
    result = execute_query(conn, conn_lock, query)

    conversion_funnel_df = result.df()

    conversion_funnel_df['MONTH'] = pd.to_datetime(
        conversion_funnel_df['created_session_year'].astype(str)
        + '-'
        + conversion_funnel_df['created_session_month'].astype(str).str.zfill(2), format='%Y-%m'
    )

    # sort by date column
    conversion_funnel_df = conversion_funnel_df.sort_values('MONTH')
    conversion_funnel_df.drop(columns=['created_session_year', 'created_session_month'], inplace=True)
    conversion_funnel_df.rename(columns={'total_orders_by_month': 'ORDER_COUNTS', 'total_sessions_by_month': 'SESSION_COUNTS', 'total_revenue_by_month': 'REVENUE', 'conversion_rate_by_month': 'CONVERSION_RATE', 'average_revenue_per_user_by_month': 'AVERAGE_REVENUE_PER_USER'}, inplace=True)

    return conversion_funnel_df

def show_conversion_funnel_summary(conversion_funnel_df):
    col_list = st.columns(5)
    metric_list = ['ORDER_COUNTS', 'SESSION_COUNTS', 'REVENUE']

    for i, metric in enumerate(metric_list):
        col_list[i].metric(label=metric, value=conversion_funnel_df[metric].sum(), format="compact")

    col_list[3].metric(label='CONVERSION_RATE', value=conversion_funnel_df['ORDER_COUNTS'].sum() / conversion_funnel_df['SESSION_COUNTS'].sum() if conversion_funnel_df['SESSION_COUNTS'].sum() > 0 else 0, format= "compact")

    col_list[4].metric(label='AVERAGE_REVENUE_PER_USER', value=conversion_funnel_df['REVENUE'].sum() / conversion_funnel_df['ORDER_COUNTS'].sum() if conversion_funnel_df['ORDER_COUNTS'].sum() > 0 else 0, format= "compact")

def show_conversion_funnel():
    st.set_page_config(page_title="Conversion Funnel", layout="wide")
    st.title("Conversion Funnel")
    st.sidebar.header("Conversion Funnel")

    try:
        conn, conn_lock = get_duckdb_connection()
    except Exception as error:
        st.error(f"Database connection failed: {error}")
        st.stop()

    conversion_funnel_df = load_conversion_funnel(conn, conn_lock)
    
    st.subheader("Metrics from March 2012 to March 2015")
    show_conversion_funnel_summary(conversion_funnel_df)
    funnel_table_col, funnel_chart_col = st.columns(2)

    with funnel_table_col:
        st.dataframe(conversion_funnel_df.sort_values('ORDER_COUNTS', ascending=False), \
                        width='stretch', \
                        hide_index=True)

    with funnel_chart_col:
        st.subheader("Conversion Funnel Chart")
        st.markdown("Orders / Sessions over Time")
        order_chart = render_compact_line_chart(conversion_funnel_df, 'MONTH', 'T', 'ORDER_COUNTS', 'Q', color='green')
        session_chart = render_compact_line_chart(conversion_funnel_df, 'MONTH', 'T', 'SESSION_COUNTS', 'Q', color='blue')
        cvr_chart = render_compact_line_chart(conversion_funnel_df, 'MONTH', 'T', 'CONVERSION_RATE', 'Q', color='orange')
        revenue_chart = render_compact_line_chart(conversion_funnel_df, 'MONTH', 'T', 'REVENUE', 'Q', color='purple')
        st.altair_chart(alt.vconcat(order_chart, session_chart, cvr_chart, revenue_chart), width='stretch')

show_conversion_funnel()