"""
Streamlit dashboard for e-commerce analytics.

Usage:
    uv run streamlit run dashboard.py
"""

import altair as alt
import pandas as pd
import streamlit as st

def main():
    # dashboard setup and config
    
    st.set_page_config(page_title="e-commerce analytics", layout="wide")
    st.title("E-commerce Dashboard")
    st.markdown(
        """
        This dashboard provides insights into e-commerce metrics, including orders, sessions, and customer behavior.
        """
    )

    # page definition
    order_metrics_page = st.Page("./app_pages/order_metrics.py", title="Order Metrics")
    order_items_page = st.Page("./app_pages/products.py", title="Order Items")
    session_metrics_page = st.Page("./app_pages/session_metrics.py", title="Session Metrics")
    utm_metrics_page = st.Page("./app_pages/utm_metrics.py", title="UTM Metrics")
    conversion_funnel_page = st.Page("./app_pages/conversion_funnel.py", title="Conversion Funnel")
    conversion_funnel_path_page = st.Page("./app_pages/conversion_funnel_path.py", title="Conversion Funnel Path")

    # page navigation
    pg = st.navigation([order_metrics_page, order_items_page, session_metrics_page, utm_metrics_page, conversion_funnel_page, conversion_funnel_path_page])

    pg.run()

if __name__ == "__main__":
    main()