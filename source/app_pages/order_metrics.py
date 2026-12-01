from threading import Lock
import streamlit as st
import altair as alt
import pandas as pd

from app_pages.db_utils import get_duckdb_connection, execute_query, render_compact_line_chart

def load_order_metrics(conn, conn_lock: Lock):
    query = """SELECT * FROM dev.orders_metrics"""
    result = execute_query(conn, conn_lock, query)

    order_metrics_df = result.df()

    order_metrics_df['MONTH'] = pd.to_datetime(
        order_metrics_df['created_order_year'].astype(str)
        + '-'
        + order_metrics_df['created_order_month'].astype(str).str.zfill(2)
        + '-01'
    )

    # sort by date column
    order_metrics_df = order_metrics_df.sort_values('MONTH')
    order_metrics_df.drop(columns=['created_order_year', 'created_order_month'], inplace=True)
    # order_metrics_df.set_index('MONTH', inplace=True)
    order_metrics_df.rename(columns={'total_orders_by_month': 'ORDER_COUNTS', 'total_revenue_by_month': 'REVENUE', 'total_cogs_by_month': 'COGS', 'total_gross_profit_by_month': 'GROSS_PROFIT', 'total_items_purchased_by_month': 'ITEMS_PURCHASED'}, inplace=True)

    return order_metrics_df

def show_order_metrics_summary(order_metrics_df):
    col_list = st.columns(6)
    metric_list = ['ORDER_COUNTS', 'ITEMS_PURCHASED', 'COGS', 'REVENUE', 'GROSS_PROFIT']

    for i, metric in enumerate(metric_list):
        col_list[i].metric(label=metric, value=order_metrics_df[metric].sum(), format="compact")

    col_list[5].metric(label='AOV', value=order_metrics_df['REVENUE'].sum() / order_metrics_df['ORDER_COUNTS'].sum() if order_metrics_df['ORDER_COUNTS'].sum() > 0 else 0, format= "compact")

def show_order_metrics():
    st.set_page_config(page_title="Order Metrics", layout="wide")
    st.title("Order Metrics")
    st.sidebar.header("Order Metrics")

    try:
        conn, conn_lock = get_duckdb_connection()
    except Exception as error:
        st.error(f"Database connection failed: {error}")
        st.stop()

    order_metrics_df = load_order_metrics(conn, conn_lock)
    

    st.subheader("Revenue, COGS and Order Details from March 2012 to March 2015")
    show_order_metrics_summary(order_metrics_df)
    order_table_col, order_chart_col = st.columns([0.5,0.5])

    with order_table_col:
        st.dataframe(order_metrics_df.sort_values('ORDER_COUNTS', ascending=False), \
                        width='stretch', \
                        hide_index=True)

    revenue_chart = render_compact_line_chart(order_metrics_df, 'MONTH', 'T', 'REVENUE', 'Q', 'blue')
    cogs_chart = render_compact_line_chart(order_metrics_df, 'MONTH', 'T', 'COGS', 'Q', 'orange')
    order_counts_chart = render_compact_line_chart(order_metrics_df, 'MONTH', 'T', 'ORDER_COUNTS', 'Q', 'green')

    
    with order_chart_col:
        st.altair_chart(alt.vconcat(revenue_chart + cogs_chart, order_counts_chart.properties(height=150)), width='stretch')

show_order_metrics()