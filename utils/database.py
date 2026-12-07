"""SQLite persistence layer and photo storage helpers for BioTrace.

Maintains strict physical separation between:
- Actual Experiment Database: data/biotrace.db & uploads/
- Illustrative Demo Database: data/biotrace_demo.db & uploads_demo/
"""

from __future__ import annotations

import sqlite3
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd
from PIL import Image, ImageDraw

from utils.constants import (
    DEFAULT_CONFIG,
    DEMO_CONFIG,
    DEMO_ENV_READINGS,
    DEMO_OBSERVATIONS,
)

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
UPLOADS_DIR = BASE_DIR / "uploads"
DEMO_UPLOADS_DIR = BASE_DIR / "uploads_demo"
DB_PATH = DATA_DIR / "biotrace.db"
DEMO_DB_PATH = DATA_DIR / "biotrace_demo.db"


def ensure_dirs() -> None:
    """Ensure local data and uploads directories exist."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
    DEMO_UPLOADS_DIR.mkdir(parents=True, exist_ok=True)


def _db_path(demo_mode: bool = False) -> Path:
    return DEMO_DB_PATH if demo_mode else DB_PATH


def _uploads_dir(demo_mode: bool = False) -> Path:
    return DEMO_UPLOADS_DIR if demo_mode else UPLOADS_DIR


def _uploads_rel_prefix(demo_mode: bool = False) -> str:
    return "uploads_demo" if demo_mode else "uploads"


def get_connection(demo_mode: bool = False) -> sqlite3.Connection:
    """Create a SQLite connection to either the real DB or isolated demo DB."""
    ensure_dirs()
    conn = sqlite3.connect(_db_path(demo_mode), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def _create_schema(conn: sqlite3.Connection, default_cfg: Dict[str, str]) -> None:
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS experiment_config (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS observations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            material TEXT NOT NULL,
            day_number INTEGER NOT NULL CHECK(day_number >= 1 AND day_number <= 30),
            observation_date TEXT NOT NULL,
            colour_change TEXT DEFAULT '',
            texture_change TEXT DEFAULT '',
            physical_appearance TEXT DEFAULT '',
            mass_grams REAL,
            is_initial_mass INTEGER DEFAULT 0,
            change_level TEXT DEFAULT 'Not Assessed',
            remarks TEXT DEFAULT '',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS observation_photos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            observation_id INTEGER NOT NULL,
            file_path TEXT NOT NULL,
            original_name TEXT DEFAULT '',
            caption TEXT DEFAULT '',
            uploaded_at TEXT NOT NULL,
            FOREIGN KEY (observation_id) REFERENCES observations(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS environmental_readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            day_number INTEGER NOT NULL CHECK(day_number >= 1 AND day_number <= 30),
            reading_date TEXT NOT NULL,
            material_scope TEXT NOT NULL,
            temperature_c REAL,
            moisture_pct REAL,
            moisture_note TEXT DEFAULT '',
            microbial_activity TEXT DEFAULT '',
            soil_condition TEXT DEFAULT '',
            notes TEXT DEFAULT '',
            created_at TEXT NOT NULL
        );
        """
    )
    for key, value in default_cfg.items():
        conn.execute(
            "INSERT OR IGNORE INTO experiment_config (key, value) VALUES (?, ?)",
            (key, str(value)),
        )


def _generate_demo_sample_image(
    filename: str,
    material: str,
    day: int,
    summary_line: str,
    bg_rgb: Tuple[int, int, int],
    sample_rgb: Tuple[int, int, int],
    degradation_stage: int,
) -> Path:
    """Create a clean, watermarked illustrative sample visual stored locally in uploads_demo/."""
    ensure_dirs()
    dest = DEMO_UPLOADS_DIR / filename
    w, h = 640, 420
    img = Image.new("RGB", (w, h), bg_rgb)
    draw = ImageDraw.Draw(img)

    # Frame & header bar
    draw.rectangle([0, 0, w, 54], fill=(27, 67, 50))
    draw.text((18, 16), f"BioTrace Illustrative Visual | {material} - Day {day}", fill=(255, 255, 255))

    # Sample petri/soil tray representation
    draw.rounded_rectangle([40, 76, w - 40, h - 76], radius=18, fill=(248, 250, 249), outline=(180, 200, 185), width=3)

    if material == "Organic Waste":
        # Soil bed + organic fragments progressively shrinking & darkening
        draw.rounded_rectangle([65, 96, w - 65, h - 96], radius=14, fill=(118, 86, 62))
        if degradation_stage == 1:
            draw.rounded_rectangle([140, 145, 310, 265], radius=22, fill=(76, 154, 72), outline=(45, 106, 79), width=3)
            draw.rounded_rectangle([335, 160, 495, 255], radius=20, fill=(230, 126, 34), outline=(168, 82, 15), width=3)
        elif degradation_stage == 4:
            draw.rounded_rectangle([165, 160, 295, 250], radius=18, fill=(104, 82, 52), outline=(72, 56, 36), width=2)
            draw.rounded_rectangle([340, 175, 455, 245], radius=16, fill=(132, 92, 56), outline=(88, 60, 36), width=2)
            # Fungal speckles
            for px, py in [(195, 185), (215, 205), (240, 195), (370, 200), (395, 215)]:
                draw.ellipse([px, py, px + 10, py + 10], fill=(242, 245, 240))
        else:
            for cx, cy, r in [(210, 195, 28), (290, 220, 22), (370, 205, 25), (425, 230, 16)]:
                draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(64, 44, 30), outline=(42, 28, 18))
    elif material == "Paper":
        # Paper strip: crisp on Day 1, slight edge tint on Day 4/7
        fill_c = (250, 247, 238) if degradation_stage == 1 else (238, 231, 214)
        edge_c = (205, 194, 170) if degradation_stage == 1 else (168, 145, 112)
        draw.rectangle([150, 125, 490, 285], fill=fill_c, outline=edge_c, width=4)
        if degradation_stage >= 4:
            draw.rectangle([150, 252, 220, 285], fill=(214, 198, 168))
            draw.line([150, 125, 490, 125], fill=(168, 145, 112), width=3)
    else:
        # Plastic strip: smooth & unchanged across all 7 days
        draw.rectangle([150, 125, 490, 285], fill=(226, 236, 244), outline=(100, 116, 139), width=3)
        draw.line([175, 150, 240, 260], fill=(255, 255, 255), width=4)
        draw.line([210, 145, 265, 240], fill=(241, 245, 249), width=2)

    # Bottom caption & explicit watermark banner
    draw.rectangle([0, h - 62, w, h], fill=(154, 52, 18))
    draw.text((18, h - 52), summary_line[:75], fill=(255, 247, 237))
    draw.text((18, h - 28), "DEMO / ILLUSTRATIVE SAMPLE IMAGE - NOT AN ACTUAL EXPERIMENT PHOTO", fill=(254, 215, 170))

    img.save(dest, format="PNG")
    return dest


def _populate_demo_db() -> None:
    """Seed data/biotrace_demo.db and uploads_demo/ with editable 7-day demonstration records."""
    ensure_dirs()
    # Clear existing demo photos on disk first
    for f in DEMO_UPLOADS_DIR.iterdir():
        if f.is_file() and f.name != ".gitkeep":
            try:
                f.unlink()
            except OSError:
                pass

    now = datetime.now().isoformat(timespec="seconds")
    with get_connection(demo_mode=True) as conn:
        _create_schema(conn, DEMO_CONFIG)
        conn.execute("DELETE FROM observation_photos")
        conn.execute("DELETE FROM observations")
        conn.execute("DELETE FROM environmental_readings")
        conn.execute("DELETE FROM experiment_config")

        for key, value in DEMO_CONFIG.items():
            conn.execute(
                "INSERT INTO experiment_config (key, value) VALUES (?, ?)",
                (key, str(value)),
            )
        conn.execute(
            "INSERT OR REPLACE INTO experiment_config (key, value) VALUES ('demo_state', 'populated')"
        )

        obs_id_map: Dict[Tuple[str, int], int] = {}
        for row in DEMO_OBSERVATIONS:
            cur = conn.execute(
                """
                INSERT INTO observations (
                    material, day_number, observation_date, colour_change,
                    texture_change, physical_appearance, mass_grams,
                    is_initial_mass, change_level, remarks, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    row["material"],
                    int(row["day_number"]),
                    row["observation_date"],
                    row["colour_change"],
                    row["texture_change"],
                    row["physical_appearance"],
                    row["mass_grams"],
                    int(row["is_initial_mass"]),
                    row["change_level"],
                    row["remarks"],
                    now,
                    now,
                ),
            )
            obs_id_map[(row["material"], int(row["day_number"]))] = int(cur.lastrowid)

        for er in DEMO_ENV_READINGS:
            conn.execute(
                """
                INSERT INTO environmental_readings (
                    day_number, reading_date, material_scope, temperature_c,
                    moisture_pct, moisture_note, microbial_activity,
                    soil_condition, notes, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    int(er["day_number"]),
                    er["reading_date"],
                    er["material_scope"],
                    er["temperature_c"],
                    er["moisture_pct"],
                    er["moisture_note"],
                    er["microbial_activity"],
                    er["soil_condition"],
                    er["notes"],
                    now,
                ),
            )

        # Generate illustrative sample visuals for Day 1, Day 4, Day 7 of each material
        sample_specs = [
            ("Organic Waste", 1, "demo_organic_d1.png", "Fresh peel baseline (50.0 g) prior to soil burial", (236, 245, 239), (76, 154, 72), 1),
            ("Organic Waste", 4, "demo_organic_d4.png", "Mid-week softening, browning & white fungal mycelia (43.2 g)", (236, 245, 239), (104, 82, 52), 4),
            ("Organic Waste", 7, "demo_organic_d7.png", "Day 7 partial disintegration & humic fragments (33.5 g)", (236, 245, 239), (64, 44, 30), 7),
            ("Paper", 1, "demo_paper_d1.png", "Day 1 baseline dry uncoated paper strip (10.0 g)", (246, 244, 236), (250, 247, 238), 1),
            ("Paper", 4, "demo_paper_d4.png", "Day 4 mild edge dampness; strip intact (10.1 g)", (246, 244, 236), (238, 231, 214), 4),
            ("Paper", 7, "demo_paper_d7.png", "Day 7 minor edge tinting; structurally intact (9.7 g)", (246, 244, 236), (238, 231, 214), 7),
            ("Plastic", 1, "demo_plastic_d1.png", "Day 1 baseline smooth polymer film strip (10.0 g)", (241, 245, 249), (226, 236, 244), 1),
            ("Plastic", 4, "demo_plastic_d4.png", "Day 4 unchanged hydrophobic polymer surface (10.0 g)", (241, 245, 249), (226, 236, 244), 4),
            ("Plastic", 7, "demo_plastic_d7.png", "Day 7 zero visible biodegradation (10.0 g)", (241, 245, 249), (226, 236, 244), 7),
        ]
        for mat, day, fname, cap, bg_c, sm_c, stage in sample_specs:
            _generate_demo_sample_image(fname, mat, day, cap, bg_c, sm_c, stage)
            obs_id = obs_id_map.get((mat, day))
            if obs_id:
                rel_p = str(Path("uploads_demo") / fname)
                conn.execute(
                    """
                    INSERT INTO observation_photos (
                        observation_id, file_path, original_name, caption, uploaded_at
                    ) VALUES (?, ?, ?, ?, ?)
                    """,
                    (obs_id, rel_p, fname, f"[DEMO SAMPLE] {cap}", now),
                )


def init_db() -> None:
    """Initialize both Actual Experiment DB (empty/clean) and Demo DB (seeded once if uninitialized)."""
    ensure_dirs()
    with get_connection(demo_mode=False) as conn:
        _create_schema(conn, DEFAULT_CONFIG)

    with get_connection(demo_mode=True) as conn:
        _create_schema(conn, DEMO_CONFIG)
        row = conn.execute(
            "SELECT value FROM experiment_config WHERE key = 'demo_state'"
        ).fetchone()
    if row is None:
        _populate_demo_db()


def load_demo_data() -> None:
    """Populate/reload the 7-day demonstration dataset into biotrace_demo.db."""
    _populate_demo_db()


def reset_demo_data() -> None:
    """Reset the demonstration dataset back to its original 7-day sample values."""
    _populate_demo_db()


def clear_demo_data() -> None:
    """Clear all records from the demonstration database without touching actual experimental data."""
    init_db()
    with get_connection(demo_mode=True) as conn:
        photos = conn.execute("SELECT file_path FROM observation_photos").fetchall()
        conn.execute("DELETE FROM observation_photos")
        conn.execute("DELETE FROM observations")
        conn.execute("DELETE FROM environmental_readings")
        conn.execute("DELETE FROM experiment_config")
        for key, value in DEFAULT_CONFIG.items():
            conn.execute(
                "INSERT INTO experiment_config (key, value) VALUES (?, ?)",
                (key, str(value)),
            )
        conn.execute(
            "INSERT OR REPLACE INTO experiment_config (key, value) VALUES ('demo_state', 'cleared')"
        )

    for row in photos:
        _safe_unlink(row["file_path"], demo_mode=True)
    for f in DEMO_UPLOADS_DIR.iterdir():
        if f.is_file() and f.name != ".gitkeep":
            try:
                f.unlink()
            except OSError:
                pass


def get_config(demo_mode: bool = False) -> Dict[str, str]:
    """Return experiment configuration dictionary for active mode."""
    init_db()
    base = DEMO_CONFIG if demo_mode else DEFAULT_CONFIG
    with get_connection(demo_mode=demo_mode) as conn:
        rows = conn.execute("SELECT key, value FROM experiment_config").fetchall()
    cfg = dict(base)
    for row in rows:
        cfg[row["key"]] = row["value"]
    return cfg


def update_config(updates: Dict[str, Any], demo_mode: bool = False) -> None:
    """Persist configuration updates to the active SQLite database."""
    init_db()
    with get_connection(demo_mode=demo_mode) as conn:
        for key, value in updates.items():
            conn.execute(
                """
                INSERT INTO experiment_config (key, value)
                VALUES (?, ?)
                ON CONFLICT(key) DO UPDATE SET value = excluded.value
                """,
                (key, "" if value is None else str(value)),
            )


def get_observations_df(demo_mode: bool = False) -> pd.DataFrame:
    """Fetch all observations sorted by day_number and material from active DB."""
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
        "created_at",
        "updated_at",
    ]
    init_db()
    with get_connection(demo_mode=demo_mode) as conn:
        rows = conn.execute(
            "SELECT * FROM observations ORDER BY day_number ASC, observation_date ASC, material ASC, id ASC"
        ).fetchall()
    if not rows:
        return pd.DataFrame(columns=cols)
    return pd.DataFrame([dict(r) for r in rows])


def add_observation(
    material: str,
    day_number: int,
    observation_date: str,
    colour_change: str,
    texture_change: str,
    physical_appearance: str,
    mass_grams: Optional[float],
    is_initial_mass: bool,
    change_level: str,
    remarks: str,
    demo_mode: bool = False,
) -> int:
    """Insert a new observation record into the active database and return its ID."""
    init_db()
    now = datetime.now().isoformat(timespec="seconds")
    with get_connection(demo_mode=demo_mode) as conn:
        cur = conn.execute(
            """
            INSERT INTO observations (
                material, day_number, observation_date, colour_change,
                texture_change, physical_appearance, mass_grams,
                is_initial_mass, change_level, remarks, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                material,
                int(day_number),
                observation_date,
                colour_change.strip(),
                texture_change.strip(),
                physical_appearance.strip(),
                mass_grams,
                1 if is_initial_mass else 0,
                change_level,
                remarks.strip(),
                now,
                now,
            ),
        )
        return int(cur.lastrowid)


def update_observation(
    obs_id: int,
    material: str,
    day_number: int,
    observation_date: str,
    colour_change: str,
    texture_change: str,
    physical_appearance: str,
    mass_grams: Optional[float],
    is_initial_mass: bool,
    change_level: str,
    remarks: str,
    demo_mode: bool = False,
) -> None:
    """Update an existing observation record in the active database."""
    init_db()
    now = datetime.now().isoformat(timespec="seconds")
    with get_connection(demo_mode=demo_mode) as conn:
        conn.execute(
            """
            UPDATE observations
            SET material = ?,
                day_number = ?,
                observation_date = ?,
                colour_change = ?,
                texture_change = ?,
                physical_appearance = ?,
                mass_grams = ?,
                is_initial_mass = ?,
                change_level = ?,
                remarks = ?,
                updated_at = ?
            WHERE id = ?
            """,
            (
                material,
                int(day_number),
                observation_date,
                colour_change.strip(),
                texture_change.strip(),
                physical_appearance.strip(),
                mass_grams,
                1 if is_initial_mass else 0,
                change_level,
                remarks.strip(),
                now,
                int(obs_id),
            ),
        )


def delete_observation(obs_id: int, demo_mode: bool = False) -> None:
    """Delete an observation and remove any associated local photo files."""
    init_db()
    with get_connection(demo_mode=demo_mode) as conn:
        photos = conn.execute(
            "SELECT file_path FROM observation_photos WHERE observation_id = ?",
            (int(obs_id),),
        ).fetchall()
        conn.execute("DELETE FROM observations WHERE id = ?", (int(obs_id),))

    for row in photos:
        _safe_unlink(row["file_path"], demo_mode=demo_mode)


def save_uploaded_photo(
    observation_id: int,
    uploaded_file: Any,
    caption: str = "",
    demo_mode: bool = False,
) -> int:
    """Save an uploaded image locally under uploads/ (or uploads_demo/) and link it in SQLite."""
    ensure_dirs()
    ext = Path(uploaded_file.name).suffix.lower()
    if ext not in {".png", ".jpg", ".jpeg", ".webp", ".bmp"}:
        ext = ".png"
    unique_name = f"obs_{observation_id}_{uuid.uuid4().hex[:10]}{ext}"
    dest_dir = _uploads_dir(demo_mode)
    dest_path = dest_dir / unique_name
    dest_path.write_bytes(uploaded_file.getbuffer())

    rel_path = str(Path(_uploads_rel_prefix(demo_mode)) / unique_name)
    now = datetime.now().isoformat(timespec="seconds")
    with get_connection(demo_mode=demo_mode) as conn:
        cur = conn.execute(
            """
            INSERT INTO observation_photos (
                observation_id, file_path, original_name, caption, uploaded_at
            ) VALUES (?, ?, ?, ?, ?)
            """,
            (int(observation_id), rel_path, uploaded_file.name, caption.strip(), now),
        )
        return int(cur.lastrowid)


def replace_photo(
    photo_id: int,
    uploaded_file: Any,
    caption: str = "",
    demo_mode: bool = False,
) -> None:
    """Replace an existing photo's image file and optional caption in-place."""
    ensure_dirs()
    with get_connection(demo_mode=demo_mode) as conn:
        row = conn.execute(
            "SELECT observation_id, file_path, caption FROM observation_photos WHERE id = ?",
            (int(photo_id),),
        ).fetchone()
        if not row:
            return
        old_path = row["file_path"]
        obs_id = int(row["observation_id"])
        final_caption = caption.strip() if caption.strip() else str(row["caption"] or "")

        ext = Path(uploaded_file.name).suffix.lower()
        if ext not in {".png", ".jpg", ".jpeg", ".webp", ".bmp"}:
            ext = ".png"
        unique_name = f"obs_{obs_id}_{uuid.uuid4().hex[:10]}{ext}"
        dest_path = _uploads_dir(demo_mode) / unique_name
        dest_path.write_bytes(uploaded_file.getbuffer())
        rel_path = str(Path(_uploads_rel_prefix(demo_mode)) / unique_name)
        now = datetime.now().isoformat(timespec="seconds")

        conn.execute(
            """
            UPDATE observation_photos
            SET file_path = ?, original_name = ?, caption = ?, uploaded_at = ?
            WHERE id = ?
            """,
            (rel_path, uploaded_file.name, final_caption, now, int(photo_id)),
        )

    _safe_unlink(old_path, demo_mode=demo_mode)


def get_photos_df(demo_mode: bool = False) -> pd.DataFrame:
    """Return photos joined with their observation metadata from active DB."""
    cols = [
        "photo_id",
        "observation_id",
        "file_path",
        "original_name",
        "caption",
        "uploaded_at",
        "material",
        "day_number",
        "observation_date",
        "remarks",
    ]
    init_db()
    with get_connection(demo_mode=demo_mode) as conn:
        rows = conn.execute(
            """
            SELECT p.id AS photo_id,
                   p.observation_id,
                   p.file_path,
                   p.original_name,
                   p.caption,
                   p.uploaded_at,
                   o.material,
                   o.day_number,
                   o.observation_date,
                   o.remarks
            FROM observation_photos p
            JOIN observations o ON o.id = p.observation_id
            ORDER BY o.day_number ASC, o.material ASC, p.uploaded_at DESC
            """
        ).fetchall()
    if not rows:
        return pd.DataFrame(columns=cols)
    return pd.DataFrame([dict(r) for r in rows])


def delete_photo(photo_id: int, demo_mode: bool = False) -> None:
    """Delete a single photo record and its file on disk."""
    init_db()
    with get_connection(demo_mode=demo_mode) as conn:
        row = conn.execute(
            "SELECT file_path FROM observation_photos WHERE id = ?",
            (int(photo_id),),
        ).fetchone()
        conn.execute("DELETE FROM observation_photos WHERE id = ?", (int(photo_id),))
    if row:
        _safe_unlink(row["file_path"], demo_mode=demo_mode)


def get_env_readings_df(demo_mode: bool = False) -> pd.DataFrame:
    """Fetch environmental readings from active DB."""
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
        "created_at",
    ]
    init_db()
    with get_connection(demo_mode=demo_mode) as conn:
        rows = conn.execute(
            "SELECT * FROM environmental_readings ORDER BY day_number ASC, reading_date ASC, id ASC"
        ).fetchall()
    if not rows:
        return pd.DataFrame(columns=cols)
    return pd.DataFrame([dict(r) for r in rows])


def add_env_reading(
    day_number: int,
    reading_date: str,
    material_scope: str,
    temperature_c: Optional[float],
    moisture_pct: Optional[float],
    moisture_note: str,
    microbial_activity: str,
    soil_condition: str,
    notes: str,
    demo_mode: bool = False,
) -> int:
    """Save an environmental reading into the active DB."""
    init_db()
    now = datetime.now().isoformat(timespec="seconds")
    with get_connection(demo_mode=demo_mode) as conn:
        cur = conn.execute(
            """
            INSERT INTO environmental_readings (
                day_number, reading_date, material_scope, temperature_c,
                moisture_pct, moisture_note, microbial_activity,
                soil_condition, notes, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                int(day_number),
                reading_date,
                material_scope,
                temperature_c,
                moisture_pct,
                moisture_note.strip(),
                microbial_activity.strip(),
                soil_condition.strip(),
                notes.strip(),
                now,
            ),
        )
        return int(cur.lastrowid)


def update_env_reading(
    reading_id: int,
    day_number: int,
    reading_date: str,
    material_scope: str,
    temperature_c: Optional[float],
    moisture_pct: Optional[float],
    moisture_note: str,
    microbial_activity: str,
    soil_condition: str,
    notes: str,
    demo_mode: bool = False,
) -> None:
    """Update an existing environmental reading in the active DB."""
    init_db()
    with get_connection(demo_mode=demo_mode) as conn:
        conn.execute(
            """
            UPDATE environmental_readings
            SET day_number = ?,
                reading_date = ?,
                material_scope = ?,
                temperature_c = ?,
                moisture_pct = ?,
                moisture_note = ?,
                microbial_activity = ?,
                soil_condition = ?,
                notes = ?
            WHERE id = ?
            """,
            (
                int(day_number),
                reading_date,
                material_scope,
                temperature_c,
                moisture_pct,
                moisture_note.strip(),
                microbial_activity.strip(),
                soil_condition.strip(),
                notes.strip(),
                int(reading_id),
            ),
        )


def delete_env_reading(reading_id: int, demo_mode: bool = False) -> None:
    """Delete an environmental reading from the active DB."""
    init_db()
    with get_connection(demo_mode=demo_mode) as conn:
        conn.execute("DELETE FROM environmental_readings WHERE id = ?", (int(reading_id),))


def reset_all_experimental_data() -> None:
    """Clear all genuine user experimental records (biotrace.db & uploads/). Never touches Demo DB."""
    init_db()
    with get_connection(demo_mode=False) as conn:
        photos = conn.execute("SELECT file_path FROM observation_photos").fetchall()
        conn.execute("DELETE FROM observation_photos")
        conn.execute("DELETE FROM observations")
        conn.execute("DELETE FROM environmental_readings")
        conn.execute("DELETE FROM experiment_config")
        for key, value in DEFAULT_CONFIG.items():
            conn.execute(
                "INSERT INTO experiment_config (key, value) VALUES (?, ?)",
                (key, str(value)),
            )

    for row in photos:
        _safe_unlink(row["file_path"], demo_mode=False)

    if UPLOADS_DIR.exists():
        for f in UPLOADS_DIR.iterdir():
            if f.is_file() and f.name != ".gitkeep":
                try:
                    f.unlink()
                except OSError:
                    pass


def resolve_photo_path(rel_or_abs: str) -> Path:
    """Resolve stored relative path against project root."""
    p = Path(rel_or_abs)
    return p if p.is_absolute() else BASE_DIR / p


def _safe_unlink(rel_or_abs: str, demo_mode: bool = False) -> None:
    """Remove a file safely if it exists inside the active uploads directory."""
    try:
        target = resolve_photo_path(rel_or_abs).resolve()
        allowed_roots = [UPLOADS_DIR.resolve(), DEMO_UPLOADS_DIR.resolve()]
        if any(root in target.parents for root in allowed_roots) and target.exists() and target.is_file():
            target.unlink()
    except OSError:
        pass
