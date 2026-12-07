"""Strict data-honest analytics helpers for BioTrace."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

import pandas as pd

from utils.constants import CHANGE_LEVEL_SCORE, MATERIALS


def compute_material_summary(obs_df: pd.DataFrame, material: str) -> Dict[str, Any]:
    """Compute factual summary statistics for a single material from active dataset."""
    if obs_df.empty:
        sub = pd.DataFrame()
    else:
        sub = obs_df[obs_df["material"] == material].sort_values(
            ["day_number", "observation_date", "id"]
        )

    if sub.empty:
        return {
            "material": material,
            "count": 0,
            "days_recorded": [],
            "latest_day": None,
            "latest_date": None,
            "latest_change_level": None,
            "latest_appearance": None,
            "latest_colour": None,
            "latest_texture": None,
            "mass_count": 0,
            "initial_mass_g": None,
            "initial_mass_day": None,
            "latest_mass_g": None,
            "latest_mass_day": None,
            "mass_change_g": None,
            "mass_change_pct": None,
            "status_label": "No observations recorded",
        }

    days_recorded = sorted({int(d) for d in sub["day_number"].dropna().tolist()})
    latest = sub.iloc[-1]

    mass_rows = sub[sub["mass_grams"].notna()].copy()
    mass_count = len(mass_rows)
    initial_mass_g: Optional[float] = None
    initial_mass_day: Optional[int] = None
    latest_mass_g: Optional[float] = None
    latest_mass_day: Optional[int] = None
    mass_change_g: Optional[float] = None
    mass_change_pct: Optional[float] = None

    if mass_count >= 1:
        flagged = mass_rows[mass_rows["is_initial_mass"] == 1]
        first_row = flagged.iloc[0] if not flagged.empty else mass_rows.iloc[0]
        last_row = mass_rows.iloc[-1]
        initial_mass_g = float(first_row["mass_grams"])
        initial_mass_day = int(first_row["day_number"])
        latest_mass_g = float(last_row["mass_grams"])
        latest_mass_day = int(last_row["day_number"])

        if mass_count >= 2 and initial_mass_g > 0 and int(last_row["id"]) != int(first_row["id"]):
            mass_change_g = round(initial_mass_g - latest_mass_g, 3)
            mass_change_pct = round(((initial_mass_g - latest_mass_g) / initial_mass_g) * 100.0, 2)

    latest_level = str(latest.get("change_level") or "Not Assessed")
    if latest_level != "Not Assessed":
        status_label = f"Day {int(latest['day_number'])}: {latest_level}"
    else:
        status_label = f"Day {int(latest['day_number'])} recorded ({len(sub)} entries)"

    return {
        "material": material,
        "count": int(len(sub)),
        "days_recorded": days_recorded,
        "latest_day": int(latest["day_number"]),
        "latest_date": str(latest["observation_date"]),
        "latest_change_level": latest_level,
        "latest_appearance": str(latest.get("physical_appearance") or ""),
        "latest_colour": str(latest.get("colour_change") or ""),
        "latest_texture": str(latest.get("texture_change") or ""),
        "mass_count": int(mass_count),
        "initial_mass_g": initial_mass_g,
        "initial_mass_day": initial_mass_day,
        "latest_mass_g": latest_mass_g,
        "latest_mass_day": latest_mass_day,
        "mass_change_g": mass_change_g,
        "mass_change_pct": mass_change_pct,
        "status_label": status_label,
    }


def compute_all_summaries(obs_df: pd.DataFrame) -> Dict[str, Dict[str, Any]]:
    """Compute factual summaries for all three materials."""
    return {mat: compute_material_summary(obs_df, mat) for mat in MATERIALS}


def compute_mass_percentage_series(obs_df: pd.DataFrame) -> pd.DataFrame:
    """Compute day-wise percentage mass reduction from baseline for materials with >=2 mass points."""
    cols = ["material", "day_number", "observation_date", "mass_grams", "mass_loss_pct", "remaining_pct"]
    if obs_df.empty:
        return pd.DataFrame(columns=cols)

    records: List[Dict[str, Any]] = []
    for mat in MATERIALS:
        sub = obs_df[(obs_df["material"] == mat) & (obs_df["mass_grams"].notna())].sort_values(
            ["day_number", "observation_date", "id"]
        )
        if len(sub) < 2:
            continue
        flagged = sub[sub["is_initial_mass"] == 1]
        base_row = flagged.iloc[0] if not flagged.empty else sub.iloc[0]
        base_mass = float(base_row["mass_grams"])
        if base_mass <= 0:
            continue
        for _, r in sub.iterrows():
            cur_mass = float(r["mass_grams"])
            loss_pct = round(((base_mass - cur_mass) / base_mass) * 100.0, 2)
            rem_pct = round((cur_mass / base_mass) * 100.0, 2)
            records.append(
                {
                    "material": mat,
                    "day_number": int(r["day_number"]),
                    "observation_date": str(r["observation_date"]),
                    "mass_grams": cur_mass,
                    "mass_loss_pct": loss_pct,
                    "remaining_pct": rem_pct,
                }
            )
    if not records:
        return pd.DataFrame(columns=cols)
    return pd.DataFrame(records)


def compute_experiment_status(
    config: Dict[str, str],
    obs_df: pd.DataFrame,
    demo_mode: bool = False,
) -> str:
    """Derive honest current experiment status solely from active metadata and observations."""
    duration = int(config.get("duration_days") or 7)
    start_date = (config.get("start_date") or "").strip()
    prefix = "[DEMO] " if demo_mode else ""

    if obs_df.empty:
        if demo_mode:
            return "[DEMO] Cleared — Click 'Load Demonstration Data' in Sidebar"
        if not start_date:
            return "Awaiting Setup & Baseline Observations"
        return "Setup Saved — No Observations Recorded Yet"

    unique_days = sorted({int(d) for d in obs_df["day_number"].dropna().tolist()})
    max_day = max(unique_days)
    if max_day >= duration:
        return f"{prefix}Complete ({len(obs_df)} entries across {len(unique_days)}/{duration} days)"
    return f"{prefix}In Progress ({len(obs_df)} entries across {len(unique_days)}/{duration} days)"


def get_biodegradation_status_text(summary: Dict[str, Any], demo_mode: bool = False) -> str:
    """Summarize biodegradation status conservatively without overclaiming from appearance alone."""
    if summary["count"] == 0:
        return "Pending — No observations entered yet."

    level = summary["latest_change_level"]
    pct = summary["mass_change_pct"]
    data_kind = "Illustrative demo data" if demo_mode else "Recorded observation"

    parts: List[str] = []
    if level == "No Visible Change":
        parts.append(
            f"{data_kind}: No visible biodegradation through Day {summary['latest_day']}."
        )
    elif level == "Slight / Surface Change":
        parts.append(
            f"{data_kind}: Minor surface/physical alteration only up to Day {summary['latest_day']} "
            "(does not indicate true biological decomposition)."
        )
    elif level == "Moderate Change":
        parts.append(
            f"{data_kind}: Moderate physical alteration up to Day {summary['latest_day']} "
            "(partial breakdown observed; complete biodegradation cannot be concluded from appearance alone)."
        )
    elif level == "Significant Breakdown":
        parts.append(
            f"{data_kind}: Notable physical breakdown up to Day {summary['latest_day']} "
            "(partial degradation observed; full mineralization requires longer-term or chemical confirmation)."
        )
    else:
        parts.append(f"{data_kind}: Entries recorded through Day {summary['latest_day']} (change level not rated).")

    if pct is not None:
        direction = "reduction" if pct >= 0 else "gain (likely moisture uptake)"
        parts.append(
            f"Mass change: {abs(pct):.2f}% {direction} "
            f"(Day {summary['initial_mass_day']} -> Day {summary['latest_mass_day']})."
        )
    else:
        parts.append("Mass-based % not calculated (insufficient baseline + follow-up mass data).")

    return " ".join(parts)


def get_change_score_series(obs_df: pd.DataFrame) -> pd.DataFrame:
    """Return a copy of obs_df with numeric change_score mapped only for assessed entries."""
    if obs_df.empty:
        return obs_df.copy()
    df = obs_df.copy()
    df["change_score"] = df["change_level"].map(CHANGE_LEVEL_SCORE)
    return df
