"""BioTrace – Biodegradation Monitoring and Analysis System (Streamlit Entry Point)."""

from __future__ import annotations

import streamlit as st

from modules.analytics_page import render_analytics
from modules.comparison import render_comparison
from modules.home import render_home
from modules.impact import render_impact
from modules.results import render_results
from modules.setup import render_setup
from modules.tracker import render_tracker
from utils.analytics import compute_all_summaries
from utils.database import (
    clear_demo_data,
    get_config,
    get_env_readings_df,
    get_observations_df,
    get_photos_df,
    init_db,
    load_demo_data,
    reset_all_experimental_data,
    reset_demo_data,
)
from utils.export import (
    env_readings_to_csv_bytes,
    generate_pdf_report,
    observations_to_csv_bytes,
)
from utils.ui import get_logo_svg, load_css, render_html

st.set_page_config(
    page_title="BioTrace — Biodegradation Monitoring & Analysis",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

NAV_MODULES = [
    "🏠 Home / Overview",
    "🧪 Experiment Setup",
    "📝 Daily Observation Tracker",
    "📊 Data Analytics",
    "⚖️ Material Comparison",
    "🌍 Environmental Impact",
    "📑 Results & Conclusion",
]

MODE_DEMO = "🧪 Demo Mode (Illustrative)"
MODE_ACTUAL = "🔬 Actual Experiment Mode"


def main() -> None:
    init_db()

    if "presentation_mode" not in st.session_state:
        st.session_state["presentation_mode"] = False
    if "demo_mode" not in st.session_state:
        # Open in presentation-ready Demo Mode by default; actual DB remains completely separate
        st.session_state["demo_mode"] = True
    if "selected_page" not in st.session_state:
        st.session_state["selected_page"] = NAV_MODULES[0]

    with st.sidebar:
        logo_svg = get_logo_svg()
        render_html(
            f"""
            <div style="display:flex;align-items:center;gap:12px;padding:0.35rem 0 0.75rem 0;border-bottom:1px solid rgba(255,255,255,0.15);margin-bottom:0.85rem;">
                <div style="width:48px;height:48px;flex-shrink:0;">{logo_svg.replace('width="120"', 'width="48"').replace('height="120"', 'height="48"')}</div>
                <div>
                    <div style="font-size:1.25rem;font-weight:700;color:#FFFFFF;line-height:1.15;">BioTrace</div>
                    <div style="font-size:0.75rem;color:#B7E4C7;line-height:1.25;">Biodegradation Monitoring & Analysis System</div>
                </div>
            </div>
            """
        )

        selected_page = st.radio(
            "Navigation",
            NAV_MODULES,
            key="selected_page",
            label_visibility="collapsed",
        )

        st.markdown("---")
        st.markdown("**Presentation Display**")
        presentation_mode = st.toggle(
            "Presentation Mode",
            value=st.session_state["presentation_mode"],
            help="Clean faculty-demo view: enlarges cards/typography and hides editing forms.",
        )
        st.session_state["presentation_mode"] = presentation_mode

        st.markdown("---")
        st.markdown("### Demo Data Management")
        if st.session_state["demo_mode"]:
            st.markdown(
                '<span class="bt-badge bt-badge-demo">DEMONSTRATION DATA ACTIVE</span>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<span class="bt-badge bt-badge-exp">ACTUAL EXPERIMENT ACTIVE</span>',
                unsafe_allow_html=True,
            )

        selected_mode = st.radio(
            "Active Data Source",
            [MODE_DEMO, MODE_ACTUAL],
            index=0 if st.session_state["demo_mode"] else 1,
            help="Switch safely between isolated 7-day demonstration data and genuine experimental records.",
        )
        demo_mode = selected_mode == MODE_DEMO
        st.session_state["demo_mode"] = demo_mode

        dc1, dc2 = st.columns(2)
        with dc1:
            if st.button("Load Demo", width="stretch", help="Load 7-day demonstration dataset into Demo DB"):
                load_demo_data()
                st.session_state["demo_mode"] = True
                st.rerun()
        with dc2:
            if st.button("Edit Demo", width="stretch", help="Open Daily Observation Tracker in editable Demo Mode"):
                st.session_state["demo_mode"] = True
                st.session_state["presentation_mode"] = False
                st.session_state["selected_page"] = NAV_MODULES[2]
                st.rerun()

        dc3, dc4 = st.columns(2)
        with dc3:
            if st.button("Reset Demo", width="stretch", help="Restore demonstration data to original 7-day sample values"):
                reset_demo_data()
                st.session_state["demo_mode"] = True
                st.rerun()
        with dc4:
            if st.button("Clear Demo", width="stretch", help="Clear demonstration database only (Actual data untouched)"):
                clear_demo_data()
                st.rerun()

    load_css(presentation_mode=presentation_mode)

    # Load from completely separate SQLite DBs: biotrace_demo.db vs biotrace.db
    config = get_config(demo_mode=demo_mode)
    obs_df = get_observations_df(demo_mode=demo_mode)
    env_df = get_env_readings_df(demo_mode=demo_mode)
    photos_df = get_photos_df(demo_mode=demo_mode)
    summaries = compute_all_summaries(obs_df)

    # Sidebar exports & actual-experiment reset controls
    with st.sidebar:
        st.markdown("---")
        st.markdown("**Export Reports**")
        file_prefix = "BioTrace_Demo" if demo_mode else "BioTrace_Actual"
        st.download_button(
            label="⬇️ Observations (CSV)",
            data=observations_to_csv_bytes(obs_df),
            file_name=f"{file_prefix}_Observations.csv",
            mime="text/csv",
            width="stretch",
        )
        st.download_button(
            label="⬇️ Env Readings (CSV)",
            data=env_readings_to_csv_bytes(env_df),
            file_name=f"{file_prefix}_Environmental_Readings.csv",
            mime="text/csv",
            width="stretch",
        )
        st.download_button(
            label="⬇️ Summary Report (PDF)",
            data=generate_pdf_report(config, obs_df, env_df, summaries, demo_mode=demo_mode),
            file_name=f"{file_prefix}_Summary_Report.pdf",
            mime="application/pdf",
            width="stretch",
        )

        if not presentation_mode and not demo_mode:
            st.markdown("---")
            with st.expander("🗑️ Reset Actual Experiment Data"):
                st.caption("Permanently clears genuine user observations, photos, readings, and setup metadata.")
                confirm_chk = st.checkbox("I confirm permanent deletion", key="reset_confirm_chk")
                confirm_txt = st.text_input("Type RESET to confirm", key="reset_confirm_txt")
                if st.button("Clear Actual Records", type="secondary", width="stretch"):
                    if confirm_chk and confirm_txt.strip().upper() == "RESET":
                        reset_all_experimental_data()
                        st.success("All actual experimental records have been cleared.")
                        st.rerun()
                    else:
                        st.error("Check the confirmation box and type RESET to proceed.")

    if selected_page == NAV_MODULES[0]:
        render_home(config, obs_df, env_df, photos_df, demo_mode=demo_mode)
    elif selected_page == NAV_MODULES[1]:
        render_setup(config, env_df, demo_mode=demo_mode, presentation_mode=presentation_mode)
    elif selected_page == NAV_MODULES[2]:
        render_tracker(config, obs_df, photos_df, demo_mode=demo_mode, presentation_mode=presentation_mode)
    elif selected_page == NAV_MODULES[3]:
        render_analytics(config, obs_df, env_df, demo_mode=demo_mode)
    elif selected_page == NAV_MODULES[4]:
        render_comparison(obs_df, demo_mode=demo_mode)
    elif selected_page == NAV_MODULES[5]:
        render_impact()
    elif selected_page == NAV_MODULES[6]:
        render_results(config, obs_df, env_df, photos_df, demo_mode=demo_mode)


if __name__ == "__main__":
    main()
