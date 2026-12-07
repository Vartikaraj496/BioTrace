"""Module 6: Environmental Impact & SDG Connections page for BioTrace."""

from __future__ import annotations

import html

import streamlit as st

from utils.constants import SDG_CONNECTIONS
from utils.ui import render_html, render_page_hero, render_section_header


def render_impact() -> None:
    """Render Module 6: Environmental Impact."""
    render_page_hero(
        title="Environmental Impact & Sustainable Waste Management",
        subtitle="Connecting short-term waste biodegradation observations to ecological health, composting, and UN Sustainable Development Goals.",
        badge_text="EVS Educational Framework",
    )

    c1, c2 = st.columns(2)
    with c1:
        render_html(
            """
            <div class="bt-card">
                <div class="bt-card-title">1. Environmental Effects of Plastic Accumulation</div>
                <ul style="margin:0.3rem 0 0 0;padding-left:1.2rem;line-height:1.6;">
                    <li><strong>Long-Term Persistence:</strong> Conventional petroleum plastics resist enzymatic breakdown and persist in soil and waterways for decades to centuries.</li>
                    <li><strong>Microplastic Fragmentation:</strong> UV radiation and mechanical abrasion break plastics into microplastics (&lt;5 mm) that enter soil food webs and aquatic organisms.</li>
                    <li><strong>Soil & Drainage Disruption:</strong> Buried plastic films reduce soil permeability, impede root aeration, and clog urban stormwater drains.</li>
                    <li><strong>Wildlife & Marine Harm:</strong> Ingestion and entanglement pose severe physical and chemical hazards to terrestrial and marine species.</li>
                </ul>
            </div>
            """
        )

        render_html(
            """
            <div class="bt-card">
                <div class="bt-card-title">3. Importance of Composting</div>
                <ul style="margin:0.3rem 0 0 0;padding-left:1.2rem;line-height:1.6;">
                    <li><strong>Methane Reduction:</strong> Aerobic composting prevents organic waste from decomposing anaerobically in mixed landfills, cutting methane (CH₄) emissions.</li>
                    <li><strong>Nutrient Recovery:</strong> Converts kitchen scraps and garden residues into stable humus rich in nitrogen, phosphorus, potassium, and beneficial microbes.</li>
                    <li><strong>Soil Health & Water Retention:</strong> Improves soil structure, boosts microbial diversity, and reduces reliance on synthetic chemical fertilizers.</li>
                </ul>
            </div>
            """
        )

    with c2:
        render_html(
            """
            <div class="bt-card">
                <div class="bt-card-title">2. Advantages of Biodegradable Waste</div>
                <ul style="margin:0.3rem 0 0 0;padding-left:1.2rem;line-height:1.6;">
                    <li><strong>Natural Circularity:</strong> Plant-derived organic matter and uncoated cellulose can be broken down by native bacteria, fungi, and earthworms.</li>
                    <li><strong>Lower Persistent Burden:</strong> Unlike synthetic polymers, biodegradable substrates re-enter natural biogeochemical carbon and nitrogen cycles.</li>
                    <li><strong>Reduced Landfill Volume:</strong> Diverting wet organic waste (~40–55% of typical municipal waste) extends landfill lifespan and lowers leachate toxicity.</li>
                </ul>
            </div>
            """
        )

        render_html(
            """
            <div class="bt-card-earth">
                <div class="bt-card-title">4. Sustainable Waste Management & Reducing Single-Use Plastics</div>
                <ul style="margin:0.3rem 0 0 0;padding-left:1.2rem;line-height:1.6;">
                    <li><strong>Source Segregation:</strong> Separating wet (organic), dry recyclable (clean paper/plastic), and hazardous waste is essential for effective recovery.</li>
                    <li><strong>Follow the 5Rs:</strong> Refuse single-use plastics, Reduce packaging, Reuse durable items, Recycle sorted materials, and Rot (compost) organics.</li>
                    <li><strong>Why Curb Single-Use Plastics:</strong> Single-use bags, cutlery, and wrappers are used for minutes yet persist for generations.</li>
                </ul>
            </div>
            """
        )

    render_section_header("Connections to UN Sustainable Development Goals (SDGs)")

    sdg_cols = st.columns(4)
    for idx, sdg in enumerate(SDG_CONNECTIONS):
        with sdg_cols[idx]:
            render_html(
                f"""
                <div class="bt-sdg-card" style="border-top:6px solid {sdg['color']};">
                    <div style="font-size:0.82rem;font-weight:700;color:{sdg['color']};letter-spacing:0.04em;">
                        {html.escape(sdg['number'])}
                    </div>
                    <div style="font-size:1.02rem;font-weight:700;color:#1E293B;margin:0.2rem 0 0.5rem 0;">
                        {html.escape(sdg['title'])}
                    </div>
                    <p style="font-size:0.88rem;color:#334155;margin-bottom:0.55rem;">
                        {html.escape(sdg['summary'])}
                    </p>
                    <div style="font-size:0.84rem;color:#1B4332;background:#F4F9F5;padding:0.55rem;border-radius:8px;">
                        <strong>Project Link:</strong> {html.escape(sdg['project_link'])}
                    </div>
                </div>
                """
            )
