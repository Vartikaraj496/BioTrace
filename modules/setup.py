"""Module 2: Experiment Setup & Environmental Factors page for BioTrace."""

from __future__ import annotations

from datetime import date, datetime
from typing import Dict

import pandas as pd
import streamlit as st

from utils.constants import MATERIALS
from utils.database import (
    add_env_reading,
    delete_env_reading,
    update_config,
    update_env_reading,
)
from utils.ui import render_html, render_page_hero, render_section_header


def render_setup(
    config: Dict[str, str],
    env_df: pd.DataFrame,
    demo_mode: bool = False,
    presentation_mode: bool = False,
) -> None:
    """Render Module 2: Experiment Setup."""
    render_page_hero(
        title="Experiment Setup & Environmental Parameters",
        subtitle="Configure experimental details, review methodology, and log or edit environmental factor readings.",
        badge_text="Methodology & Conditions",
        demo_mode=demo_mode,
    )

    col_left, col_right = st.columns([1.15, 1.0])

    with col_left:
        render_html(
            """
            <div class="bt-card">
                <div class="bt-card-title">Materials Used & Exposure Method</div>
                <ul style="margin:0.3rem 0 0 0;padding-left:1.2rem;line-height:1.6;">
                    <li><strong>Paper:</strong> Cellulosic paper sample monitored under experimental conditions; observations entered only when recorded.</li>
                    <li><strong>Plastic:</strong> Conventional synthetic plastic sample monitored over the same period; not expected to visibly degrade in ~7 days.</li>
                    <li><strong>Organic Waste:</strong> Fresh biodegradable plant/food waste buried in soil for the ~7-day observation window.</li>
                </ul>
            </div>
            """
        )

        render_html(
            """
            <div class="bt-card">
                <div class="bt-card-title">Experimental Procedure (~7-Day Protocol)</div>
                <ol style="margin:0.3rem 0 0 0;padding-left:1.25rem;line-height:1.6;">
                    <li>Prepare labelled test samples for <strong>Paper</strong>, <strong>Plastic</strong>, and <strong>Organic Waste</strong>.</li>
                    <li>Record Day 1 baseline physical appearance, colour, texture, and initial mass (if weighed) plus photographs.</li>
                    <li>Bury the <strong>Organic Waste</strong> sample in soil; keep Paper and Plastic in their designated observation setups.</li>
                    <li>Inspect samples at scheduled intervals over ~7 days without disturbing results unnecessarily; log only verified observations.</li>
                    <li>Record environmental factors (temperature, moisture, microbial activity, soil conditions) whenever measured.</li>
                    <li>Compare recorded physical/mass changes and interpret within the context of a 7-day study vs long-term literature.</li>
                </ol>
            </div>
            """
        )

    with col_right:
        render_html(
            """
            <div class="bt-card-earth">
                <div class="bt-card-title">Environmental Factors Being Studied</div>
                <ul style="margin:0.3rem 0 0 0;padding-left:1.15rem;line-height:1.6;">
                    <li><strong>Temperature (°C):</strong> Influences enzymatic reaction rates and microbial metabolism in soil.</li>
                    <li><strong>Moisture (% / qualitative):</strong> Essential for hydrolysis and microbial transport across waste surfaces.</li>
                    <li><strong>Microbial Activity:</strong> Presence of fungi, bacteria, or soil fauna colonizing buried organic substrates.</li>
                    <li><strong>Soil Conditions:</strong> Texture, aeration, compaction, and organic richness supporting decomposition.</li>
                </ul>
            </div>
            """
        )

        render_html(
            f"""
            <div class="bt-card">
                <div class="bt-card-title">Saved Initial Experimental Conditions</div>
                <div style="font-size:0.92rem;line-height:1.6;">
                    <div><strong>Start Date:</strong> {config.get("start_date") or "<em>Not set yet</em>"}</div>
                    <div><strong>Observation Period:</strong> {config.get("duration_days") or "7"} days</div>
                    <div><strong>Location / Site:</strong> {config.get("location") or "<em>Not specified</em>"}</div>
                    <div><strong>Soil Type:</strong> {config.get("soil_type") or "<em>Not specified</em>"}</div>
                    <div><strong>Container / Setup:</strong> {config.get("container_setup") or "<em>Not specified</em>"}</div>
                    <div><strong>Team / Faculty Context:</strong> {config.get("researcher_names") or "<em>Not specified</em>"} {("— " + config.get("institution")) if config.get("institution") else ""}</div>
                </div>
            </div>
            """
        )

    # Editable Setup Configuration (works on active DB: Demo DB in Demo Mode, Real DB in Actual Mode)
    if not presentation_mode:
        section_lbl = (
            "Edit Demo Setup Conditions (Demo DB)"
            if demo_mode
            else "Edit Initial Experimental Conditions (Actual DB)"
        )
        render_section_header(section_lbl)
        with st.form("setup_config_form"):
            c1, c2 = st.columns(2)
            with c1:
                existing_start = (config.get("start_date") or "").strip()
                has_start = st.checkbox(
                    "Set / update experiment start date",
                    value=bool(existing_start),
                    help="Leave unchecked if the experiment start date has not been finalized yet.",
                )
                default_dt = date.today()
                if existing_start:
                    try:
                        default_dt = datetime.strptime(existing_start, "%Y-%m-%d").date()
                    except ValueError:
                        pass
                start_dt = st.date_input("Experiment Start Date", value=default_dt)
                duration_val = st.number_input(
                    "Observation Period (Days)",
                    min_value=1,
                    max_value=30,
                    value=int(config.get("duration_days") or 7),
                )
                location_val = st.text_input(
                    "Experiment Location / Environment",
                    value=config.get("location", ""),
                    placeholder="e.g., College Courtyard / Garden Plot",
                )
                soil_val = st.text_input(
                    "Soil Type & Depth (for buried organic waste)",
                    value=config.get("soil_type", ""),
                    placeholder="e.g., Moist loamy soil, ~10 cm depth",
                )
            with c2:
                container_val = st.text_input(
                    "Container / Plot Setup",
                    value=config.get("container_setup", ""),
                    placeholder="e.g., 3 labelled perforated pots / open soil bed",
                )
                researcher_val = st.text_input(
                    "Student / Team Name(s)",
                    value=config.get("researcher_names", ""),
                    placeholder="Optional",
                )
                institution_val = st.text_input(
                    "Department / Institution",
                    value=config.get("institution", ""),
                    placeholder="Optional (e.g., Dept. of Environmental Studies)",
                )
                objective_val = st.text_area(
                    "Project Objective",
                    value=config.get("objective", ""),
                    height=80,
                )

            submitted_cfg = st.form_submit_button("Save Conditions", type="primary")
            if submitted_cfg:
                update_config(
                    {
                        "start_date": start_dt.isoformat() if has_start else "",
                        "duration_days": str(int(duration_val)),
                        "location": location_val.strip(),
                        "soil_type": soil_val.strip(),
                        "container_setup": container_val.strip(),
                        "researcher_names": researcher_val.strip(),
                        "institution": institution_val.strip(),
                        "objective": objective_val.strip(),
                    },
                    demo_mode=demo_mode,
                )
                st.success(
                    "Saved to Demo database." if demo_mode else "Experimental setup saved to local database."
                )
                st.rerun()

    # Environmental Readings Entry, Edit & Log
    env_title = (
        "Environmental Factor Readings (Illustrative Simulated Demo Readings)"
        if demo_mode
        else "Environmental Factor Readings (Actual Measured Readings Only)"
    )
    render_section_header(env_title)
    if demo_mode:
        st.markdown(
            '<span class="bt-badge bt-badge-demo">SIMULATED / ILLUSTRATIVE DEMO READINGS</span> '
            "<span style='font-size:0.88rem;color:#475569;'>All readings below are editable illustrative values stored in the isolated demo database.</span>",
            unsafe_allow_html=True,
        )
    else:
        st.caption(
            "Enter temperature, moisture, microbial activity, and soil condition readings only when actually measured or observed. "
            "No synthetic sensor data is generated."
        )

    if not presentation_mode:
        with st.expander("➕ Add Environmental Reading", expanded=env_df.empty):
            with st.form("env_reading_form", clear_on_submit=True):
                ec1, ec2, ec3 = st.columns(3)
                with ec1:
                    env_day = st.number_input(
                        "Observation Day",
                        min_value=1,
                        max_value=max(7, int(config.get("duration_days") or 7)),
                        value=1,
                    )
                    env_date = st.date_input("Reading Date", value=date.today())
                    env_scope = st.selectbox("Applies To", ["All / General Setup"] + MATERIALS)
                with ec2:
                    has_temp = st.checkbox("Temperature measured (°C)", value=demo_mode)
                    temp_val = st.number_input(
                        "Temperature (°C)",
                        min_value=-10.0,
                        max_value=70.0,
                        value=26.5,
                        step=0.1,
                        disabled=not has_temp,
                    )
                    has_moist = st.checkbox("Moisture % measured", value=demo_mode)
                    moist_val = st.number_input(
                        "Moisture (%)",
                        min_value=0.0,
                        max_value=100.0,
                        value=52.0,
                        step=0.5,
                        disabled=not has_moist,
                    )
                with ec3:
                    moist_note = st.text_input(
                        "Qualitative Moisture Observation",
                        placeholder="e.g., Dry, Slightly damp, Moist soil",
                    )
                    microbial_note = st.text_input(
                        "Microbial Activity Observed",
                        placeholder="e.g., Visible white fungal threads / None observed",
                    )
                    soil_cond = st.text_input(
                        "Soil Condition",
                        placeholder="e.g., Loose, aerated, compacted, earthy odour",
                    )
                env_notes = st.text_input("Additional Notes", placeholder="Optional notes on weather or watering")

                if st.form_submit_button("Save Environmental Reading", type="primary"):
                    add_env_reading(
                        day_number=int(env_day),
                        reading_date=env_date.isoformat(),
                        material_scope=env_scope,
                        temperature_c=float(temp_val) if has_temp else None,
                        moisture_pct=float(moist_val) if has_moist else None,
                        moisture_note=moist_note,
                        microbial_activity=microbial_note,
                        soil_condition=soil_cond,
                        notes=env_notes,
                        demo_mode=demo_mode,
                    )
                    st.success("Environmental reading saved.")
                    st.rerun()

    if env_df.empty:
        st.info("No environmental readings have been entered yet. Add readings above whenever measurements are available.")
    else:
        display_env = env_df.copy()
        display_env["Source"] = "Simulated / Demo" if demo_mode else "Actual Measured"
        display_env = display_env.rename(
            columns={
                "id": "ID",
                "day_number": "Day",
                "reading_date": "Date",
                "material_scope": "Scope",
                "temperature_c": "Temp (°C)",
                "moisture_pct": "Moisture (%)",
                "moisture_note": "Moisture Note",
                "microbial_activity": "Microbial Activity",
                "soil_condition": "Soil Condition",
                "notes": "Notes",
            }
        )
        show_cols = [
            c
            for c in [
                "ID",
                "Source",
                "Day",
                "Date",
                "Scope",
                "Temp (°C)",
                "Moisture (%)",
                "Moisture Note",
                "Microbial Activity",
                "Soil Condition",
                "Notes",
            ]
            if c in display_env.columns
        ]
        st.dataframe(display_env[show_cols], width="stretch", hide_index=True)

        if not presentation_mode:
            with st.expander("✏️ Edit or Delete an Environmental Reading"):
                options = {
                    f"ID {int(r['id'])} — Day {int(r['day_number'])} ({r['reading_date']}) [{r['material_scope']}]": int(r["id"])
                    for _, r in env_df.iterrows()
                }
                selected_lbl = st.selectbox("Select reading to edit or delete", list(options.keys()))
                sel_id = options[selected_lbl]
                erow = env_df[env_df["id"] == sel_id].iloc[0]

                with st.form(f"edit_env_form_{sel_id}"):
                    ee1, ee2, ee3 = st.columns(3)
                    with ee1:
                        ed_day = st.number_input(
                            "Day",
                            min_value=1,
                            max_value=max(7, int(config.get("duration_days") or 7)),
                            value=int(erow["day_number"]),
                        )
                        try:
                            ed_dt_val = datetime.strptime(str(erow["reading_date"]), "%Y-%m-%d").date()
                        except ValueError:
                            ed_dt_val = date.today()
                        ed_date = st.date_input("Date", value=ed_dt_val)
                        scopes = ["All / General Setup"] + MATERIALS
                        s_idx = scopes.index(erow["material_scope"]) if erow["material_scope"] in scopes else 0
                        ed_scope = st.selectbox("Scope", scopes, index=s_idx)
                    with ee2:
                        has_t = pd.notna(erow["temperature_c"])
                        ed_has_t = st.checkbox("Temperature recorded (°C)", value=bool(has_t))
                        ed_temp = st.number_input(
                            "Temperature (°C)",
                            min_value=-10.0,
                            max_value=70.0,
                            value=float(erow["temperature_c"]) if has_t else 25.0,
                            step=0.1,
                            disabled=not ed_has_t,
                        )
                        has_m = pd.notna(erow["moisture_pct"])
                        ed_has_m = st.checkbox("Moisture % recorded", value=bool(has_m))
                        ed_moist = st.number_input(
                            "Moisture (%)",
                            min_value=0.0,
                            max_value=100.0,
                            value=float(erow["moisture_pct"]) if has_m else 50.0,
                            step=0.5,
                            disabled=not ed_has_m,
                        )
                    with ee3:
                        ed_mnote = st.text_input("Moisture Note", value=str(erow["moisture_note"] or ""))
                        ed_micro = st.text_input("Microbial Activity", value=str(erow["microbial_activity"] or ""))
                        ed_soil = st.text_input("Soil Condition", value=str(erow["soil_condition"] or ""))
                    ed_notes = st.text_input("Notes", value=str(erow["notes"] or ""))

                    eb1, eb2 = st.columns(2)
                    with eb1:
                        save_env = st.form_submit_button("Update Environmental Reading", type="primary")
                    with eb2:
                        del_env = st.form_submit_button("Delete Reading", type="secondary")

                    if save_env:
                        update_env_reading(
                            reading_id=sel_id,
                            day_number=int(ed_day),
                            reading_date=ed_date.isoformat(),
                            material_scope=ed_scope,
                            temperature_c=float(ed_temp) if ed_has_t else None,
                            moisture_pct=float(ed_moist) if ed_has_m else None,
                            moisture_note=ed_mnote,
                            microbial_activity=ed_micro,
                            soil_condition=ed_soil,
                            notes=ed_notes,
                            demo_mode=demo_mode,
                        )
                        st.success(f"Updated environmental reading #{sel_id}.")
                        st.rerun()

                    if del_env:
                        delete_env_reading(sel_id, demo_mode=demo_mode)
                        st.warning(f"Deleted environmental reading #{sel_id}.")
                        st.rerun()
