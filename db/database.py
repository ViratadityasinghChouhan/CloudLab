import sqlite3
from pathlib import Path
from flask import current_app, g


def get_db():
    """Return a per-request database connection with dict-like row access."""
    if "db" not in g:
        db_path = current_app.config["DATABASE_PATH"]
        conn = sqlite3.connect(db_path, detect_types=sqlite3.PARSE_DECLTYPES)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        g.db = conn
    return g.db


def close_db(e=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def _ensure_column(db, table: str, column: str, ddl: str):
    cols = {r["name"] for r in db.execute(f"PRAGMA table_info({table})").fetchall()}
    if column not in cols:
        db.execute(f"ALTER TABLE {table} ADD COLUMN {column} {ddl}")


def init_db():
    """Initialize schema, run lightweight migrations, and seed full CloudLab catalog."""
    db = get_db()
    schema_path = Path(__file__).resolve().parent / "schema.sql"
    with open(schema_path, "r", encoding="utf-8") as f:
        db.executescript(f.read())

    _ensure_column(db, "missions", "minigame_json", "TEXT NOT NULL DEFAULT '{}'")
    _ensure_column(db, "missions", "lab_setup_cmd", "TEXT NOT NULL DEFAULT ''")

    # Migrate legacy Phase 1 lab_sessions table so mission_id is nullable and break_scenario_id exists
    ls_cols = {r["name"] for r in db.execute("PRAGMA table_info(lab_sessions)").fetchall()}
    if "break_scenario_id" not in ls_cols:
        db.execute("DROP TABLE IF EXISTS lab_sessions")
        db.execute("""
            CREATE TABLE lab_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_token TEXT NOT NULL UNIQUE,
                user_id INTEGER NOT NULL,
                mission_id INTEGER,
                break_scenario_id INTEGER,
                container_name TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'active',
                completed_tasks_json TEXT NOT NULL DEFAULT '[]',
                created_at TEXT NOT NULL DEFAULT (datetime('now')),
                expires_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY (mission_id) REFERENCES missions(id) ON DELETE CASCADE,
                FOREIGN KEY (break_scenario_id) REFERENCES break_scenarios(id) ON DELETE CASCADE
            )
        """)
    db.commit()

    from db.seed import seed_all
    seed_all(db)
