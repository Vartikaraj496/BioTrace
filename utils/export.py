"""CSV and pure-Python multi-page PDF export utilities for BioTrace."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List

import pandas as pd

from utils.analytics import get_biodegradation_status_text
from utils.constants import LITERATURE_PROFILES, MATERIALS


def observations_to_csv_bytes(obs_df: pd.DataFrame) -> bytes:
    """Convert observation records DataFrame to UTF-8 CSV bytes."""
    if obs_df.empty:
        cols = [
            "id",
            "material",
            "day_number",
            "observation_date",
            "colour_change",
            "texture_change",
            "physical_appearance",
            "mass_grams",
            "is_initial_mass",
            "change_level",
            "remarks",
            "data_source",
        ]
        return pd.DataFrame(columns=cols).to_csv(index=False).encode("utf-8-sig")
    return obs_df.to_csv(index=False).encode("utf-8-sig")


def env_readings_to_csv_bytes(env_df: pd.DataFrame) -> bytes:
    """Convert environmental readings DataFrame to UTF-8 CSV bytes."""
    if env_df.empty:
        cols = [
            "id",
            "day_number",
            "reading_date",
            "material_scope",
            "temperature_c",
            "moisture_pct",
            "moisture_note",
            "microbial_activity",
            "soil_condition",
            "notes",
            "data_source",
        ]
        return pd.DataFrame(columns=cols).to_csv(index=False).encode("utf-8-sig")
    return env_df.to_csv(index=False).encode("utf-8-sig")


def _pdf_sanitize(text: str) -> str:
    """Normalize text to WinAnsi/Latin-1 safe characters and escape PDF literal parens."""
    replacements = {
        "\u2014": "-",
        "\u2013": "-",
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u2022": "*",
        "\u2192": "->",
        "\u00b0": " deg ",
        "\u2248": "~",
        "\u2265": ">=",
        "\u2264": "<=",
    }
    for src, dst in replacements.items():
        text = text.replace(src, dst)
    safe = text.encode("latin-1", "replace").decode("latin-1")
    return safe.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _wrap_text(text: str, max_chars: int) -> List[str]:
    """Word-wrap text cleanly to fit column width."""
    if not text:
        return [""]
    lines: List[str] = []
    for paragraph in str(text).splitlines():
        words = paragraph.split()
        if not words:
            lines.append("")
            continue
        current = words[0]
        for word in words[1:]:
            if len(current) + 1 + len(word) <= max_chars:
                current += " " + word
            else:
                lines.append(current)
                current = word
        lines.append(current)
    return lines


class _SimplePDFBuilder:
    """Lightweight, zero-dependency PDF 1.4 report builder using standard Helvetica fonts."""

    PAGE_W = 595.0  # A4 width in pt
    PAGE_H = 842.0  # A4 height in pt
    MARGIN_X = 46.0
    TOP_Y = 795.0
    BOTTOM_Y = 54.0

    def __init__(self, title: str, subtitle: str, demo_mode: bool = False) -> None:
        self.title = title
        self.subtitle = subtitle
        self.demo_mode = demo_mode
        self.pages: List[List[str]] = []
        self.y = self.TOP_Y
        self._new_page(first=True)

    def _new_page(self, first: bool = False) -> None:
        cmds: List[str] = []
        if first:
            # Forest green header block
            cmds.append("0.106 0.263 0.196 rg")
            cmds.append(f"0 {self.PAGE_H - 86:.1f} {self.PAGE_W:.1f} 86 re f")
            cmds.append("0.455 0.776 0.616 rg")
            cmds.append(f"0 {self.PAGE_H - 90:.1f} {self.PAGE_W:.1f} 4 re f")
            cmds.append("1 1 1 rg")
            cmds.append("BT /F2 17 Tf 46 804 Td (" + _pdf_sanitize(self.title) + ") Tj ET")
            cmds.append("0.847 0.953 0.863 rg")
            cmds.append("BT /F1 10 Tf 46 785 Td (" + _pdf_sanitize(self.subtitle) + ") Tj ET")
            if self.demo_mode:
                cmds.append("0.98 0.85 0.70 rg")
                cmds.append(
                    "BT /F2 9 Tf 46 768 Td ("
                    + _pdf_sanitize("SAMPLE DATASET - SEPARATE FROM ACTUAL EXPERIMENT RECORDS")
                    + ") Tj ET"
                )
            self.y = self.PAGE_H - 112.0
        else:
            cmds.append("0.106 0.263 0.196 rg")
            cmds.append(f"0 {self.PAGE_H - 36:.1f} {self.PAGE_W:.1f} 36 re f")
            cmds.append("1 1 1 rg")
            cmds.append("BT /F2 10 Tf 46 818 Td (" + _pdf_sanitize("BioTrace - Experiment Report") + ") Tj ET")
            self.y = self.PAGE_H - 58.0

        self.pages.append(cmds)

    def _ensure_space(self, needed: float) -> None:
        if self.y - needed < self.BOTTOM_Y:
            self._new_page(first=False)

    def add_section(self, heading: str) -> None:
        self._ensure_space(34)
        self.y -= 6
        cmds = self.pages[-1]
        cmds.append("0.902 0.949 0.918 rg")
        cmds.append(f"{self.MARGIN_X:.1f} {self.y - 5:.1f} {self.PAGE_W - 2 * self.MARGIN_X:.1f} 20 re f")
        cmds.append("0.106 0.263 0.196 rg")
        cmds.append(
            f"BT /F2 11 Tf {self.MARGIN_X + 6:.1f} {self.y + 1:.1f} Td ("
            + _pdf_sanitize(heading)
            + ") Tj ET"
        )
        self.y -= 22

    def add_paragraph(self, text: str, bold: bool = False, font_size: float = 9.5, indent: float = 0.0) -> None:
        font = "/F2" if bold else "/F1"
        max_chars = max(40, int((self.PAGE_W - 2 * self.MARGIN_X - indent) / (font_size * 0.51)))
        lines = _wrap_text(text, max_chars)
        line_h = font_size + 3.8
        for line in lines:
            self._ensure_space(line_h + 2)
            cmds = self.pages[-1]
            cmds.append("0.118 0.161 0.231 rg")
            cmds.append(
                f"BT {font} {font_size:.1f} Tf {self.MARGIN_X + indent:.1f} {self.y:.1f} Td ("
                + _pdf_sanitize(line)
                + ") Tj ET"
            )
            self.y -= line_h
        self.y -= 3

    def add_kv_row(self, label: str, value: str) -> None:
        self.add_paragraph(f"{label}: {value}", bold=False, font_size=9.5, indent=4.0)

    def add_spacer(self, pts: float = 6.0) -> None:
        self.y -= pts

    def build_bytes(self) -> bytes:
        total = len(self.pages)
        # Add page footers
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        for idx, cmds in enumerate(self.pages, start=1):
            cmds.append("0.39 0.45 0.52 rg")
            cmds.append(f"0.85 w {self.MARGIN_X:.1f} 40 m {self.PAGE_W - self.MARGIN_X:.1f} 40 l S")
            footer_left = f"BioTrace EVS Project Report | Generated {timestamp}"
            footer_right = f"Page {idx} of {total}"
            cmds.append(f"BT /F1 8 Tf {self.MARGIN_X:.1f} 27 Td (" + _pdf_sanitize(footer_left) + ") Tj ET")
            cmds.append(f"BT /F1 8 Tf {self.PAGE_W - self.MARGIN_X - 55:.1f} 27 Td (" + _pdf_sanitize(footer_right) + ") Tj ET")

        objects: List[bytes] = []

        def add_obj(body: bytes) -> int:
            objects.append(body)
            return len(objects)

        # 1: Catalog, 2: Pages placeholder, 3-4: Fonts
        add_obj(b"<< /Type /Catalog /Pages 2 0 R >>")
        add_obj(b"")  # placeholder for Pages
        f1_id = add_obj(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>")
        f2_id = add_obj(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>")

        page_ids: List[int] = []
        for cmds in self.pages:
            stream_bytes = "\n".join(cmds).encode("latin-1", "replace")
            content_id = add_obj(
                f"<< /Length {len(stream_bytes)} >>\nstream\n".encode("ascii")
                + stream_bytes
                + b"\nendstream"
            )
            page_id = add_obj(
                (
                    f"<< /Type /Page /Parent 2 0 R "
                    f"/MediaBox [0 0 {self.PAGE_W:.0f} {self.PAGE_H:.0f}] "
                    f"/Resources << /Font << /F1 {f1_id} 0 R /F2 {f2_id} 0 R >> >> "
                    f"/Contents {content_id} 0 R >>"
                ).encode("ascii")
            )
            page_ids.append(page_id)

        kids = " ".join(f"{pid} 0 R" for pid in page_ids)
        objects[1] = f"<< /Type /Pages /Kids [{kids}] /Count {len(page_ids)} >>".encode("ascii")

        out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
        offsets = [0]
        for idx, obj in enumerate(objects, start=1):
            offsets.append(len(out))
            out.extend(f"{idx} 0 obj\n".encode("ascii"))
            out.extend(obj)
            out.extend(b"\nendobj\n")

        xref_pos = len(out)
        out.extend(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
        out.extend(b"0000000000 65535 f \n")
        for off in offsets[1:]:
            out.extend(f"{off:010d} 00000 n \n".encode("ascii"))
        out.extend(
            (
                f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
                f"startxref\n{xref_pos}\n%%EOF\n"
            ).encode("ascii")
        )
        return bytes(out)


def generate_pdf_report(
    config: Dict[str, str],
    obs_df: pd.DataFrame,
    env_df: pd.DataFrame,
    summaries: Dict[str, Dict[str, Any]],
    demo_mode: bool = False,
) -> bytes:
    """Generate a clean, faculty-ready PDF summary strictly reflecting recorded observations."""
    pdf = _SimplePDFBuilder(
        title="BioTrace - Experiment Summary Report" + (" (Sample Dataset)" if demo_mode else ""),
        subtitle=config.get("project_title", "Rate of Biodegradation of Paper vs Plastic vs Organic Waste"),
        demo_mode=demo_mode,
    )

    pdf.add_section(
        "1. Overview ("
        + ("SAMPLE DATASET" if demo_mode else "ACTUAL RECORDED EXPERIMENT")
        + ")"
    )
    pdf.add_kv_row("Project Title", config.get("project_title") or "Not specified")
    pdf.add_kv_row("Objective", config.get("objective") or "Not specified")
    pdf.add_kv_row("Planned Duration", f"{config.get('duration_days') or '7'} days")
    pdf.add_kv_row("Experiment Start Date", config.get("start_date") or "Not set yet")
    pdf.add_kv_row("Location / Setup", config.get("location") or "Not specified")
    pdf.add_kv_row("Soil Type", config.get("soil_type") or "Not specified")
    pdf.add_kv_row("Total Observations Recorded", str(len(obs_df)))
    pdf.add_kv_row("Environmental Readings Recorded", str(len(env_df)))

    pdf.add_section("2. Material-Wise Experimental Findings")
    for mat in MATERIALS:
        s = summaries[mat]
        pdf.add_paragraph(f"{mat} ({s['count']} recorded observation(s))", bold=True, font_size=10)
        if s["count"] == 0:
            pdf.add_paragraph("No experimental observations have been entered for this material yet.", indent=8)
        else:
            days_str = ", ".join(f"Day {d}" for d in s["days_recorded"])
            pdf.add_paragraph(f"Days Recorded: {days_str} (Latest Date: {s['latest_date']})", indent=8)
            pdf.add_paragraph(f"Latest Colour Change: {s['latest_colour'] or 'Not specified'}", indent=8)
            pdf.add_paragraph(f"Latest Texture Change: {s['latest_texture'] or 'Not specified'}", indent=8)
            pdf.add_paragraph(f"Latest Physical Appearance: {s['latest_appearance'] or 'Not specified'}", indent=8)
            if s["mass_change_pct"] is not None:
                pdf.add_paragraph(
                    f"Measured Mass Change: {s['initial_mass_g']:.2f} g (Day {s['initial_mass_day']}) -> "
                    f"{s['latest_mass_g']:.2f} g (Day {s['latest_mass_day']}) | {s['mass_change_pct']:+.2f}% reduction",
                    indent=8,
                )
            elif s["mass_count"] == 1:
                pdf.add_paragraph(
                    f"Single mass measurement recorded: {s['initial_mass_g']:.2f} g (Day {s['initial_mass_day']}). "
                    "More measurements needed to compute % change.",
                    indent=8,
                )
            else:
                pdf.add_paragraph("Mass Measurements: Not recorded.", indent=8)
            pdf.add_paragraph(
                "Status Summary: " + get_biodegradation_status_text(s, demo_mode=demo_mode),
                indent=8,
            )
        pdf.add_spacer(4)

    pdf.add_section("3. Recorded Daily Observation Log")
    if obs_df.empty:
        pdf.add_paragraph("No daily observations recorded yet.")
    else:
        for _, row in obs_df.iterrows():
            mass_txt = f"{row['mass_grams']:.2f} g" if pd.notna(row["mass_grams"]) else "Not measured"
            header = (
                f"Day {int(row['day_number'])} | {row['observation_date']} | {row['material']} | "
                f"Change: {row['change_level']} | Mass: {mass_txt}"
            )
            pdf.add_paragraph(header, bold=True, font_size=9.2)
            details = (
                f"Colour: {row['colour_change'] or '-'} | Texture: {row['texture_change'] or '-'} | "
                f"Appearance: {row['physical_appearance'] or '-'}"
            )
            pdf.add_paragraph(details, font_size=8.8, indent=8)
            if str(row.get("remarks") or "").strip():
                pdf.add_paragraph(f"Remarks: {row['remarks']}", font_size=8.8, indent=8)

    pdf.add_section("4. Environmental Readings Log")
    if env_df.empty:
        pdf.add_paragraph("No environmental sensor or manual readings recorded yet.")
    else:
        for _, row in env_df.iterrows():
            temp = f"{row['temperature_c']:.1f} C" if pd.notna(row["temperature_c"]) else "N/A"
            moist = f"{row['moisture_pct']:.1f}%" if pd.notna(row["moisture_pct"]) else "N/A"
            line = (
                f"Day {int(row['day_number'])} ({row['reading_date']}) [{row['material_scope']}] - "
                f"Temp: {temp}, Moisture: {moist} ({row['moisture_note'] or '-'}), "
                f"Microbial: {row['microbial_activity'] or '-'}, Soil: {row['soil_condition'] or '-'}"
            )
            pdf.add_paragraph(line, font_size=9.0)

    pdf.add_section("5. Limitations & Beyond the 7-Day Observation Period (External Literature)")
    pdf.add_paragraph(
        "Experimental Limitations: A ~7-day observation window is short compared to full environmental "
        "mineralization timelines. Visual changes alone cannot confirm complete biodegradation without "
        "longer-term gravimetric, chemical, or respirometric testing."
    )
    pdf.add_paragraph(
        "IMPORTANT DISTINCTION - Literature Context (External Research, NOT Experimental Results):",
        bold=True,
    )
    for mat in MATERIALS:
        lit = LITERATURE_PROFILES[mat]
        pdf.add_paragraph(
            f"{mat}: Expected long-term timeframe: {lit['long_term_timeframe']} (Source: {lit['source']})",
            indent=8,
            font_size=9.0,
        )

    return pdf.build_bytes()
