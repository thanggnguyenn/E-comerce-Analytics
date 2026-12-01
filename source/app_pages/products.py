from threading import Lock
import streamlit as st
import altair as alt
import pandas as pd

from app_pages.db_utils import get_duckdb_connection, execute_query, render_compact_bar_chart

def load_order_items_report(conn, conn_lock: Lock):
    query = """SELECT * FROM dev.order_items_report"""
    result = execute_query(conn, conn_lock, query)

    order_items_df = result.df()


    return order_items_df

def show_order_items():
    st.set_page_config(page_title="Order Items", layout="wide")
    st.title("Order Items")
    st.sidebar.header("Order Items")

    try:
        conn, conn_lock = get_duckdb_connection()
    except Exception as error:
        st.error(f"Database connection failed: {error}")
        st.stop()

    order_items_df = load_order_items_report(conn, conn_lock)
    


    # display order report
    st.subheader('Orders Items Report')

    order_table_col, order_chart_col = st.columns(2)
    with order_table_col:
        st.dataframe(order_items_df, \
                        use_container_width=True, \
                        hide_index=True)

    with order_chart_col:
        order_items_df['TOTAL_NOT_PRIMARY_ITEMS'] = order_items_df['TOTAL_ORDERS'] - order_items_df['TOTAL_PRIMARY_ITEMS']
        melted_df = order_items_df.melt(id_vars=['PRODUCT_NAME'], value_vars=['TOTAL_PRIMARY_ITEMS', 'TOTAL_NOT_PRIMARY_ITEMS'], var_name='ITEM_TYPE', value_name='COUNTS')
        
        melted_df['ITEM_TYPE'] = melted_df['ITEM_TYPE'].replace({'TOTAL_PRIMARY_ITEMS': 'PRIMARY_ITEMS', 'TOTAL_NOT_PRIMARY_ITEMS': 'NOT_PRIMARY_ITEMS'})

        st.altair_chart(render_compact_bar_chart(melted_df, 'PRODUCT_NAME', 'N', 'COUNTS', 'Q', 'ITEM_TYPE'), width='stretch')

show_order_items()