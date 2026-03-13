"""
Community Service Performance Reporter
Interactive Streamlit dashboard demonstrating community service performance
reporting with KPI tracking, incident trend analysis, outcomes monitoring,
and automated report generation.

Built for the Reporting Analyst role at Community Links.
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from sample_data import generate_kpi_data, generate_incidents, generate_outcomes, generate_programmes

st.set_page_config(page_title="Community Service Reporter", layout="wide")
st.title("Community Service Performance Reporter")
st.caption("Performance reporting — KPIs, incident trends, outcomes & service quality")

# --- Load data ---
kpi_df = generate_kpi_data()
incidents_df = generate_incidents()
outcomes_df = generate_outcomes()
programmes = generate_programmes()

# --- Sidebar filters ---
st.sidebar.header("Report Filters")
selected_programmes = st.sidebar.multiselect(
    "Programmes", programmes, default=programmes[:4],
)
date_range = sorted(kpi_df["date"].unique())
start_month, end_month = st.sidebar.select_slider(
    "Reporting Period", options=date_range,
    value=(date_range[0], date_range[-1]),
)

# Filter KPI
kpi_mask = (
    kpi_df["programme"].isin(selected_programmes)
    & (kpi_df["date"] >= start_month)
    & (kpi_df["date"] <= end_month)
)
filtered_kpi = kpi_df[kpi_mask]

# --- Tabs ---
tab1, tab2, tab3, tab4 = st.tabs([
    "KPI Dashboard", "Incident Trends", "Client Outcomes", "Report Summary",
])

# ========== TAB 1: KPI Dashboard ==========
with tab1:
    if filtered_kpi.empty:
        st.warning("No data for selected filters.")
    else:
        latest = filtered_kpi[filtered_kpi["date"] == filtered_kpi["date"].max()]
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total Active Clients", f"{latest['active_clients'].sum():,}")
        c2.metric("Avg Positive Outcomes", f"{latest['positive_outcomes_pct'].mean():.1f}%")
        c3.metric("Avg Satisfaction", f"{latest['client_satisfaction_pct'].mean():.1f}%")
        c4.metric("Avg Wait (days)", f"{latest['avg_wait_days'].mean():.0f}")

        st.subheader("KPI Trend Analysis")
        kpi_choice = st.selectbox("Select KPI", [
            "positive_outcomes_pct", "client_satisfaction_pct", "new_referrals",
            "active_clients", "avg_wait_days", "dna_rate_pct",
            "sessions_delivered", "staff_utilisation_pct",
        ], format_func=lambda x: x.replace("_", " ").title())

        fig = px.line(
            filtered_kpi, x="date", y=kpi_choice, color="programme",
            markers=True, title=f"{kpi_choice.replace('_', ' ').title()} by Programme",
        )
        fig.update_layout(xaxis_title="Month", yaxis_title=kpi_choice.replace("_", " ").title())
        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Programme Comparison")
        prog_avg = filtered_kpi.groupby("programme")[kpi_choice].mean().reset_index()
        prog_avg = prog_avg.sort_values(kpi_choice, ascending=False)
        fig2 = px.bar(prog_avg, x="programme", y=kpi_choice, color="programme",
                       title=f"Average {kpi_choice.replace('_', ' ').title()}")
        fig2.update_layout(showlegend=False, xaxis_tickangle=-45)
        st.plotly_chart(fig2, use_container_width=True)

# ========== TAB 2: Incident Trends ==========
with tab2:
    st.subheader("Incident Trend Analysis")
    inc_programmes = st.multiselect(
        "Programmes (incidents)", programmes, default=programmes[:4], key="inc_prog",
    )
    inc_filtered = incidents_df[incidents_df["programme"].isin(inc_programmes)]

    if inc_filtered.empty:
        st.warning("No incident data for selection.")
    else:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total Incidents", f"{len(inc_filtered)}")
        c2.metric("High/Critical", f"{inc_filtered['severity'].isin(['High', 'Critical']).sum()}")
        c3.metric("Resolution Rate", f"{inc_filtered['resolved'].mean() * 100:.1f}%")
        c4.metric("Avg Days to Resolve", f"{inc_filtered['days_to_resolve'].mean():.1f}")

        inc_filtered["month"] = pd.to_datetime(inc_filtered["date"]).dt.to_period("M").astype(str)
        monthly = inc_filtered.groupby(["month", "severity"]).size().reset_index(name="count")
        fig = px.bar(monthly, x="month", y="count", color="severity",
                      title="Monthly Incident Count by Severity",
                      color_discrete_map={"Low": "#2ca02c", "Medium": "#ff7f0e",
                                            "High": "#d62728", "Critical": "#7f0000"})
        fig.update_layout(xaxis_tickangle=-45, barmode="stack")
        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Incident Category Breakdown")
        cat_counts = inc_filtered["category"].value_counts().reset_index()
        cat_counts.columns = ["Category", "Count"]
        fig2 = px.pie(cat_counts, names="Category", values="Count",
                        title="Incidents by Category")
        st.plotly_chart(fig2, use_container_width=True)

# ========== TAB 3: Client Outcomes ==========
with tab3:
    st.subheader("Client Outcomes Analysis")
    out_programmes = st.multiselect(
        "Programmes (outcomes)", programmes, default=programmes[:4], key="out_prog",
    )
    out_filtered = outcomes_df[outcomes_df["programme"].isin(out_programmes)]

    if out_filtered.empty:
        st.warning("No outcomes data for selection.")
    else:
        c1, c2, c3 = st.columns(3)
        positive = (out_filtered["outcome_category"] == "Positive").mean() * 100
        c1.metric("Positive Outcome Rate", f"{positive:.1f}%")
        c2.metric("Avg Score Change", f"{out_filtered['change'].mean():+.1f}")
        c3.metric("Avg Goals Achieved", f"{out_filtered['goals_achieved'].mean():.1f}/5")

        outcome_counts = out_filtered["outcome_category"].value_counts().reset_index()
        outcome_counts.columns = ["Outcome", "Count"]
        fig = px.pie(outcome_counts, names="Outcome", values="Count",
                      title="Client Outcome Distribution",
                      color="Outcome", color_discrete_map={
                          "Positive": "#2ca02c", "Maintained": "#1f77b4",
                          "Declined": "#d62728", "Disengaged": "#7f7f7f",
                      })
        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Wellbeing Score: Pre vs Post")
        fig2 = go.Figure()
        fig2.add_trace(go.Box(y=out_filtered["start_wellbeing_score"], name="Start Score"))
        fig2.add_trace(go.Box(y=out_filtered["end_wellbeing_score"], name="End Score"))
        fig2.update_layout(title="Wellbeing Score Distribution (Pre/Post)", yaxis_title="Score")
        st.plotly_chart(fig2, use_container_width=True)

        st.subheader("Outcomes by Programme")
        prog_outcomes = out_filtered.groupby(["programme", "outcome_category"]).size().reset_index(name="count")
        fig3 = px.bar(prog_outcomes, x="programme", y="count", color="outcome_category",
                       barmode="stack", title="Outcome Categories by Programme")
        fig3.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig3, use_container_width=True)

# ========== TAB 4: Report Summary ==========
with tab4:
    st.subheader("Automated Report Summary")
    st.markdown("*This tab demonstrates automated summary report generation from the underlying data.*")

    if filtered_kpi.empty:
        st.warning("Select programmes to generate report.")
    else:
        latest = filtered_kpi[filtered_kpi["date"] == filtered_kpi["date"].max()]
        st.markdown(f"### Monthly Performance Report — {end_month}")
        st.markdown(f"**Reporting Period:** {start_month} to {end_month}")
        st.markdown(f"**Programmes Covered:** {', '.join(selected_programmes)}")

        st.markdown("#### Key Metrics")
        summary = latest.agg({
            "new_referrals": "sum",
            "active_clients": "sum",
            "positive_outcomes_pct": "mean",
            "client_satisfaction_pct": "mean",
            "avg_wait_days": "mean",
            "dna_rate_pct": "mean",
            "sessions_delivered": "sum",
        }).round(1)

        col1, col2 = st.columns(2)
        with col1:
            st.write(f"- **New Referrals:** {int(summary['new_referrals'])}")
            st.write(f"- **Active Clients:** {int(summary['active_clients'])}")
            st.write(f"- **Sessions Delivered:** {int(summary['sessions_delivered'])}")
            st.write(f"- **Avg Wait Time:** {summary['avg_wait_days']:.0f} days")
        with col2:
            st.write(f"- **Positive Outcomes:** {summary['positive_outcomes_pct']:.1f}%")
            st.write(f"- **Client Satisfaction:** {summary['client_satisfaction_pct']:.1f}%")
            st.write(f"- **DNA Rate:** {summary['dna_rate_pct']:.1f}%")

        st.markdown("#### Programme Performance Table")
        report_table = latest[["programme", "new_referrals", "active_clients",
                                "positive_outcomes_pct", "client_satisfaction_pct",
                                "avg_wait_days", "dna_rate_pct"]].sort_values(
            "positive_outcomes_pct", ascending=False)
        st.dataframe(report_table, use_container_width=True)

st.markdown("---")
st.caption("Dashboard by Pallavi Dasaraju | Data is synthetic for demonstration purposes")
