from db.database import get_db

RANKS = [
    (3500, "DevOps Master"),
    (2400, "Automation Engineer"),
    (1600, "Infrastructure Architect"),
    (1000, "Cloud Explorer"),
    (550, "Container Specialist"),
    (200, "Linux Explorer"),
    (0, "Rookie Engineer"),
]


def compute_level_and_rank(xp: int):
    level = 1 + (xp // 150)
    rank_title = "Rookie Engineer"
    for threshold, title in RANKS:
        if xp >= threshold:
            rank_title = title
            break
    xp_in_level = xp % 150
    xp_needed = 150
    return level, rank_title, xp_in_level, xp_needed


def sync_leaderboard(db, user_id: int):
    row = db.execute(
        """SELECT u.username, p.avatar, p.rank_title, p.level, p.xp,
                  p.completed_missions_count, p.boss_battles_count,
                  COALESCE(ds.current_streak, 1) AS current_streak
           FROM users u
           JOIN player_profiles p ON p.user_id = u.id
           LEFT JOIN daily_streaks ds ON ds.user_id = u.id
           WHERE u.id = ?""",
        (user_id,),
    ).fetchone()
    if not row:
        return
    db.execute(
        """INSERT INTO leaderboard (user_id, username, avatar, rank_title, level, xp, completed_missions, current_streak, boss_battles, updated_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))
           ON CONFLICT(user_id) DO UPDATE SET
               username = excluded.username,
               avatar = excluded.avatar,
               rank_title = excluded.rank_title,
               level = excluded.level,
               xp = excluded.xp,
               completed_missions = excluded.completed_missions,
               current_streak = excluded.current_streak,
               boss_battles = excluded.boss_battles,
               updated_at = datetime('now')""",
        (
            user_id, row["username"], row["avatar"], row["rank_title"], row["level"],
            row["xp"], row["completed_missions_count"], row["current_streak"], row["boss_battles_count"],
        ),
    )


def award_xp_and_coins(db, user_id: int, xp_delta: int, coin_delta: int, source: str, mission_id=None, note=""):
    profile = db.execute("SELECT xp, coins FROM player_profiles WHERE user_id = ?", (user_id,)).fetchone()
    if not profile:
        return None
    new_xp = profile["xp"] + xp_delta
    new_coins = profile["coins"] + coin_delta
    new_level, new_rank, _, _ = compute_level_and_rank(new_xp)

    db.execute(
        """UPDATE player_profiles
           SET xp = ?, coins = ?, level = ?, rank_title = ?, updated_at = datetime('now')
           WHERE user_id = ?""",
        (new_xp, new_coins, new_level, new_rank, user_id),
    )
    db.execute(
        """INSERT INTO rewards (user_id, mission_id, source, xp_amount, coin_amount, note)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (user_id, mission_id, source, xp_delta, coin_delta, note),
    )
    sync_leaderboard(db, user_id)
    return {"xp": new_xp, "coins": new_coins, "level": new_level, "rank_title": new_rank}


def grant_achievement(db, user_id: int, achievement_slug: str):
    ach = db.execute("SELECT * FROM achievements WHERE slug = ?", (achievement_slug,)).fetchone()
    if not ach:
        return None
    already = db.execute(
        "SELECT 1 FROM user_achievements WHERE user_id = ? AND achievement_id = ?",
        (user_id, ach["id"]),
    ).fetchone()
    if already:
        return None

    db.execute(
        "INSERT INTO user_achievements (user_id, achievement_id) VALUES (?, ?)",
        (user_id, ach["id"]),
    )
    if ach["xp_bonus"] > 0 or ach["coin_bonus"] > 0:
        award_xp_and_coins(
            db, user_id, ach["xp_bonus"], ach["coin_bonus"],
            source=f"achievement:{achievement_slug}",
            note=f"Unlocked badge: {ach['name']}",
        )
    return dict(ach)


def is_mission_unlocked_for_user(db, user_id: int, mission_id: int) -> bool:
    mission = db.execute(
        """SELECT m.id, m.world_id, m.mission_number, w.order_index, w.required_missions_to_unlock
           FROM missions m JOIN worlds w ON w.id = m.world_id
           WHERE m.id = ?""",
        (mission_id,),
    ).fetchone()
    if not mission:
        return False

    profile = db.execute("SELECT completed_missions_count FROM player_profiles WHERE user_id = ?", (user_id,)).fetchone()
    completed_total = profile["completed_missions_count"] if profile else 0
    if completed_total < mission["required_missions_to_unlock"]:
        return False

    if mission["mission_number"] == 1:
        return True

    prev = db.execute(
        """SELECT up.status
           FROM missions m
           LEFT JOIN user_progress up ON up.mission_id = m.id AND up.user_id = ?
           WHERE m.world_id = ? AND m.mission_number = ?""",
        (user_id, mission["world_id"], mission["mission_number"] - 1),
    ).fetchone()
    return bool(prev and prev["status"] == "completed")


def ensure_mission_progress_row(db, user_id: int, mission_id: int):
    row = db.execute(
        "SELECT * FROM user_progress WHERE user_id = ? AND mission_id = ?",
        (user_id, mission_id),
    ).fetchone()
    unlocked = is_mission_unlocked_for_user(db, user_id, mission_id)
    if row:
        if row["status"] == "locked" and unlocked:
            db.execute("UPDATE user_progress SET status = 'unlocked' WHERE id = ?", (row["id"],))
            row = db.execute("SELECT * FROM user_progress WHERE id = ?", (row["id"],)).fetchone()
        return row
    default_status = "unlocked" if unlocked else "locked"
    db.execute(
        "INSERT INTO user_progress (user_id, mission_id, status) VALUES (?, ?, ?)",
        (user_id, mission_id, default_status),
    )
    return db.execute(
        "SELECT * FROM user_progress WHERE user_id = ? AND mission_id = ?",
        (user_id, mission_id),
    ).fetchone()


def check_and_finalize_mission(db, user_id: int, mission_id: int):
    """Verify all 4 required mission stages are done before marking mission completed and granting completion bonus."""
    prog = db.execute(
        "SELECT * FROM user_progress WHERE user_id = ? AND mission_id = ?",
        (user_id, mission_id),
    ).fetchone()
    if not prog:
        return {"mission_completed": False, "unlocked_achievements": []}

    all_done = (
        prog["minigame_done"] == 1
        and prog["lesson_done"] == 1
        and prog["lab_done"] == 1
        and prog["quiz_done"] == 1
    )
    if not all_done or prog["status"] == "completed":
        return {"mission_completed": prog["status"] == "completed", "unlocked_achievements": []}

    mission = db.execute(
        """SELECT m.*, w.order_index
           FROM missions m JOIN worlds w ON w.id = m.world_id
           WHERE m.id = ?""",
        (mission_id,),
    ).fetchone()

    db.execute(
        "UPDATE user_progress SET status = 'completed', completed_at = datetime('now') WHERE id = ?",
        (prog["id"],),
    )
    db.execute(
        """UPDATE player_profiles
           SET completed_missions_count = completed_missions_count + 1,
               boss_battles_count = boss_battles_count + ?
           WHERE user_id = ?""",
        (1 if mission["is_boss"] else 0, user_id),
    )

    unlocked_achievements = []
    boss_bonus_xp = 150 if mission["is_boss"] else 0
    award_xp_and_coins(
        db, user_id, boss_bonus_xp, mission["coin_reward"],
        source="boss_completion" if mission["is_boss"] else "mission_completion",
        mission_id=mission_id,
        note=f"Completed {mission['title']}",
    )

    if mission["slug"] == "save-the-linux-city":
        ach = grant_achievement(db, user_id, "linux-savior")
        if ach:
            unlocked_achievements.append(ach)

    if mission["is_boss"]:
        ach = grant_achievement(db, user_id, f"world-{mission['order_index']}-master")
        if ach:
            unlocked_achievements.append(ach)

    # Unlock next mission in same world OR first mission of next world
    next_m = db.execute(
        "SELECT id FROM missions WHERE world_id = ? AND mission_number = ?",
        (mission["world_id"], mission["mission_number"] + 1),
    ).fetchone()
    if not next_m:
        next_w = db.execute(
            "SELECT id FROM worlds WHERE order_index = ?",
            (mission["order_index"] + 1,),
        ).fetchone()
        if next_w:
            next_m = db.execute(
                "SELECT id FROM missions WHERE world_id = ? AND mission_number = 1",
                (next_w["id"],),
            ).fetchone()

    if next_m and is_mission_unlocked_for_user(db, user_id, next_m["id"]):
        db.execute(
            """INSERT INTO user_progress (user_id, mission_id, status) VALUES (?, ?, 'unlocked')
               ON CONFLICT(user_id, mission_id) DO UPDATE SET
               status = CASE WHEN status = 'locked' THEN 'unlocked' ELSE status END""",
            (user_id, next_m["id"]),
        )

    sync_leaderboard(db, user_id)
    return {"mission_completed": True, "unlocked_achievements": unlocked_achievements}


def get_player_summary(user_id: int):
    db = get_db()
    row = db.execute(
        """SELECT u.id, u.username, u.email, u.created_at,
                  p.avatar, p.xp, p.coins, p.level, p.rank_title,
                  p.completed_missions_count, p.boss_battles_count, p.preferred_lang,
                  COALESCE(ds.current_streak, 1) AS current_streak,
                  COALESCE(ds.longest_streak, 1) AS longest_streak
           FROM users u
           JOIN player_profiles p ON p.user_id = u.id
           LEFT JOIN daily_streaks ds ON ds.user_id = u.id
           WHERE u.id = ?""",
        (user_id,),
    ).fetchone()
    if not row:
        return None

    level, rank_title, xp_in_level, xp_needed = compute_level_and_rank(row["xp"])
    total_missions = db.execute("SELECT COUNT(*) FROM missions").fetchone()[0]
    badges = [
        dict(r)
        for r in db.execute(
            """SELECT a.*, ua.earned_at
               FROM achievements a
               JOIN user_achievements ua ON ua.achievement_id = a.id
               WHERE ua.user_id = ?
               ORDER BY ua.earned_at DESC""",
            (user_id,),
        ).fetchall()
    ]

    summary = dict(row)
    summary["level"] = level
    summary["rank_title"] = rank_title
    summary["xp_in_level"] = xp_in_level
    summary["xp_needed"] = xp_needed
    summary["xp_percent"] = min(100, int((xp_in_level / xp_needed) * 100))
    summary["total_missions"] = total_missions
    summary["badges"] = badges
    summary["badges_count"] = len(badges)
    return summary
