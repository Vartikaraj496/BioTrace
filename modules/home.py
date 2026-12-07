"""Module 1: Home / Overview page for BioTrace."""

from __future__ import annotations

import html
from typing import Dict

import pandas as pd
import streamlit as st

from utils.analytics import (
    compute_all_summaries,
    compute_experiment_status,
    get_biodegradation_status_text,
)
from utils.constants import MATERIALS, MATERIAL_COLORS, REFERENCE_PHOTOS
from utils.database import resolve_photo_path
from utils.ui import (
    render_html,
    render_page_hero,
    render_reference_photo,
    render_section_header,
)


def render_home(
    config: Dict[str, str],
    obs_df: pd.DataFrame,
    env_df: pd.DataFrame,
    photos_df: pd.DataFrame,
    demo_mode: bool = False,
) -> None:
    """Render Module 1: Home / Overview."""
    render_page_hero(
        title=config.get("project_title") or "Rate of Biodegradation of Paper vs Plastic vs Organic Waste",
        subtitle="BioTrace — Biodegradation Monitoring and Analysis System | Environmental Studies (EVS) Project",
        badge_text="EVS Experimental Dashboard",
        demo_mode=demo_mode,
    )

    summaries = compute_all_summaries(obs_df)
    status_text = compute_experiment_status(config, obs_df, demo_mode=demo_mode)
    start_date = (config.get("start_date") or "").strip() or "Not set yet"
    duration_days = config.get("duration_days") or "7"

    # Top KPI row
    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        render_html(
            f"""
            <div class="bt-kpi">
                <div class="bt-kpi-label">Observation Period</div>
                <div class="bt-kpi-value">~{html.escape(str(duration_days))} Days</div>
                <div class="bt-kpi-sub">Short-duration study</div>
            </div>
            """
        )
    with c2:
        render_html(
            f"""
            <div class="bt-kpi">
                <div class="bt-kpi-label">Materials Studied</div>
                <div class="bt-kpi-value">{len(MATERIALS)}</div>
                <div class="bt-kpi-sub">Paper, Plastic, Organic</div>
            </div>
            """
        )
    with c3:
        render_html(
            f"""
            <div class="bt-kpi">
                <div class="bt-kpi-label">Experiment Start Date</div>
                <div class="bt-kpi-value" style="font-size:1.1rem;">{html.escape(start_date)}</div>
                <div class="bt-kpi-sub">{"Configured in Setup" if start_date != "Not set yet" else "Set in Experiment Setup"}</div>
            </div>
            """
        )
    with c4:
        render_html(
            f"""
            <div class="bt-kpi">
                <div class="bt-kpi-label">Observations Logged</div>
                <div class="bt-kpi-value">{len(obs_df)}</div>
                <div class="bt-kpi-sub">{len(photos_df)} photo(s) • {len(env_df)} env reading(s)</div>
            </div>
            """
        )
    with c5:
        render_html(
            f"""
            <div class="bt-kpi">
                <div class="bt-kpi-label">Current Status</div>
                <div class="bt-kpi-value" style="font-size:0.98rem;line-height:1.3;">{html.escape(status_text)}</div>
                <div class="bt-kpi-sub">Derived from recorded data</div>
            </div>
            """
        )

    st.write("")

    # Project Objective & Summary
    col_obj, col_scope = st.columns([1.35, 1.0])
    with col_obj:
        render_html(
            f"""
            <div class="bt-card">
                <div class="bt-card-title">Project Objective & Purpose</div>
                <p style="margin-bottom:0.65rem;">{html.escape(config.get("objective") or "")}</p>
                <p style="margin-bottom:0;color:#475569;font-size:0.92rem;">
                    <strong>Why this study matters:</strong> Rapidly accumulating municipal solid waste contains
                    materials with vastly different environmental persistence. By systematically tracking
                    <strong>Paper</strong>, <strong>Plastic</strong>, and <strong>Organic Waste</strong> side by side,
                    this system documents short-term physical changes while maintaining strict scientific
                    honesty between observed data and published literature timelines.
                </p>
            </div>
            """
        )
    with col_scope:
        render_html(
            """
            <div class="bt-card-earth">
                <div class="bt-card-title">Experimental Scope & Integrity Notes</div>
                <ul style="margin:0;padding-left:1.15rem;font-size:0.92rem;line-height:1.55;">
                    <li><strong>Organic waste</strong> is buried in soil for the ~7-day observation window.</li>
                    <li><strong>Paper and plastic</strong> are not expected to show significant visible biodegradation within 7 days.</li>
                    <li>Observations for all materials are entered <strong>only when actually recorded</strong>.</li>
                    <li><strong>Experimental results</strong> and <strong>literature context</strong> are always separated.</li>
                </ul>
            </div>
            """
        )

    render_section_header("Material-Wise Experimental Status")

    material_icons = {
        "Paper": "📄",
        "Plastic": "🧴",
        "Organic Waste": "🌱",
    }
    material_contexts = {
        "Paper": config.get("paper_setup_note") or "Observed under ambient/experimental conditions.",
        "Plastic": config.get("plastic_setup_note") or "Observed under ambient/experimental conditions.",
        "Organic Waste": config.get("organic_setup_note") or "Buried in soil for the ~7-day observation period.",
    }

    cols = st.columns(3)
    for idx, mat in enumerate(MATERIALS):
        s = summaries[mat]
        accent = MATERIAL_COLORS[mat]
        with cols[idx]:
            if s["count"] == 0:
                badge = '<span class="bt-badge bt-badge-empty">No Observations Yet</span>'
                body_html = (
                    "<p style='color:#64748B;font-size:0.92rem;margin:0.5rem 0;'>"
                    "No experimental records have been logged for this material yet. "
                    "Use the <strong>Daily Observation Tracker</strong> to enter actual observations when recorded."
                    "</p>"
                )
            else:
                badge = (
                    f'<span class="bt-badge bt-badge-sample">{s["count"]} Day(s)</span>'
                    if demo_mode
                    else f'<span class="bt-badge bt-badge-exp">{s["count"]} Record(s) Logged</span>'
                )
                days_str = ", ".join(f"D{d}" for d in s["days_recorded"])
                mass_line = (
                    f"{s['mass_change_pct']:+.2f}% mass reduction ({s['initial_mass_g']:.2f}g → {s['latest_mass_g']:.2f}g)"
                    if s["mass_change_pct"] is not None
                    else (
                        f"Single mass: {s['initial_mass_g']:.2f}g (Day {s['initial_mass_day']})"
                        if s["mass_count"] == 1
                        else "Mass not measured"
                    )
                )
                status_summary = get_biodegradation_status_text(s, demo_mode=demo_mode)
                body_html = (
                    f'<div style="font-size:0.9rem;line-height:1.55;margin-top:0.45rem;">'
                    f'<div style="margin-bottom:0.2rem;"><strong>Days Recorded:</strong> {html.escape(days_str)}</div>'
                    f'<div style="margin-bottom:0.2rem;"><strong>Latest Entry:</strong> Day {s["latest_day"]} ({html.escape(s["latest_date"])})</div>'
                    f'<div style="margin-bottom:0.2rem;"><strong>Latest Appearance:</strong> {html.escape(s["latest_appearance"] or "Not specified")}</div>'
                    f'<div style="margin-bottom:0.2rem;"><strong>Mass Tracking:</strong> {html.escape(mass_line)}</div>'
                    f'<div style="margin-top:0.5rem;padding-top:0.45rem;border-top:1px solid #E2E8F0;color:#334155;">'
                    f'{html.escape(status_summary)}'
                    f"</div>"
                    f"</div>"
                )

            render_html(
                f"""
                <div class="bt-card" style="border-top:5px solid {accent};min-height:270px;">
                    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.35rem;">
                        <span class="bt-card-title" style="margin:0;">{material_icons[mat]} {html.escape(mat)}</span>
                        {badge}
                    </div>
                    <div style="font-size:0.82rem;color:#64748B;margin-bottom:0.45rem;">
                        {html.escape(material_contexts[mat])}
                    </div>
                    {body_html}
                </div>
                """
            )

            # Display actual uploaded photo only in Actual Experiment Mode when available;
            # otherwise display clearly labelled local reference material photograph.
            mat_photos = (
                photos_df[photos_df["material"] == mat]
                if (not demo_mode and not photos_df.empty)
                else pd.DataFrame()
            )
            shown_actual = False
            if not mat_photos.empty:
                latest_p = mat_photos.sort_values("day_number").iloc[-1]
                actual_path = resolve_photo_path(str(latest_p["file_path"]))
                if actual_path.exists():
                    with st.container(border=True):
                        st.image(str(actual_path), width="stretch")
                        st.caption(
                            f"Actual Experiment Photo — Day {int(latest_p['day_number'])} ({latest_p['observation_date']})"
                        )
                    shown_actual = True

            if not shown_actual:
                ref = REFERENCE_PHOTOS[mat][0]
                with st.container(border=True):
                    render_reference_photo(
                        ref["filename"],
                        ref["caption"],
                        tag="Material Reference (Not Experimental Capture)",
                    )

    if obs_df.empty and not demo_mode:
        st.info(
            "Your Actual Experiment database is clean with zero fabricated data. Start in **Experiment Setup** to enter "
            "your start date and soil/container details, then record real observations in **Daily Observation Tracker**."
        )
