"""Module 5: Material Comparison page for BioTrace."""

from __future__ import annotations

import html

import pandas as pd
import streamlit as st

from utils.analytics import compute_all_summaries, get_biodegradation_status_text
from utils.constants import (
    LITERATURE_PROFILES,
    MATERIALS,
    MATERIAL_COLORS,
    REFERENCE_PHOTOS,
)
from utils.ui import (
    render_html,
    render_page_hero,
    render_reference_photo,
    render_section_header,
)


def render_comparison(
    obs_df: pd.DataFrame,
    demo_mode: bool = False,
) -> None:
    """Render Module 5: Material Comparison separating experimental, demo, and literature info."""
    render_page_hero(
        title="Material Comparison: Paper vs Plastic vs Organic Waste",
        subtitle="Comprehensive side-by-side comparison separating genuine experimental evidence, illustrative demonstration data, and literature-based science.",
        badge_text="Material Science & Results",
        demo_mode=demo_mode,
    )

    render_html(
        """
        <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:0.85rem;">
            <span class="bt-badge bt-badge-exp">Observed / Sample Records</span>
            <span class="bt-badge bt-badge-lit">Literature-Based Scientific Context</span>
        </div>
        """
    )

    summaries = compute_all_summaries(obs_df)
    data_badge = (
        '<span class="bt-badge bt-badge-sample">Sample Dataset</span>'
        if demo_mode
        else '<span class="bt-badge bt-badge-exp">Experimental Data</span>'
    )

    # Three complete material cards
    cols = st.columns(3)
    for idx, mat in enumerate(MATERIALS):
        s = summaries[mat]
        lit = LITERATURE_PROFILES[mat]
        accent = MATERIAL_COLORS[mat]

        if not obs_df.empty:
            sub = obs_df[obs_df["material"] == mat].sort_values("day_number")
        else:
            sub = pd.DataFrame()

        if sub.empty:
            obs_html = (
                "<p style='color:#64748B;font-size:0.9rem;margin:0.35rem 0;'>"
                "No observations logged in the active dataset yet.</p>"
            )
            phys_html = (
                "<p style='color:#64748B;font-size:0.9rem;margin:0.35rem 0;'>"
                "Awaiting daily physical change entries.</p>"
            )
        else:
            obs_bullets = []
            for _, r in sub.iterrows():
                mass_bit = f" | Mass: {r['mass_grams']:.2f}g" if pd.notna(r["mass_grams"]) else ""
                obs_bullets.append(
                    f"<li><strong>Day {int(r['day_number'])}</strong> ({html.escape(str(r['observation_date']))}): "
                    f"{html.escape(str(r['physical_appearance'] or r['remarks'] or r['change_level']))}"
                    f"{html.escape(mass_bit)}</li>"
                )
            obs_html = (
                "<ul style='margin:0.25rem 0 0.55rem 0;padding-left:1.1rem;font-size:0.86rem;line-height:1.45;'>"
                + "".join(obs_bullets)
                + "</ul>"
            )

            colours = [
                str(x).strip() for x in sub["colour_change"].dropna().tolist() if str(x).strip()
            ]
            textures = [
                str(x).strip() for x in sub["texture_change"].dropna().tolist() if str(x).strip()
            ]
            colour_txt = (
                " → ".join(dict.fromkeys(colours[:3]))
                if len(colours) > 2
                else ("; ".join(dict.fromkeys(colours)) or "Not specified")
            )
            texture_txt = (
                " → ".join(dict.fromkeys(textures[:3]))
                if len(textures) > 2
                else ("; ".join(dict.fromkeys(textures)) or "Not specified")
            )
            days_str = ", ".join(f"D{d}" for d in s["days_recorded"])
            mass_txt = (
                f"{s['initial_mass_g']:.2f}g → {s['latest_mass_g']:.2f}g ({s['mass_change_pct']:+.2f}%)"
                if s["mass_change_pct"] is not None
                else (
                    f"{s['initial_mass_g']:.2f}g (Day {s['initial_mass_day']})"
                    if s["mass_count"] == 1
                    else "Not measured"
                )
            )
            phys_html = (
                f'<div style="font-size:0.87rem;line-height:1.5;margin-bottom:0.55rem;">'
                f'<div><strong>Days Recorded:</strong> {html.escape(days_str)}</div>'
                f'<div><strong>Latest Entry:</strong> Day {s["latest_day"]} ({html.escape(str(s["latest_date"]))})</div>'
                f'<div><strong>Latest Appearance:</strong> {html.escape(str(s["latest_appearance"] or "Not specified"))}</div>'
                f'<div><strong>Mass Tracking:</strong> {html.escape(mass_txt)}</div>'
                f'<div><strong>Colour Trajectory:</strong> {html.escape(colour_txt)}</div>'
                f'<div><strong>Texture Trajectory:</strong> {html.escape(texture_txt)}</div>'
                f'<div><strong>Latest Change Level:</strong> {html.escape(str(s["latest_change_level"]))}</div>'
                f"</div>"
            )

        findings_text = get_biodegradation_status_text(s, demo_mode=demo_mode)

        with cols[idx]:
            render_html(
                f"""
                <div class="bt-card" style="border-top:5px solid {accent};">
                    <div class="bt-card-title" style="font-size:1.15rem;">{html.escape(mat.upper())}</div>
                    <div style="margin:0.5rem 0 0.25rem 0;">
                        <span class="bt-badge bt-badge-lit">Literature: Initial Characteristics</span>
                    </div>
                    <p style="font-size:0.87rem;color:#334155;margin-bottom:0.55rem;">
                        {html.escape(lit['initial_characteristics'])}<br/>
                        <strong>Composition:</strong> {html.escape(lit['composition'])}
                    </p>
                    <div style="margin:0.5rem 0 0.25rem 0;">
                        {data_badge} <strong>Day-Wise Observations</strong>
                    </div>
                    {obs_html}
                    <div style="margin:0.55rem 0 0.25rem 0;">
                        <strong>Observed Physical Changes</strong>
                    </div>
                    {phys_html}
                    <div style="margin:0.55rem 0 0.25rem 0;">
                        <strong>{"Sample Summary Findings" if demo_mode else "Experimental Findings"}</strong>
                    </div>
                    <p style="font-size:0.87rem;color:#1E293B;background:#F8FAFC;padding:0.55rem;border-radius:8px;margin-bottom:0.55rem;">
                        {html.escape(findings_text)}
                    </p>
                    <div style="margin:0.5rem 0 0.25rem 0;">
                        <span class="bt-badge bt-badge-lit">Literature: Biodegradation Behaviour</span>
                    </div>
                    <p style="font-size:0.86rem;color:#334155;margin-bottom:0.5rem;">
                        {html.escape(lit['biodegradation_behaviour'])}
                    </p>
                    <div style="margin:0.5rem 0 0.25rem 0;">
                        <span class="bt-badge bt-badge-lit">Literature: Scientific Explanation</span>
                    </div>
                    <p style="font-size:0.85rem;color:#475569;margin-bottom:0;">
                        {html.escape(lit['scientific_explanation'])}
                    </p>
                </div>
                """
            )

            # Reference photographs for material context (clearly separated from actual trial captures)
            refs = REFERENCE_PHOTOS.get(mat, [])
            if refs:
                with st.container(border=True):
                    st.caption("Reference Photographs (Material Context — Not Experimental Capture)")
                    r_cols = st.columns(2)
                    # Show baseline material and soil/change reference photo
                    pick = [refs[0], refs[-1]] if len(refs) > 1 else [refs[0]]
                    for r_idx, ref_item in enumerate(pick):
                        with r_cols[r_idx]:
                            render_reference_photo(
                                ref_item["filename"],
                                ref_item["caption"],
                                tag=ref_item["stage"],
                            )

    # Complete Structured Comparison Table
    render_section_header("Complete Comparison Table: Paper vs Plastic vs Organic Waste")
    if demo_mode:
        st.caption("Active data source: Sample Dataset (comparison metrics alongside published literature timelines).")
    else:
        st.caption("Active data source: Actual Experiment (comparison metrics alongside published literature timelines).")

    table_rows = []
    for mat in MATERIALS:
        s = summaries[mat]
        lit = LITERATURE_PROFILES[mat]
        table_rows.append(
            {
                "Material": mat,
                "Days Logged": len(s["days_recorded"]),
                "Latest Change Level": s["latest_change_level"] or "Not recorded",
                "Mass Change": (
                    f"{s['mass_change_pct']:+.2f}% ({s['initial_mass_g']:.1f}g → {s['latest_mass_g']:.1f}g)"
                    if s["mass_change_pct"] is not None
                    else ("Single point only" if s["mass_count"] == 1 else "Not measured")
                ),
                "Biodegradability (Literature)": lit["biodegradability"],
                "Expected in ~7 Days (Literature)": lit["expected_7day"],
                "Full Timeframe (Literature)": lit["long_term_timeframe"],
            }
        )
    st.dataframe(pd.DataFrame(table_rows), width="stretch", hide_index=True)
