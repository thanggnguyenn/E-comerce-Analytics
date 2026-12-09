from threading import Lock
import streamlit as st
import altair as alt
import pandas as pd

from app_pages.db_utils import get_duckdb_connection, execute_query, render_compact_line_chart

def load_conversion_funnel_path(conn, conn_lock: Lock):
    query = """select * from dev.conversion_funnel_path"""
    result = execute_query(conn, conn_lock, query)

    conversion_funnel_path_df = result.df()

    return conversion_funnel_path_df

def show_conversion_funnel_path_summary(conversion_funnel_path_df):
    col1, col2, col3, col4 = st.columns(4)
    metric_list = ['step_1_home', 'step_2_product', 'step_3_cart', 'step_4_checkout', 'step_5_shipping', 'step_6_billing', 'step_7_thank_you']

    start_sessions = int(conversion_funnel_path_df.loc[conversion_funnel_path_df["step_order"] == 1, "session_counts"].iloc[0])
    
    end_sessions = int(conversion_funnel_path_df.loc[conversion_funnel_path_df["step_order"] == 7, "session_counts"].iloc[0])
    
    overall_conv = float(conversion_funnel_path_df.loc[conversion_funnel_path_df["step_order"] == 7, "overall_from_step1_pct"].iloc[0])

    max_drop_row = conversion_funnel_path_df.dropna(subset= ["drop_off_from_prev_pct"]).sort_values(
    "drop_off_from_prev_pct", ascending=False).iloc[0]

    col1.metric("Start sessions (Landing)", f"{start_sessions:,}")
    col2.metric("End sessions (Thank You)", f"{end_sessions:,}")
    col3.metric("Overall conversion", f"{overall_conv:.2f}%")
    col4.metric("Max drop-off at", max_drop_row["funnel_step"], f"-{max_drop_row['drop_off_from_prev_pct']:.2f}%",
        delta_color="inverse",
    )

def show_conversion_funnel_path():
    st.set_page_config(page_title="Conversion Funnel Path", layout="wide")
    st.title("Conversion Funnel Path")
    st.sidebar.header("Conversion Funnel Path")

    try:
        conn, conn_lock = get_duckdb_connection()
    except Exception as error:
        st.error(f"Database connection failed: {error}")
        st.stop()

    conversion_funnel_path_df = load_conversion_funnel_path(conn, conn_lock)
    
    st.subheader("Metrics from March 2012 to March 2015")
    show_conversion_funnel_path_summary(conversion_funnel_path_df)
    # funnel_table_col, funnel_chart_col = st.columns([0.6,0.4])

    
    st.dataframe(conversion_funnel_path_df.sort_values('step_order', ascending=True), \
                    width='stretch', \
                    hide_index=True, \
                        column_config={
    "step_order": st.column_config.NumberColumn("Step", format="%d"),
    "funnel_step": st.column_config.TextColumn("Funnel Step"),
    "sessions": st.column_config.NumberColumn("Sessions", format="%d"),
    "step_to_step_conv_pct": st.column_config.NumberColumn(
        "Step-to-Step Conversion (%)", format="%.2f%%"
    ),
    "overall_from_step1_pct": st.column_config.ProgressColumn(
        "Overall Conversion from Step 1 (%)",
        format="%.2f%%",
        min_value=0,
        max_value=100,
    ),
    "drop_off_from_prev_pct": st.column_config.NumberColumn(
        "Drop-off from Previous Step (%)", format="%.2f%%"
    ),
})

    # with funnel_chart_col:
    #     chart = (
    #         alt.Chart(conversion_funnel_path_df)
    #         .mark_bar(cornerRadiusEnd=4)
    #         .encode(
    #             y=alt.Y(
    #                 "funnel_step:N",
    #                 sort=alt.EncodingSortField(field="step_order", order="ascending"),
    #                 title="Funnel Step",
    #             ),
    #             x=alt.X(
    #                 "sessions:Q",
    #                 title="Sessions",
    #             ),
    #             color=alt.Color(
    #                 "step_order:O",
    #                 scale=alt.Scale(scheme="blues"),
    #                 legend=None,
    #             ),
    #             tooltip=[
    #                 alt.Tooltip("step_order:Q", title="Step"),
    #                 alt.Tooltip("funnel_step:N", title="Funnel Step"),
    #                 alt.Tooltip("sessions:Q", title="Sessions", format=","),
    #                 alt.Tooltip(
    #                     "step_to_step_conv_pct:Q",
    #                     title="Step-to-Step Conversion (%)",
    #                     format=".2f",
    #                 ),
    #                 alt.Tooltip(
    #                     "overall_from_step1_pct:Q",
    #                     title="Overall Conversion from Step 1 (%)",
    #                     format=".2f",
    #                 ),
    #                 alt.Tooltip(
    #                     "drop_off_from_prev_pct:Q",
    #                     title="Drop-off from Previous Step (%)",
    #                     format=".2f",
    #                 ),
    #             ],
    #         )
    #         .properties(
    #             height=360,
    #             title="Evolution of Sessions through Each Step of the Funnel",
    #         )
    #         .interactive()
    #     )

    #     st.altair_chart(chart, use_container_width=True)

show_conversion_funnel_path()