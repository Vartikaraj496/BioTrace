"""Module 3: Daily Observation Tracker & Photo Gallery for BioTrace."""

from __future__ import annotations

from datetime import date, datetime
import html
from typing import Dict

import pandas as pd
import streamlit as st

from utils.constants import CHANGE_LEVELS, MATERIALS, REFERENCE_PHOTOS
from utils.database import (
    add_observation,
    delete_observation,
    delete_photo,
    replace_photo,
    resolve_photo_path,
    save_uploaded_photo,
    update_observation,
)
from utils.ui import (
    render_html,
    render_page_hero,
    render_reference_photo,
    render_section_header,
)


def render_tracker(
    config: Dict[str, str],
    obs_df: pd.DataFrame,
    photos_df: pd.DataFrame,
    demo_mode: bool = False,
    presentation_mode: bool = False,
) -> None:
    """Render Module 3: Daily Observation Tracker."""
    render_page_hero(
        title="Daily Observation Tracker & Photo Log",
        subtitle=(
            "View, edit, add, or replace 7-day demonstration records and photos."
            if demo_mode
            else "Manually record daily material observations, edit or remove entries, and manage experimental photographs."
        ),
        badge_text="Field Logbook",
        demo_mode=demo_mode,
    )

    duration_days = max(7, int(config.get("duration_days") or 7))

    # 1. Day 1 to Day 7 Timeline Matrix
    render_section_header(f"Day-Wise Observation Timeline (Day 1 to Day {duration_days})")
    day_cols = st.columns(duration_days)
    for d in range(1, duration_days + 1):
        with day_cols[d - 1]:
            st.markdown(
                f"<div style='text-align:center;font-weight:700;color:#1B4332;margin-bottom:0.35rem;'>Day {d}</div>",
                unsafe_allow_html=True,
            )
            for mat in MATERIALS:
                short_name = "Organic" if mat == "Organic Waste" else mat
                if not obs_df.empty:
                    hit = obs_df[(obs_df["day_number"] == d) & (obs_df["material"] == mat)]
                else:
                    hit = pd.DataFrame()
                if not hit.empty:
                    dt_str = str(hit.iloc[-1]["observation_date"])
                    st.markdown(
                        f'<div class="bt-day-pill-done" title="{html.escape(dt_str)}">✓ {short_name}</div>',
                        unsafe_allow_html=True,
                    )
                else:
                    st.markdown(
                        f'<div class="bt-day-pill-empty">— {short_name}</div>',
                        unsafe_allow_html=True,
                    )
                st.write("")

    # 2. Functional Observation Entry Form (works in both Demo Mode and Actual Mode)
    if not presentation_mode:
        add_heading = (
            "Add Observation Entry (Demo DB)" if demo_mode else "Add New Observation Entry"
        )
        render_section_header(add_heading)
        with st.expander("➕ Add Observation Entry", expanded=obs_df.empty):
            with st.form("add_observation_form", clear_on_submit=True):
                fc1, fc2, fc3 = st.columns(3)
                with fc1:
                    mat_val = st.selectbox("Material *", MATERIALS)
                with fc2:
                    day_val = st.selectbox(
                        "Observation Day *",
                        list(range(1, duration_days + 1)),
                        format_func=lambda x: f"Day {x}",
                    )
                with fc3:
                    date_val = st.date_input("Observation Date *", value=date.today())

                fc4, fc5, fc6 = st.columns(3)
                with fc4:
                    colour_val = st.text_input(
                        "Changes in Colour",
                        placeholder="e.g., Unchanged / Slight browning / Darkened",
                    )
                with fc5:
                    texture_val = st.text_input(
                        "Changes in Texture",
                        placeholder="e.g., Dry & crisp / Softening / Mushy",
                    )
                with fc6:
                    change_lvl = st.selectbox("Observed Change Level", CHANGE_LEVELS)

                appearance_val = st.text_area(
                    "Physical Appearance Description",
                    placeholder="Describe visible state, edges, moisture, fungal growth, fragmentation, or confirm no visible change.",
                    height=80,
                )

                mc1, mc2 = st.columns([1, 2])
                with mc1:
                    mass_measured = st.checkbox("Mass was measured for this entry")
                    mass_val = st.number_input(
                        "Measured Mass (grams)",
                        min_value=0.0,
                        max_value=50000.0,
                        value=0.0,
                        step=0.1,
                        disabled=not mass_measured,
                    )
                    is_init_mass = st.checkbox(
                        "Mark as initial / baseline mass",
                        disabled=not mass_measured,
                    )
                with mc2:
                    remarks_val = st.text_area(
                        "Remarks / Notes",
                        placeholder="Any additional notes (e.g., odour, insects, ambient weather, buried depth check).",
                        height=95,
                    )

                uc1, uc2 = st.columns([1.4, 1])
                with uc1:
                    uploaded_photos = st.file_uploader(
                        "Upload Photograph(s) (Optional — PNG, JPG, WEBP)",
                        type=["png", "jpg", "jpeg", "webp"],
                        accept_multiple_files=True,
                    )
                with uc2:
                    photo_caption = st.text_input(
                        "Photo Caption (Optional)",
                        placeholder="e.g., Day 3 buried organic sample after gentle uncovering",
                    )

                submit_obs = st.form_submit_button("Save Observation Record", type="primary")
                if submit_obs:
                    if not (
                        colour_val.strip()
                        or texture_val.strip()
                        or appearance_val.strip()
                        or remarks_val.strip()
                        or mass_measured
                    ):
                        st.error(
                            "Please enter at least one observation detail (appearance, colour, texture, mass, or remarks)."
                        )
                    else:
                        new_id = add_observation(
                            material=mat_val,
                            day_number=int(day_val),
                            observation_date=date_val.isoformat(),
                            colour_change=colour_val,
                            texture_change=texture_val,
                            physical_appearance=appearance_val,
                            mass_grams=float(mass_val) if mass_measured else None,
                            is_initial_mass=bool(is_init_mass) if mass_measured else False,
                            change_level=change_lvl,
                            remarks=remarks_val,
                            demo_mode=demo_mode,
                        )
                        saved_photos = 0
                        if uploaded_photos:
                            for up in uploaded_photos:
                                save_uploaded_photo(
                                    new_id, up, caption=photo_caption, demo_mode=demo_mode
                                )
                                saved_photos += 1
                        msg = f"Saved observation #{new_id} for {mat_val} (Day {day_val})."
                        if saved_photos:
                            msg += f" Attached {saved_photos} photo(s)."
                        st.success(msg)
                        st.rerun()

    # 3. Search, Filter & Organised Table
    render_section_header("Saved Observations Log")
    if demo_mode:
        render_html(
            """
            <div style="display:flex;align-items:center;gap:8px;margin:-0.25rem 0 0.65rem 0;">
                <span class="bt-badge bt-badge-sample">Sample Dataset</span>
                <span style="font-size:0.84rem;color:#475569;">Showing isolated 7-day sample observations (fully editable; separate from actual experimental records).</span>
            </div>
            """
        )

    if obs_df.empty:
        st.info(
            "No observation entries present. Use the form above to add entries"
            + (" or click 'Load Demonstration Data' in the sidebar." if demo_mode else ".")
        )
    else:
        sc1, sc2, sc3 = st.columns([1.2, 1.2, 1.6])
        with sc1:
            filter_mats = st.multiselect("Filter by Material", MATERIALS, default=MATERIALS)
        with sc2:
            unique_dates = sorted(obs_df["observation_date"].dropna().unique().tolist())
            filter_date = st.selectbox("Filter by Date", ["All Dates"] + unique_dates)
        with sc3:
            search_kw = st.text_input(
                "Search text (appearance, colour, texture, remarks)", placeholder="Type keyword..."
            )

        filtered = obs_df.copy()
        if filter_mats:
            filtered = filtered[filtered["material"].isin(filter_mats)]
        else:
            filtered = filtered.iloc[0:0]

        if filter_date != "All Dates":
            filtered = filtered[filtered["observation_date"] == filter_date]

        if search_kw.strip():
            kw = search_kw.strip().lower()
            mask = (
                filtered["colour_change"].fillna("").str.lower().str.contains(kw, regex=False)
                | filtered["texture_change"].fillna("").str.lower().str.contains(kw, regex=False)
                | filtered["physical_appearance"].fillna("").str.lower().str.contains(kw, regex=False)
                | filtered["remarks"].fillna("").str.lower().str.contains(kw, regex=False)
            )
            filtered = filtered[mask]

        if filtered.empty:
            st.warning("No observations match the selected filters.")
        else:
            disp = filtered.copy()
            disp["remarks"] = (
                disp["remarks"]
                .fillna("")
                .str.replace(r"^\[DEMO\s+DATA\]\s*", "", regex=True)
            )
            disp["Mass (g)"] = disp["mass_grams"].apply(lambda v: f"{v:.2f}" if pd.notna(v) else "—")
            disp["Baseline?"] = disp["is_initial_mass"].apply(lambda v: "Yes" if v == 1 else "No")
            disp = disp.rename(
                columns={
                    "id": "ID",
                    "material": "Material",
                    "day_number": "Day",
                    "observation_date": "Date",
                    "change_level": "Change Level",
                    "colour_change": "Colour",
                    "texture_change": "Texture",
                    "physical_appearance": "Physical Appearance",
                    "remarks": "Remarks",
                }
            )
            cols_to_show = [
                "ID",
                "Day",
                "Date",
                "Material",
                "Change Level",
                "Colour",
                "Texture",
                "Physical Appearance",
                "Mass (g)",
                "Baseline?",
                "Remarks",
            ]
            st.dataframe(disp[cols_to_show], width="stretch", hide_index=True)

        # 4. Edit / Delete Existing Observation (enabled in BOTH Demo Mode and Actual Mode!)
        if not presentation_mode:
            with st.expander("✏️ Edit or Delete an Observation Entry"):
                obs_options = {
                    f"#{int(r['id'])} | Day {int(r['day_number'])} ({r['observation_date']}) — {r['material']}": int(r["id"])
                    for _, r in obs_df.iterrows()
                }
                chosen_lbl = st.selectbox(
                    "Select observation to modify", list(obs_options.keys()), key="edit_select_obs"
                )
                chosen_id = obs_options[chosen_lbl]
                row = obs_df[obs_df["id"] == chosen_id].iloc[0]

                with st.form(f"edit_obs_form_{chosen_id}"):
                    ec1, ec2, ec3 = st.columns(3)
                    with ec1:
                        e_mat = st.selectbox(
                            "Material", MATERIALS, index=MATERIALS.index(row["material"])
                        )
                    with ec2:
                        e_day = st.selectbox(
                            "Day",
                            list(range(1, duration_days + 1)),
                            index=max(0, min(duration_days - 1, int(row["day_number"]) - 1)),
                            format_func=lambda x: f"Day {x}",
                        )
                    with ec3:
                        try:
                            parsed_dt = datetime.strptime(
                                str(row["observation_date"]), "%Y-%m-%d"
                            ).date()
                        except ValueError:
                            parsed_dt = date.today()
                        e_date = st.date_input("Observation Date", value=parsed_dt)

                    ec4, ec5, ec6 = st.columns(3)
                    with ec4:
                        e_colour = st.text_input(
                            "Colour Change", value=str(row["colour_change"] or "")
                        )
                    with ec5:
                        e_texture = st.text_input(
                            "Texture Change", value=str(row["texture_change"] or "")
                        )
                    with ec6:
                        lvl_idx = (
                            CHANGE_LEVELS.index(row["change_level"])
                            if row["change_level"] in CHANGE_LEVELS
                            else 0
                        )
                        e_lvl = st.selectbox("Change Level", CHANGE_LEVELS, index=lvl_idx)

                    e_app = st.text_area(
                        "Physical Appearance",
                        value=str(row["physical_appearance"] or ""),
                        height=75,
                    )

                    emc1, emc2 = st.columns([1, 2])
                    with emc1:
                        has_existing_mass = pd.notna(row["mass_grams"])
                        e_mass_chk = st.checkbox("Mass measured", value=bool(has_existing_mass))
                        e_mass_val = st.number_input(
                            "Mass (grams)",
                            min_value=0.0,
                            max_value=50000.0,
                            value=float(row["mass_grams"]) if has_existing_mass else 0.0,
                            step=0.1,
                            disabled=not e_mass_chk,
                        )
                        e_init_chk = st.checkbox(
                            "Initial / baseline mass",
                            value=bool(row["is_initial_mass"] == 1),
                            disabled=not e_mass_chk,
                        )
                    with emc2:
                        e_remarks = st.text_area(
                            "Remarks", value=str(row["remarks"] or ""), height=90
                        )

                    e_new_photos = st.file_uploader(
                        "Attach Additional Photo(s)",
                        type=["png", "jpg", "jpeg", "webp"],
                        accept_multiple_files=True,
                        key=f"edit_photos_{chosen_id}",
                    )
                    e_photo_cap = st.text_input(
                        "New Photo Caption", key=f"edit_cap_{chosen_id}"
                    )

                    b1, b2 = st.columns(2)
                    with b1:
                        save_edit = st.form_submit_button("Update Observation", type="primary")
                    with b2:
                        del_edit = st.form_submit_button("Delete Observation", type="secondary")

                    if save_edit:
                        update_observation(
                            obs_id=chosen_id,
                            material=e_mat,
                            day_number=int(e_day),
                            observation_date=e_date.isoformat(),
                            colour_change=e_colour,
                            texture_change=e_texture,
                            physical_appearance=e_app,
                            mass_grams=float(e_mass_val) if e_mass_chk else None,
                            is_initial_mass=bool(e_init_chk) if e_mass_chk else False,
                            change_level=e_lvl,
                            remarks=e_remarks,
                            demo_mode=demo_mode,
                        )
                        if e_new_photos:
                            for up in e_new_photos:
                                save_uploaded_photo(
                                    chosen_id, up, caption=e_photo_cap, demo_mode=demo_mode
                                )
                        st.success(f"Updated observation #{chosen_id}.")
                        st.rerun()

                    if del_edit:
                        delete_observation(chosen_id, demo_mode=demo_mode)
                        st.warning(f"Deleted observation #{chosen_id} and its attached photos.")
                        st.rerun()

    # 5. Photo Gallery (with Replace & Remove support in Demo Mode & Actual Mode)
    gallery_title = (
        "Reference & Sample Photo Gallery"
        if demo_mode
        else "Experimental Photo Gallery"
    )
    render_section_header(gallery_title)
    if demo_mode and not photos_df.empty:
        st.caption(
            "Photographs shown here are genuine reference material photographs illustrating organic waste, "
            "uncoated paper, and LDPE plastic—not captures from an actual experimental trial."
        )
    if photos_df.empty:
        st.info(
            "No photographs uploaded yet. Attach photos when adding or editing an observation above."
        )
    else:
        gf1, gf2 = st.columns(2)
        with gf1:
            g_mat = st.selectbox("Gallery Material Filter", ["All Materials"] + MATERIALS)
        with gf2:
            g_days = sorted(photos_df["day_number"].unique().tolist())
            g_day = st.selectbox(
                "Gallery Day Filter", ["All Days"] + [f"Day {int(d)}" for d in g_days]
            )

        g_df = photos_df.copy()
        if g_mat != "All Materials":
            g_df = g_df[g_df["material"] == g_mat]
        if g_day != "All Days":
            day_num = int(g_day.replace("Day ", ""))
            g_df = g_df[g_df["day_number"] == day_num]

        if g_df.empty:
            st.warning("No photos match the selected gallery filters.")
        else:
            cols = st.columns(3)
            for idx, (_, p) in enumerate(g_df.iterrows()):
                img_path = resolve_photo_path(str(p["file_path"]))
                pid = int(p["photo_id"])
                cap_str = str(p.get("caption") or "").strip()
                is_ref_photo = (
                    "ref_" in str(p["file_path"])
                    or cap_str.lower().startswith("reference photo")
                )
                with cols[idx % 3]:
                    with st.container(border=True):
                        if img_path.exists():
                            st.image(str(img_path), width="stretch")
                        else:
                            st.info("Reference photo placeholder — attach a photograph below.")
                        badge_line = (
                            '<span class="bt-badge bt-badge-sample">Reference Photo</span> '
                            if is_ref_photo
                            else ""
                        )
                        st.markdown(
                            f"{badge_line}**{p['material']} — Day {int(p['day_number'])}** ({p['observation_date']})",
                            unsafe_allow_html=True,
                        )
                        if cap_str:
                            st.caption(cap_str)
                        elif str(p.get("remarks") or "").strip():
                            st.caption(str(p["remarks"]).replace("[DEMO DATA] ", ""))

                        if not presentation_mode:
                            with st.expander("Replace / Remove Photo"):
                                rep_file = st.file_uploader(
                                    "Upload replacement image",
                                    type=["png", "jpg", "jpeg", "webp"],
                                    key=f"rep_file_{pid}",
                                )
                                rep_cap = st.text_input(
                                    "Updated caption (optional)",
                                    value=str(p.get("caption") or ""),
                                    key=f"rep_cap_{pid}",
                                )
                                rc1, rc2 = st.columns(2)
                                with rc1:
                                    if st.button("Replace", key=f"rep_btn_{pid}"):
                                        if rep_file is not None:
                                            replace_photo(
                                                pid,
                                                rep_file,
                                                caption=rep_cap,
                                                demo_mode=demo_mode,
                                            )
                                            st.success("Photo replaced.")
                                            st.rerun()
                                        else:
                                            st.error("Select an image first.")
                                with rc2:
                                    if st.button("Remove", key=f"del_photo_{pid}"):
                                        delete_photo(pid, demo_mode=demo_mode)
                                        st.rerun()

    if not demo_mode:
        with st.expander("📷 Reference Material Photographs (Identification Guide Only)"):
            st.caption(
                "These local reference photographs illustrate typical material appearance and soil interaction. "
                "They are not photographs taken during your actual experiment."
            )
            for mat in MATERIALS:
                st.markdown(f"**{mat}**")
                refs = REFERENCE_PHOTOS.get(mat, [])
                r_cols = st.columns(len(refs))
                for r_idx, ref_item in enumerate(refs):
                    with r_cols[r_idx]:
                        render_reference_photo(
                            ref_item["filename"],
                            ref_item["caption"],
                            tag=ref_item["stage"],
                        )
