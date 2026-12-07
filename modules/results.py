"""Module 7: Results & Conclusion page for BioTrace."""

from __future__ import annotations

import html
from typing import Dict

import pandas as pd
import plotly.express as px
import streamlit as st

from utils.analytics import (
    compute_all_summaries,
    compute_experiment_status,
    get_biodegradation_status_text,
    get_change_score_series,
)
from utils.constants import (
    LITERATURE_PROFILES,
    LITERATURE_REFERENCES,
    MATERIALS,
    MATERIAL_COLORS,
    REFERENCE_PHOTOS,
)
from utils.database import resolve_photo_path
from utils.export import generate_pdf_report, observations_to_csv_bytes
from utils.ui import (
    render_html,
    render_page_hero,
    render_reference_photo,
    render_section_header,
)


def render_results(
    config: Dict[str, str],
    obs_df: pd.DataFrame,
    env_df: pd.DataFrame,
    photos_df: pd.DataFrame,
    demo_mode: bool = False,
) -> None:
    """Render Module 7: Results and Conclusion."""
    render_page_hero(
        title="Results, Discussion & Conclusion",
        subtitle=(
            "Complete 7-day synthesis dynamically built from the active demonstration dataset, paired with literature context."
            if demo_mode
            else "Automated synthesis generated directly from recorded experimental observations, paired with literature context beyond 7 days."
        ),
        badge_text="Final Report View",
        demo_mode=demo_mode,
    )

    summaries = compute_all_summaries(obs_df)
    status_text = compute_experiment_status(config, obs_df, demo_mode=demo_mode)
    dataset_label = (
        "Sample Dataset (7-Day)"
        if demo_mode
        else "Actual Recorded Experiment"
    )

    # Export bar at top for faculty demonstration convenience
    exp1, exp2, _ = st.columns([1, 1, 2])
    with exp1:
        pdf_bytes = generate_pdf_report(config, obs_df, env_df, summaries, demo_mode=demo_mode)
        st.download_button(
            label="📄 Download PDF Summary Report",
            data=pdf_bytes,
            file_name="BioTrace_Experiment_Report.pdf",
            mime="application/pdf",
            width="stretch",
        )
    with exp2:
        csv_bytes = observations_to_csv_bytes(obs_df)
        st.download_button(
            label="📊 Download Observations CSV",
            data=csv_bytes,
            file_name="BioTrace_Observations.csv",
            mime="text/csv",
            width="stretch",
        )

    # 1. Summary of the 7-Day Study / Experiment
    render_section_header("1. Summary of Experiment")
    render_html(
        f"""
        <div class="bt-card">
            <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:0.75rem;font-size:0.93rem;">
                <div><strong>Active Dataset:</strong><br/>{html.escape(dataset_label)}</div>
                <div><strong>Project Title:</strong><br/>{html.escape(config.get("project_title") or "")}</div>
                <div><strong>Start Date:</strong><br/>{html.escape((config.get("start_date") or "").strip() or "Not set yet")}</div>
                <div><strong>Observation Window:</strong><br/>~{html.escape(str(config.get("duration_days") or 7))} days</div>
                <div><strong>Status:</strong><br/>{html.escape(status_text)}</div>
                <div><strong>Records Logged:</strong><br/>{len(obs_df)} observation(s) • {len(photos_df)} photo(s) • {len(env_df)} env reading(s)</div>
            </div>
        </div>
        """
    )

    # 2. Material-Wise Findings
    render_section_header("2. Material-Wise Findings")
    f_cols = st.columns(3)
    for idx, mat in enumerate(MATERIALS):
        s = summaries[mat]
        accent = MATERIAL_COLORS[mat]
        with f_cols[idx]:
            if s["count"] == 0:
                finding_body = (
                    "<p style='color:#64748B;font-size:0.9rem;'>"
                    "No observations recorded for this material yet. Findings will appear automatically once entered."
                    "</p>"
                )
            else:
                days_txt = ", ".join(f"Day {d}" for d in s["days_recorded"])
                mass_txt = (
                    f"{s['initial_mass_g']:.2f} g (Day {s['initial_mass_day']}) → "
                    f"{s['latest_mass_g']:.2f} g (Day {s['latest_mass_day']}) [{s['mass_change_pct']:+.2f}%]"
                    if s["mass_change_pct"] is not None
                    else (
                        f"Single measurement: {s['initial_mass_g']:.2f} g (Day {s['initial_mass_day']})"
                        if s["mass_count"] == 1
                        else "Not measured"
                    )
                )
                status_txt = get_biodegradation_status_text(s, demo_mode=demo_mode)
                finding_body = (
                    f'<div style="font-size:0.9rem;line-height:1.55;">'
                    f'<div style="margin-bottom:0.2rem;"><strong>Days Recorded:</strong> {s["count"]} ({html.escape(days_txt)})</div>'
                    f'<div style="margin-bottom:0.2rem;"><strong>Latest Entry:</strong> Day {s["latest_day"]} ({html.escape(str(s["latest_date"]))})</div>'
                    f'<div style="margin-bottom:0.2rem;"><strong>Latest Appearance:</strong> {html.escape(s["latest_appearance"] or "Not specified")}</div>'
                    f'<div style="margin-bottom:0.2rem;"><strong>Latest Colour / Texture:</strong> {html.escape(s["latest_colour"] or "-")} / {html.escape(s["latest_texture"] or "-")}</div>'
                    f'<div style="margin-bottom:0.2rem;"><strong>Mass Tracking:</strong> {html.escape(mass_txt)}</div>'
                    f'<div style="margin-top:0.5rem;padding:0.55rem;background:#F4F9F5;border-radius:8px;color:#1E293B;">'
                    f'{html.escape(status_txt)}'
                    f"</div>"
                    f"</div>"
                )
            render_html(
                f"""
                <div class="bt-card" style="border-top:5px solid {accent};min-height:265px;">
                    <div class="bt-card-title">{html.escape(mat)}</div>
                    {finding_body}
                </div>
                """
            )

            # Display actual uploaded photo only in Actual Experiment Mode when present;
            # otherwise show clearly labelled local reference material photograph.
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
                refs = REFERENCE_PHOTOS.get(mat, [])
                if refs:
                    ref_item = refs[-1]
                    with st.container(border=True):
                        render_reference_photo(
                            ref_item["filename"],
                            ref_item["caption"],
                            tag="Material Reference (Not Experimental Capture)",
                        )

    # 3. Graphical Comparisons
    render_section_header("3. Graphical Comparisons")
    if obs_df.empty:
        st.info("Graphical comparisons will render once observations are present in the active dataset.")
    else:
        gc1, gc2 = st.columns(2)
        with gc1:
            scored = get_change_score_series(obs_df)
            assessed = scored[scored["change_score"].notna()]
            if not assessed.empty:
                fig_res = px.line(
                    assessed.sort_values(["day_number", "observation_date"]),
                    x="day_number",
                    y="change_score",
                    color="material",
                    markers=True,
                    color_discrete_map=MATERIAL_COLORS,
                    hover_data=["observation_date", "change_level", "physical_appearance"],
                    title="Physical Change Progression Over 7 Days",
                )
                fig_res.update_xaxes(dtick=1, title="Observation Day")
                fig_res.update_yaxes(
                    tickvals=[0, 1, 2, 3],
                    ticktext=["0: None", "1: Slight", "2: Moderate", "3: Significant"],
                    range=[-0.25, 3.35],
                    title="Observed Change Level",
                )
                fig_res.update_layout(plot_bgcolor="white", paper_bgcolor="white", height=360)
                st.plotly_chart(fig_res, width="stretch")
            else:
                st.info("Change levels not yet assessed.")

        with gc2:
            pct_rows = [
                {
                    "Material": m,
                    "Mass Reduction (%)": summaries[m]["mass_change_pct"],
                }
                for m in MATERIALS
                if summaries[m]["mass_change_pct"] is not None
            ]
            if pct_rows:
                pct_comp_df = pd.DataFrame(pct_rows)
                fig_pct = px.bar(
                    pct_comp_df,
                    x="Material",
                    y="Mass Reduction (%)",
                    color="Material",
                    color_discrete_map=MATERIAL_COLORS,
                    text="Mass Reduction (%)",
                    title="Measured Mass Reduction (%) Comparison",
                )
                fig_pct.update_traces(texttemplate="%{text:.2f}%", textposition="outside")
                fig_pct.update_layout(
                    plot_bgcolor="white",
                    paper_bgcolor="white",
                    showlegend=False,
                    height=360,
                )
                st.plotly_chart(fig_pct, width="stretch")
            else:
                counts_df = pd.DataFrame(
                    [{"Material": m, "Observations": summaries[m]["count"]} for m in MATERIALS]
                )
                fig_cnt = px.bar(
                    counts_df,
                    x="Material",
                    y="Observations",
                    color="Material",
                    color_discrete_map=MATERIAL_COLORS,
                    title="Observations Logged per Material",
                )
                fig_cnt.update_layout(
                    plot_bgcolor="white", paper_bgcolor="white", showlegend=False, height=360
                )
                st.plotly_chart(fig_cnt, width="stretch")

    # 4. Important Observations & 5. Environmental Implications
    c_obs, c_imp = st.columns(2)
    with c_obs:
        render_section_header("4. Important Observations")
        if obs_df.empty:
            st.info("No observations present in the active dataset yet.")
        else:
            highlights = []
            for mat in MATERIALS:
                s = summaries[mat]
                if s["count"] == 0:
                    highlights.append(f"- **{mat}:** No observations recorded yet.")
                else:
                    highlights.append(
                        f"- **{mat}:** {s['count']} record(s) up to Day {s['latest_day']} "
                        f"— *{s['latest_change_level']}*"
                        + (
                            f" ({s['mass_change_pct']:+.2f}% mass change)."
                            if s["mass_change_pct"] is not None
                            else "."
                        )
                    )
            if not env_df.empty:
                t_vals = env_df["temperature_c"].dropna()
                m_vals = env_df["moisture_pct"].dropna()
                env_bits = []
                if not t_vals.empty:
                    env_bits.append(f"temperature {t_vals.min():.1f}–{t_vals.max():.1f} °C")
                if not m_vals.empty:
                    env_bits.append(f"moisture {m_vals.min():.1f}–{m_vals.max():.1f}%")
                if env_bits:
                    highlights.append(
                        f"- **Environmental Conditions ({'Sample Dataset' if demo_mode else 'Measured'}):** "
                        f"{', '.join(env_bits)} across {len(env_df)} reading(s)."
                    )
            st.markdown("\n".join(highlights))

    with c_imp:
        render_section_header("5. Environmental Implications")
        st.markdown(
            """
            - **Urgency of Waste Segregation:** Because organic waste begins decomposing rapidly in soil while paper degrades slowly and plastics remain virtually unchanged in 7 days, mixing all waste into landfills prevents clean recovery.
            - **Composting Over Landfilling:** Diverting organic scraps to aerobic composting turns rapidly degrading biomass into nutrient-rich humus and curbs landfill methane emissions.
            - **Reducing Single-Use Plastics:** Even short observation periods highlight why persistent synthetic polymers accumulate across land and aquatic ecosystems (SDGs 12, 14, and 15).
            """
        )

    # 6. Experimental Limitations & 7. Final Conclusion
    render_section_header("6. Experimental Limitations")
    st.markdown(
        """
        - **Short Observation Duration (~7 Days):** One week captures only early softening and microbial colonization in organic waste, not full composting or the multi-week/multi-decade timeframes of paper and plastic.
        - **Visible Deterioration ≠ Complete Biological Decomposition:** Surface softening, browning, tearing, or mass loss from drying does **not** equal complete biological mineralization into $\\text{CO}_2$, water, and stable humus.
        - **Uncontrolled Ambient Factors:** Natural variations in moisture, temperature, and native soil microbial density influence degradation speed.
        - **Gravimetric Moisture Effects:** Changes in sample weight over 7 days partly reflect water evaporation or humidity absorption (as seen when paper absorbs ambient moisture), not solely polymer breakdown.
        """
    )

    render_section_header("7. Final Conclusion")
    if obs_df.empty:
        st.warning(
            "Conclusion pending: No observations exist in the active dataset yet. "
            + (
                "Load demonstration data from the sidebar or switch to Actual Experiment Mode after recording entries."
                if demo_mode
                else "Record daily observations for Organic Waste, Paper, and Plastic to generate an evidence-based conclusion."
            )
        )
    else:
        recorded_mats = [m for m in MATERIALS if summaries[m]["count"] > 0]
        missing_mats = [m for m in MATERIALS if summaries[m]["count"] == 0]
        header_note = (
            "<strong>Sample Dataset Summary:</strong>"
            if demo_mode
            else "<strong>Experimental Conclusion:</strong>"
        )
        conclusion_parts = [
            f"<div style='margin-bottom:0.4rem;'>{header_note} Across <strong>{len(obs_df)} observation(s)</strong> covering {', '.join(recorded_mats)}:</div>"
        ]
        for mat in recorded_mats:
            conclusion_parts.append(
                f"<div style='margin-bottom:0.25rem;'>• <strong>{html.escape(mat)}:</strong> "
                f"{html.escape(get_biodegradation_status_text(summaries[mat], demo_mode=demo_mode))}</div>"
            )
        if missing_mats:
            conclusion_parts.append(
                f"<div style='margin-bottom:0.25rem;'>• <strong>Pending Materials:</strong> {', '.join(missing_mats)} have no entries yet.</div>"
            )
        conclusion_parts.append(
            "<div style='margin-top:0.4rem;'>• <strong>Scientific Integrity Statement:</strong> Neither <strong>Plastic</strong> nor <strong>Paper</strong> "
            "has completely biodegraded within 7 days, and visible physical softening or fragmentation of <strong>Organic Waste</strong> "
            "represents <em>partial early-stage decomposition</em> rather than complete mineralization.</div>"
        )
        render_html(
            "<div class='bt-card' style='border-left:6px solid #1B4332;line-height:1.6;'>"
            + "".join(conclusion_parts)
            + "</div>"
        )

    # 8. Beyond the 7-Day Observation Period (External Literature)
    render_section_header("Beyond the 7-Day Observation Period")
    render_html(
        """
        <div class="bt-card-earth">
            <span class="bt-badge bt-badge-lit">EXTERNAL LITERATURE RESEARCH — NOT EXPERIMENTAL OR DEMO RESULTS</span>
            <p style="margin-top:0.55rem;margin-bottom:0.5rem;">
                A 7-day observation window is far shorter than complete biodegradation timelines for most materials.
                <strong>Paper</strong> and <strong>Plastic</strong> require substantially longer observation periods under
                appropriate moisture, microbial, or weathering conditions.
            </p>
        </div>
        """
    )

    lit_cols = st.columns(3)
    for idx, mat in enumerate(MATERIALS):
        lit = LITERATURE_PROFILES[mat]
        with lit_cols[idx]:
            render_html(
                f"""
                <div class="bt-card">
                    <div class="bt-card-title">{html.escape(mat)} (Literature Context)</div>
                    <p style="font-size:0.89rem;"><strong>Expected ~7-Day Behaviour:</strong><br/>{html.escape(lit['expected_7day'])}</p>
                    <p style="font-size:0.89rem;"><strong>Long-Term Decomposition Estimate:</strong><br/>{html.escape(lit['long_term_timeframe'])}</p>
                    <p style="font-size:0.82rem;color:#64748B;margin-bottom:0;"><strong>Reference:</strong> {html.escape(lit['source'])}</p>
                </div>
                """
            )

    with st.expander("📚 Literature References Cited"):
        for ref in LITERATURE_REFERENCES:
            st.markdown(f"- **{ref['title']}** — {ref['detail']} ([Source]({ref['url']}))")
