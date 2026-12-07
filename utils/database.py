"""SQLite persistence layer and photo storage helpers for BioTrace.

Maintains strict physical separation between:
- Actual Experiment Database: data/biotrace.db & uploads/
- Illustrative Demo Database: data/biotrace_demo.db & uploads_demo/
"""

from __future__ import annotations

import shutil
import sqlite3
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd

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
REF_PHOTOS_DIR = BASE_DIR / "assets" / "photos"
DB_PATH = DATA_DIR / "biotrace.db"
DEMO_DB_PATH = DATA_DIR / "biotrace_demo.db"
DEMO_SEED_VERSION = "2"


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


def _ensure_data_source_column(conn: sqlite3.Connection, table_name: str, default_source: str) -> None:
    """Add data_source column to existing tables if upgrading from an older schema."""
    cols = {r["name"] for r in conn.execute(f"PRAGMA table_info({table_name})").fetchall()}
    if "data_source" not in cols:
        conn.execute(
            f"ALTER TABLE {table_name} ADD COLUMN data_source TEXT NOT NULL DEFAULT '{default_source}'"
        )


def _create_schema(conn: sqlite3.Connection, default_cfg: Dict[str, str], demo_mode: bool = False) -> None:
    default_source = "sample" if demo_mode else "actual"
    conn.executescript(
        f"""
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
            data_source TEXT NOT NULL DEFAULT '{default_source}',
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
            data_source TEXT NOT NULL DEFAULT '{default_source}',
            created_at TEXT NOT NULL
        );
        """
    )
    _ensure_data_source_column(conn, "observations", default_source)
    _ensure_data_source_column(conn, "environmental_readings", default_source)
    for key, value in default_cfg.items():
        conn.execute(
            "INSERT OR IGNORE INTO experiment_config (key, value) VALUES (?, ?)",
            (key, str(value)),
        )


def _populate_demo_db() -> None:
    """Seed data/biotrace_demo.db and uploads_demo/ with editable 7-day sample records and genuine reference photos."""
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
        _create_schema(conn, DEMO_CONFIG, demo_mode=True)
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
        conn.execute(
            "INSERT OR REPLACE INTO experiment_config (key, value) VALUES ('demo_seed_version', ?)",
            (DEMO_SEED_VERSION,),
        )

        obs_id_map: Dict[Tuple[str, int], int] = {}
        for row in DEMO_OBSERVATIONS:
            cur = conn.execute(
                """
                INSERT INTO observations (
                    material, day_number, observation_date, colour_change,
                    texture_change, physical_appearance, mass_grams,
                    is_initial_mass, change_level, remarks, data_source, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'sample', ?, ?)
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
                    soil_condition, notes, data_source, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'sample', ?)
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

        # Link genuine local reference photographs (stored in assets/photos/) to sample observations
        reference_photo_specs = [
            ("Organic Waste", 1, "organic_banana_peel.jpg", "Reference photo: Real banana peel (fresh organic waste material)"),
            ("Organic Waste", 2, "organic_veg_scraps.jpg", "Reference photo: Fresh vegetable and fruit scraps"),
            ("Organic Waste", 4, "organic_compost_soil.jpg", "Reference photo: Organic scraps decomposing in compost soil"),
            ("Organic Waste", 7, "organic_decomposing.jpg", "Reference photo: Decomposing banana peel in moist soil"),
            ("Paper", 1, "paper_uncoated_strips.jpg", "Reference photo: Uncoated paper strips (baseline cellulosic material)"),
            ("Paper", 4, "paper_moist_soil.jpg", "Reference photo: Uncoated paper fibre placed on moist soil"),
            ("Paper", 7, "paper_texture.jpg", "Reference photo: Uncoated paper texture and surface creasing"),
            ("Plastic", 1, "plastic_ldpe_film.jpg", "Reference photo: Conventional LDPE (04) plastic film material"),
            ("Plastic", 4, "plastic_in_soil.jpg", "Reference photo: Polyethylene plastic film placed over soil"),
            ("Plastic", 7, "plastic_clear_film.jpg", "Reference photo: Unchanged clear conventional polyethylene film"),
        ]
        for mat, day, src_name, cap in reference_photo_specs:
            src_path = REF_PHOTOS_DIR / src_name
            obs_id = obs_id_map.get((mat, day))
            if obs_id and src_path.exists() and src_path.is_file():
                dest_name = f"ref_{src_name}"
                shutil.copy2(src_path, DEMO_UPLOADS_DIR / dest_name)
                rel_p = str(Path("uploads_demo") / dest_name)
                conn.execute(
                    """
                    INSERT INTO observation_photos (
                        observation_id, file_path, original_name, caption, uploaded_at
                    ) VALUES (?, ?, ?, ?, ?)
                    """,
                    (obs_id, rel_p, src_name, cap, now),
                )


def init_db() -> None:
    """Initialize both Actual Experiment DB (empty/clean) and Demo DB (seeded once if uninitialized)."""
    ensure_dirs()
    with get_connection(demo_mode=False) as conn:
        _create_schema(conn, DEFAULT_CONFIG, demo_mode=False)

    with get_connection(demo_mode=True) as conn:
        _create_schema(conn, DEMO_CONFIG, demo_mode=True)
        row = conn.execute(
            "SELECT value FROM experiment_config WHERE key = 'demo_state'"
        ).fetchone()
        ver_row = conn.execute(
            "SELECT value FROM experiment_config WHERE key = 'demo_seed_version'"
        ).fetchone()
    if row is None or (row["value"] == "populated" and (ver_row is None or ver_row["value"] != DEMO_SEED_VERSION)):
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
        "data_source",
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
    data_source = "sample" if demo_mode else "actual"
    with get_connection(demo_mode=demo_mode) as conn:
        cur = conn.execute(
            """
            INSERT INTO observations (
                material, day_number, observation_date, colour_change,
                texture_change, physical_appearance, mass_grams,
                is_initial_mass, change_level, remarks, data_source, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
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
                data_source,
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
        "data_source",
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
    data_source = "sample" if demo_mode else "actual"
    with get_connection(demo_mode=demo_mode) as conn:
        cur = conn.execute(
            """
            INSERT INTO environmental_readings (
                day_number, reading_date, material_scope, temperature_c,
                moisture_pct, moisture_note, microbial_activity,
                soil_condition, notes, data_source, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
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
                data_source,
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
