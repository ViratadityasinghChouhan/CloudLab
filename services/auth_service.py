import re
from datetime import date, timedelta
from werkzeug.security import generate_password_hash, check_password_hash
from db.database import get_db
from services.game_service import grant_achievement, sync_leaderboard

USERNAME_RE = re.compile(r"^[A-Za-z0-9_-]{3,24}$")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
VALID_AVATARS = {"cyber-sentinel", "neural-hacker", "cloud-architect", "ops-ranger"}


def register_user(username: str, email: str, password: str, avatar: str = "cyber-sentinel"):
    username = (username or "").strip()
    email = (email or "").strip().lower()
    avatar = avatar if avatar in VALID_AVATARS else "cyber-sentinel"

    if not USERNAME_RE.match(username):
        return None, "Callsign must be 3-24 characters (letters, numbers, _ or -)."
    if not EMAIL_RE.match(email):
        return None, "Please enter a valid email address."
    if not password or len(password) < 6:
        return None, "Password must be at least 6 characters."

    db = get_db()
    existing = db.execute(
        "SELECT id FROM users WHERE LOWER(username) = LOWER(?) OR email = ?",
        (username, email),
    ).fetchone()
    if existing:
        return None, "Callsign or email is already registered."

    pw_hash = generate_password_hash(password)
    cur = db.execute(
        "INSERT INTO users (username, email, password_hash, is_npc) VALUES (?, ?, ?, 0)",
        (username, email, pw_hash),
    )
    user_id = cur.lastrowid

    db.execute(
        """INSERT INTO player_profiles (user_id, avatar, xp, coins, level, rank_title)
           VALUES (?, ?, 0, 50, 1, 'Rookie Engineer')""",
        (user_id, avatar),
    )
    db.execute(
        "INSERT INTO daily_streaks (user_id, current_streak, longest_streak) VALUES (?, 1, 1)",
        (user_id,),
    )

    # Unlock Mission 01
    m1 = db.execute("SELECT id FROM missions WHERE slug = 'save-the-linux-city'").fetchone()
    if m1:
        db.execute(
            "INSERT OR IGNORE INTO user_progress (user_id, mission_id, status) VALUES (?, ?, 'unlocked')",
            (user_id, m1["id"]),
        )

    grant_achievement(db, user_id, "first-login")
    sync_leaderboard(db, user_id)
    db.commit()

    return {"id": user_id, "username": username, "avatar": avatar}, None


def authenticate_user(identifier: str, password: str):
    identifier = (identifier or "").strip()
    if not identifier or not password:
        return None, "Please enter your callsign/email and password."

    db = get_db()
    user = db.execute(
        """SELECT u.id, u.username, u.email, u.password_hash, u.is_npc, p.avatar
           FROM users u
           JOIN player_profiles p ON p.user_id = u.id
           WHERE (LOWER(u.username) = LOWER(?) OR LOWER(u.email) = LOWER(?)) AND u.is_npc = 0""",
        (identifier, identifier),
    ).fetchone()

    if not user or not check_password_hash(user["password_hash"], password):
        return None, "Invalid credentials. Access denied."

    update_daily_streak(db, user["id"])
    sync_leaderboard(db, user["id"])
    db.commit()

    return {"id": user["id"], "username": user["username"], "avatar": user["avatar"]}, None


def update_daily_streak(db, user_id: int):
    row = db.execute(
        "SELECT current_streak, longest_streak, last_active_date FROM daily_streaks WHERE user_id = ?",
        (user_id,),
    ).fetchone()
    today = date.today().isoformat()
    yesterday = (date.today() - timedelta(days=1)).isoformat()

    if not row:
        db.execute(
            "INSERT INTO daily_streaks (user_id, current_streak, longest_streak, last_active_date) VALUES (?, 1, 1, ?)",
            (user_id, today),
        )
        return

    if row["last_active_date"] == today:
        return
    elif row["last_active_date"] == yesterday:
        new_streak = row["current_streak"] + 1
    else:
        new_streak = 1

    longest = max(row["longest_streak"], new_streak)
    db.execute(
        "UPDATE daily_streaks SET current_streak = ?, longest_streak = ?, last_active_date = ? WHERE user_id = ?",
        (new_streak, longest, today, user_id),
    )
