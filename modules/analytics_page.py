"""Module 4: Interactive Data Analytics page for BioTrace."""

from __future__ import annotations

from typing import Dict

import pandas as pd
import plotly.express as px
import streamlit as st

from utils.analytics import (
    compute_all_summaries,
    compute_mass_percentage_series,
    get_change_score_series,
)
from utils.constants import CHANGE_LEVELS, MATERIALS, MATERIAL_COLORS
from utils.ui import render_page_hero, render_section_header


def render_analytics(
    config: Dict[str, str],
    obs_df: pd.DataFrame,
    env_df: pd.DataFrame,
    demo_mode: bool = False,
) -> None:
    """Render Module 4: Data Analytics using interactive Plotly charts."""
    render_page_hero(
        title="Data Analytics & Interactive Visualisations",
        subtitle=(
            "Interactive 7-day analytics dynamically generated from the editable demonstration dataset."
            if demo_mode
            else "Visual analysis generated strictly from user-recorded observations, mass measurements, and environmental readings."
        ),
        badge_text="Plotly Analytics",
        demo_mode=demo_mode,
    )

    if obs_df.empty and env_df.empty:
        st.info(
            "More observations are required before charts can be generated. "
            + (
                "Click **Load Demonstration Data** in the sidebar to populate the 7-day demo dataset."
                if demo_mode
                else "Please enter daily observations in **Daily Observation Tracker** or environmental readings in **Experiment Setup**."
            )
        )
        return

    summaries = compute_all_summaries(obs_df)
    duration_days = max(7, int(config.get("duration_days") or 7))
    data_tag = " [Illustrative Demo Data]" if demo_mode else ""

    # 1. Day-wise observation comparison + 2. Material-wise comparison chart
    c1, c2 = st.columns(2)
    with c1:
        render_section_header("1. Day-Wise Observation Comparison (All 3 Materials)")
        if obs_df.empty:
            st.info("No observations recorded yet.")
        else:
            scored_df = get_change_score_series(obs_df)
            assessed = scored_df[scored_df["change_score"].notna()].sort_values(
                ["day_number", "observation_date"]
            )
            if not assessed.empty:
                fig_prog = px.line(
                    assessed,
                    x="day_number",
                    y="change_score",
                    color="material",
                    markers=True,
                    color_discrete_map=MATERIAL_COLORS,
                    hover_data={
                        "observation_date": True,
                        "change_level": True,
                        "colour_change": True,
                        "texture_change": True,
                    },
                    title=f"Day-Wise Physical Change Progression (Day 1–{duration_days}){data_tag}",
                )
                fig_prog.update_xaxes(range=[0.7, duration_days + 0.3], dtick=1, title="Observation Day")
                fig_prog.update_yaxes(
                    tickvals=[0, 1, 2, 3],
                    ticktext=["0: None", "1: Slight", "2: Moderate", "3: Significant"],
                    range=[-0.25, 3.35],
                    title="Observed Change Level",
                )
                fig_prog.update_layout(
                    plot_bgcolor="white",
                    paper_bgcolor="white",
                    legend_title="Material",
                    height=370,
                )
                st.plotly_chart(fig_prog, width="stretch")
            else:
                st.info("Change levels have not been assessed yet.")

    with c2:
        render_section_header("2. Material-Wise Coverage & Summary Comparison")
        if obs_df.empty:
            st.info("No material observations recorded yet.")
        else:
            comp_rows = []
            for mat in MATERIALS:
                s = summaries[mat]
                comp_rows.append(
                    {
                        "Material": mat,
                        "Observations Logged": s["count"],
                        "Days Covered": len(s["days_recorded"]),
                        "Mass Points": s["mass_count"],
                    }
                )
            comp_df = pd.DataFrame(comp_rows)
            fig_comp = px.bar(
                comp_df,
                x="Material",
                y=["Observations Logged", "Days Covered", "Mass Points"],
                barmode="group",
                color_discrete_sequence=["#2D6A4F", "#74C69D", "#8D6E63"],
                title=f"Data Coverage per Material{data_tag}",
            )
            fig_comp.update_layout(
                plot_bgcolor="white",
                paper_bgcolor="white",
                yaxis_title="Count",
                xaxis_title="",
                legend_title="Metric",
                height=370,
            )
            st.plotly_chart(fig_comp, width="stretch")

    # 3. Material-wise Physical Change Distribution + Timeline Scatter
    p1, p2 = st.columns(2)
    with p1:
        render_section_header("3. Material-Wise Physical Change Comparison")
        if obs_df.empty:
            st.info("No physical change observations recorded yet.")
        else:
            change_counts = (
                obs_df.groupby(["material", "change_level"]).size().reset_index(name="Count")
            )
            level_colors = {
                "Not Assessed": "#94A3B8",
                "No Visible Change": "#CBD5E1",
                "Slight / Surface Change": "#FCD34D",
                "Moderate Change": "#FB923C",
                "Significant Breakdown": "#2D6A4F",
            }
            fig_phys = px.bar(
                change_counts,
                x="material",
                y="Count",
                color="change_level",
                category_orders={"material": MATERIALS, "change_level": CHANGE_LEVELS},
                color_discrete_map=level_colors,
                title=f"Physical Change Severity Breakdown by Material{data_tag}",
            )
            fig_phys.update_layout(
                plot_bgcolor="white",
                paper_bgcolor="white",
                xaxis_title="",
                yaxis_title="Number of Days / Observations",
                legend_title="Change Level",
                height=360,
            )
            st.plotly_chart(fig_phys, width="stretch")

    with p2:
        render_section_header("4. Daily Observation Timeline")
        if obs_df.empty:
            st.info("No timeline entries recorded yet.")
        else:
            scored_df = get_change_score_series(obs_df)
            scored_df["MarkerSize"] = scored_df["change_score"].fillna(0).apply(lambda v: 12 + v * 5)
            fig_tl = px.scatter(
                scored_df,
                x="day_number",
                y="material",
                color="material",
                size="MarkerSize",
                color_discrete_map=MATERIAL_COLORS,
                hover_data={
                    "observation_date": True,
                    "change_level": True,
                    "colour_change": True,
                    "texture_change": True,
                    "MarkerSize": False,
                },
                title=f"Observation Timeline Matrix (Day 1–{duration_days}){data_tag}",
            )
            fig_tl.update_xaxes(range=[0.5, duration_days + 0.5], dtick=1, title="Observation Day")
            fig_tl.update_yaxes(
                categoryorder="array", categoryarray=list(reversed(MATERIALS)), title=""
            )
            fig_tl.update_layout(
                plot_bgcolor="white",
                paper_bgcolor="white",
                showlegend=False,
                height=360,
            )
            st.plotly_chart(fig_tl, width="stretch")

    # 5. Mass Change Over Seven Days & 6. Percentage Mass Change Graph
    mass_header = (
        "5. Mass Change & Percentage Mass Change (Illustrative Demo Mass Data)"
        if demo_mode
        else "5. Mass Change & Percentage Mass Change Analysis"
    )
    render_section_header(mass_header)
    if demo_mode:
        st.caption(
            "DEMONSTRATION DATA: Mass curves below use explicitly labelled illustrative demo weights "
            "to show expected 7-day gravimetric trends."
        )

    mass_df = (
        obs_df[obs_df["mass_grams"].notna()].sort_values(["day_number", "observation_date"])
        if not obs_df.empty
        else pd.DataFrame()
    )
    pct_df = compute_mass_percentage_series(obs_df)
    materials_with_multi_mass = [m for m in MATERIALS if summaries[m]["mass_change_pct"] is not None]

    if mass_df.empty or len(mass_df) < 2:
        st.info(
            "Insufficient mass measurements to plot a mass change graph or calculate percentage change. "
            "At least two recorded mass readings (initial baseline + follow-up) are required."
        )
    else:
        mc1, mc2 = st.columns(2)
        with mc1:
            fig_mass = px.line(
                mass_df,
                x="day_number",
                y="mass_grams",
                color="material",
                markers=True,
                color_discrete_map=MATERIAL_COLORS,
                hover_data=["observation_date", "is_initial_mass", "remarks"],
                title=f"Sample Mass Over 7 Days (grams){data_tag}",
            )
            fig_mass.update_xaxes(dtick=1, title="Observation Day")
            fig_mass.update_yaxes(title="Measured Mass (g)")
            fig_mass.update_layout(plot_bgcolor="white", paper_bgcolor="white", height=370)
            st.plotly_chart(fig_mass, width="stretch")

        with mc2:
            if pct_df.empty:
                st.info("At least 2 mass points per material are needed to plot percentage mass change.")
            else:
                fig_pct = px.line(
                    pct_df,
                    x="day_number",
                    y="mass_loss_pct",
                    color="material",
                    markers=True,
                    color_discrete_map=MATERIAL_COLORS,
                    hover_data=["observation_date", "mass_grams", "remaining_pct"],
                    title=f"Cumulative Percentage Mass Reduction (%){data_tag}",
                )
                fig_pct.update_xaxes(dtick=1, title="Observation Day")
                fig_pct.update_yaxes(title="Mass Reduction from Baseline (%)")
                fig_pct.update_layout(plot_bgcolor="white", paper_bgcolor="white", height=370)
                st.plotly_chart(fig_pct, width="stretch")

        if materials_with_multi_mass:
            bar_rows = []
            for mat in materials_with_multi_mass:
                s = summaries[mat]
                bar_rows.append(
                    {
                        "Material": mat,
                        "Mass Reduction (%)": s["mass_change_pct"],
                        "Baseline (g)": s["initial_mass_g"],
                        "Latest (g)": s["latest_mass_g"],
                    }
                )
            bar_df = pd.DataFrame(bar_rows)
            fig_pct_bar = px.bar(
                bar_df,
                x="Material",
                y="Mass Reduction (%)",
                color="Material",
                color_discrete_map=MATERIAL_COLORS,
                text="Mass Reduction (%)",
                hover_data=["Baseline (g)", "Latest (g)"],
                title=f"Final Material-Wise Percentage Mass Reduction Comparison{data_tag}",
            )
            fig_pct_bar.update_traces(texttemplate="%{text:.2f}%", textposition="outside")
            fig_pct_bar.update_layout(
                plot_bgcolor="white",
                paper_bgcolor="white",
                showlegend=False,
                yaxis_title="Mass Reduction (%)",
                height=340,
            )
            st.plotly_chart(fig_pct_bar, width="stretch")

            m_cols = st.columns(len(materials_with_multi_mass))
            for idx, mat in enumerate(materials_with_multi_mass):
                s = summaries[mat]
                with m_cols[idx]:
                    st.metric(
                        label=f"{mat} (Day {s['initial_mass_day']} → Day {s['latest_mass_day']})",
                        value=f"{s['mass_change_pct']:+.2f}%",
                        delta=f"{s['initial_mass_g']:.2f}g → {s['latest_mass_g']:.2f}g",
                    )
            st.caption(
                "Note: Gravimetric mass reduction includes moisture/volatile exchange as well as biological breakdown "
                "and is not equivalent to complete chemical mineralization."
            )

    # 7. Environmental Factor Analysis
    env_heading = (
        "6. Environmental Factor Graphs (Simulated / Demo Readings)"
        if demo_mode
        else "6. Environmental Factor Graphs"
    )
    render_section_header(env_heading)
    if env_df.empty:
        st.info(
            "No environmental readings have been recorded yet. Add actual temperature, moisture, "
            "microbial activity, or soil condition readings in **Experiment Setup** to view charts here."
        )
    else:
        has_temp = env_df["temperature_c"].notna().any()
        has_moist = env_df["moisture_pct"].notna().any()

        if not has_temp and not has_moist:
            st.info(
                "Environmental entries exist with qualitative notes only (no numeric temperature or moisture % values recorded yet)."
            )
        else:
            ec1, ec2 = st.columns(2)
            with ec1:
                if has_temp:
                    t_df = env_df[env_df["temperature_c"].notna()]
                    fig_t = px.line(
                        t_df,
                        x="day_number",
                        y="temperature_c",
                        color="material_scope",
                        markers=True,
                        title=f"Temperature Over 7 Days (°C){data_tag}",
                    )
                    fig_t.update_xaxes(dtick=1, title="Day")
                    fig_t.update_yaxes(title="Temperature (°C)")
                    fig_t.update_layout(plot_bgcolor="white", paper_bgcolor="white", height=340)
                    st.plotly_chart(fig_t, width="stretch")
                else:
                    st.info("No numeric temperature readings recorded yet.")
            with ec2:
                if has_moist:
                    m_df = env_df[env_df["moisture_pct"].notna()]
                    fig_m = px.line(
                        m_df,
                        x="day_number",
                        y="moisture_pct",
                        color="material_scope",
                        markers=True,
                        title=f"Soil / Ambient Moisture Over 7 Days (%){data_tag}",
                    )
                    fig_m.update_xaxes(dtick=1, title="Day")
                    fig_m.update_yaxes(title="Moisture (%)")
                    fig_m.update_layout(plot_bgcolor="white", paper_bgcolor="white", height=340)
                    st.plotly_chart(fig_m, width="stretch")
                else:
                    st.info("No numeric moisture % readings recorded yet.")

        with st.expander("View Soil Conditions & Microbial Activity Log"):
            st.dataframe(
                env_df[
                    [
                        "day_number",
                        "reading_date",
                        "material_scope",
                        "moisture_note",
                        "microbial_activity",
                        "soil_condition",
                        "notes",
                    ]
                ],
                width="stretch",
                hide_index=True,
            )
