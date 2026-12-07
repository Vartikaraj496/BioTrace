"""Shared UI helpers for consistent headers, badges, and styling across BioTrace modules."""

from __future__ import annotations

import html
from pathlib import Path
import streamlit as st

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"
REF_PHOTOS_DIR = ASSETS_DIR / "photos"


def resolve_reference_photo(filename: str) -> Path:
    """Resolve a local reference photograph path inside assets/photos/."""
    return REF_PHOTOS_DIR / filename


def render_reference_photo(
    filename: str,
    caption: str,
    tag: str = "Reference Photo",
) -> None:
    """Display a genuine local reference photograph with consistent framing, or a clean placeholder if missing."""
    photo_path = resolve_reference_photo(filename)
    if photo_path.exists() and photo_path.is_file():
        st.image(str(photo_path), width="stretch")
        st.caption(f"{tag} — {caption}")
    else:
        render_html(
            f"""
            <div class="bt-ref-photo-card" style="text-align:center;padding:1.4rem 0.75rem;color:#64748B;">
                <div style="font-size:0.85rem;font-weight:600;margin-bottom:0.2rem;">Photo Placeholder</div>
                <div style="font-size:0.78rem;">{html.escape(caption)}</div>
            </div>
            """
        )


def render_html(raw_html: str) -> None:
    """Render multi-line HTML cleanly without Markdown indented-code-block artifacts.

    CommonMark treats lines indented by 4+ spaces (or lines after a blank line inside HTML)
    as raw code blocks. Stripping line indentation and empty lines guarantees proper HTML rendering.
    """
    cleaned = "\n".join(line.strip() for line in raw_html.splitlines() if line.strip())
    st.markdown(cleaned, unsafe_allow_html=True)


def load_css(presentation_mode: bool = False) -> None:
    """Inject BioTrace custom CSS and optional presentation mode wrapper."""
    css_path = ASSETS_DIR / "style.css"
    if css_path.exists():
        css = css_path.read_text(encoding="utf-8")
        st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
    if presentation_mode:
        render_html(
            """
            <style>
            .block-container { max-width: 1320px !important; padding-top: 1.4rem !important; }
            .bt-hero h1 { font-size: 1.95rem !important; }
            .bt-card, .bt-kpi { padding: 1.3rem 1.45rem !important; }
            .bt-kpi-value { font-size: 1.45rem !important; }
            p, li { font-size: 1.03rem !important; }
            </style>
            """
        )


def render_demo_banner(demo_mode: bool) -> None:
    """No-op retained for backwards compatibility; top warning banner removed for clean presentation."""
    _ = demo_mode


def render_page_hero(
    title: str,
    subtitle: str,
    badge_text: str = "",
    demo_mode: bool = False,
) -> None:
    """Render a consistent green gradient page header with explicit data-mode indicator."""
    badges = []
    if badge_text:
        badges.append(f'<span class="bt-badge bt-badge-exp">{html.escape(badge_text)}</span>')
    if demo_mode:
        badges.append('<span class="bt-badge bt-badge-sample">Sample Dataset</span>')
    else:
        badges.append('<span class="bt-badge bt-badge-exp">Actual Experiment</span>')

    badge_html = (
        '<div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:0.5rem;">'
        + "".join(badges)
        + "</div>"
    )
    render_html(
        f"""
        <div class="bt-hero">
            {badge_html}
            <h1>{html.escape(title)}</h1>
            <p>{html.escape(subtitle)}</p>
        </div>
        """
    )


def render_section_header(title: str) -> None:
    """Render a consistent styled section divider heading."""
    render_html(f'<div class="bt-section-title">{html.escape(title)}</div>')


def get_logo_svg() -> str:
    """Read the leaf/nature SVG logo for sidebar rendering."""
    logo_path = ASSETS_DIR / "logo.svg"
    if logo_path.exists():
        return logo_path.read_text(encoding="utf-8")
    return ""
