import json
from functools import wraps
from flask import Blueprint, redirect, render_template, request, session, url_for
from db.database import get_db
from services.game_service import (
    ensure_mission_progress_row,
    get_player_summary,
    is_mission_unlocked_for_user,
)

pages_bp = Blueprint("pages", __name__)


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("pages.login_page"))
        summary = get_player_summary(session["user_id"])
        if not summary:
            session.clear()
            return redirect(url_for("pages.login_page"))
        return view(*args, **kwargs)
    return wrapped


def _load_worlds_with_missions(db, uid, player):
    worlds = [dict(w) for w in db.execute("SELECT * FROM worlds ORDER BY order_index ASC").fetchall()]
    for w in worlds:
        w["is_unlocked"] = player["completed_missions_count"] >= w["required_missions_to_unlock"]
        missions = db.execute(
            """SELECT m.*, COALESCE(up.status, 'locked') AS progress_status
               FROM missions m
               LEFT JOIN user_progress up ON up.mission_id = m.id AND up.user_id = ?
               WHERE m.world_id = ?
               ORDER BY m.mission_number ASC""",
            (uid, w["id"]),
        ).fetchall()
        enriched = []
        for m in missions:
            md = dict(m)
            md["can_launch"] = w["is_unlocked"] and is_mission_unlocked_for_user(db, uid, m["id"])
            if md["progress_status"] == "locked" and md["can_launch"]:
                md["progress_status"] = "unlocked"
            enriched.append(md)
        w["missions"] = enriched
        w["completed_count"] = sum(1 for m in enriched if m["progress_status"] == "completed")
        w["total_count"] = len(enriched)
    return worlds


@pages_bp.route("/")
def landing():
    player = get_player_summary(session["user_id"]) if "user_id" in session else None
    return render_template("landing.html", player=player)


@pages_bp.route("/register")
def register_page():
    if "user_id" in session:
        return redirect(url_for("pages.dashboard"))
    return render_template("register.html")


@pages_bp.route("/login")
def login_page():
    if "user_id" in session:
        return redirect(url_for("pages.dashboard"))
    return render_template("login.html")


@pages_bp.route("/logout")
def logout_page():
    session.clear()
    return redirect(url_for("pages.landing"))


@pages_bp.route("/dashboard")
@login_required
def dashboard():
    db = get_db()
    uid = session["user_id"]
    player = get_player_summary(uid)
    worlds = _load_worlds_with_missions(db, uid, player)

    continue_mission = None
    for w in worlds:
        for m in w["missions"]:
            if m["can_launch"] and m["progress_status"] != "completed":
                continue_mission = {
                    "id": m["id"],
                    "title": m["title"],
                    "mission_number": m["mission_number"],
                    "world_name": w["name"],
                }
                break
        if continue_mission:
            break

    if not continue_mission and worlds and worlds[0]["missions"]:
        m0 = worlds[0]["missions"][0]
        continue_mission = {
            "id": m0["id"],
            "title": m0["title"],
            "mission_number": m0["mission_number"],
            "world_name": worlds[0]["name"],
        }

    top_leaderboard = [
        dict(r)
        for r in db.execute(
            "SELECT * FROM leaderboard ORDER BY xp DESC, completed_missions DESC LIMIT 5"
        ).fetchall()
    ]

    challenges = [
        dict(c)
        for c in db.execute(
            """SELECT dc.*,
                      CASE WHEN udc.id IS NOT NULL THEN 1 ELSE 0 END AS completed_today
               FROM daily_challenges dc
               LEFT JOIN user_daily_challenges udc
                 ON udc.challenge_id = dc.id AND udc.user_id = ? AND udc.completed_date = date('now')""",
            (uid,),
        ).fetchall()
    ]

    return render_template(
        "dashboard.html",
        player=player,
        worlds=worlds,
        continue_mission=continue_mission,
        leaderboard=top_leaderboard,
        challenges=challenges,
    )


@pages_bp.route("/worlds")
@login_required
def worlds_page():
    db = get_db()
    uid = session["user_id"]
    player = get_player_summary(uid)
    worlds = _load_worlds_with_missions(db, uid, player)
    return render_template("worlds.html", player=player, worlds=worlds)


@pages_bp.route("/mission/<int:mission_id>")
@login_required
def mission_page(mission_id: int):
    db = get_db()
    uid = session["user_id"]
    player = get_player_summary(uid)

    mission = db.execute(
        """SELECT m.*, w.name AS world_name, w.slug AS world_slug
           FROM missions m JOIN worlds w ON w.id = m.world_id
           WHERE m.id = ?""",
        (mission_id,),
    ).fetchone()
    if not mission or mission["is_playable"] == 0:
        return redirect(url_for("pages.worlds_page"))

    if not is_mission_unlocked_for_user(db, uid, mission_id):
        return redirect(url_for("pages.worlds_page"))

    progress = dict(ensure_mission_progress_row(db, uid, mission_id))
    db.commit()

    lesson = db.execute("SELECT * FROM lessons WHERE mission_id = ?", (mission_id,)).fetchone()
    quiz = db.execute("SELECT * FROM quizzes WHERE mission_id = ?", (mission_id,)).fetchone()
    questions = []
    if quiz:
        for q in db.execute(
            "SELECT * FROM quiz_questions WHERE quiz_id = ? ORDER BY question_order ASC",
            (quiz["id"],),
        ).fetchall():
            qd = dict(q)
            qd["options"] = json.loads(qd["options_json"])
            questions.append(qd)

    lab_tasks = [
        dict(t)
        for t in db.execute(
            "SELECT id, task_order, title, instruction, hint FROM lab_tasks WHERE mission_id = ? ORDER BY task_order ASC",
            (mission_id,),
        ).fetchall()
    ]

    lesson_data = None
    if lesson:
        lesson_data = {
            "id": lesson["id"],
            "title": lesson["title"],
            "english": json.loads(lesson["english_content_json"]),
            "hinglish": json.loads(lesson["hinglish_content_json"]),
            "notes": json.loads(lesson["technical_notes_json"]),
            "examples": json.loads(lesson["examples_json"]),
            "xp_reward": lesson["xp_reward"],
        }

    mission_dict = dict(mission)
    mission_dict["objectives"] = json.loads(mission["objectives_json"])
    minigame_config = json.loads(mission["minigame_json"] or "{}")
    initial_stage = request.args.get("stage", "story")

    return render_template(
        "mission.html",
        player=player,
        mission=mission_dict,
        minigame_config=minigame_config,
        progress=progress,
        lesson=lesson_data,
        quiz=dict(quiz) if quiz else None,
        questions=questions,
        lab_tasks=lab_tasks,
        initial_stage=initial_stage,
    )


@pages_bp.route("/break-mode")
@login_required
def break_mode_page():
    db = get_db()
    uid = session["user_id"]
    player = get_player_summary(uid)
    scenarios = [
        dict(r)
        for r in db.execute(
            """SELECT bs.*, CASE WHEN ubc.id IS NOT NULL THEN 1 ELSE 0 END AS completed
               FROM break_scenarios bs
               LEFT JOIN user_break_completions ubc
                 ON ubc.scenario_id = bs.id AND ubc.user_id = ?
               ORDER BY bs.id ASC""",
            (uid,),
        ).fetchall()
    ]
    return render_template("break_mode.html", player=player, scenarios=scenarios)


@pages_bp.route("/challenge-mode")
@login_required
def challenge_mode_page():
    db = get_db()
    uid = session["user_id"]
    player = get_player_summary(uid)
    challenges = []
    for r in db.execute("SELECT * FROM timed_challenges ORDER BY id ASC").fetchall():
        d = dict(r)
        d["options"] = json.loads(d["options_json"])
        challenges.append(d)
    return render_template("challenge_mode.html", player=player, challenges=challenges)


@pages_bp.route("/profile")
@login_required
def profile_page():
    db = get_db()
    uid = session["user_id"]
    player = get_player_summary(uid)
    rewards = [
        dict(r)
        for r in db.execute(
            "SELECT * FROM rewards WHERE user_id = ? ORDER BY created_at DESC LIMIT 20",
            (uid,),
        ).fetchall()
    ]
    return render_template("profile.html", player=player, rewards=rewards)


@pages_bp.route("/achievements")
@login_required
def achievements_page():
    db = get_db()
    uid = session["user_id"]
    player = get_player_summary(uid)
    rows = [
        dict(r)
        for r in db.execute(
            """SELECT a.*, ua.earned_at,
                      CASE WHEN ua.id IS NOT NULL THEN 1 ELSE 0 END AS unlocked
               FROM achievements a
               LEFT JOIN user_achievements ua ON ua.achievement_id = a.id AND ua.user_id = ?
               ORDER BY unlocked DESC, a.id ASC""",
            (uid,),
        ).fetchall()
    ]
    return render_template("achievements.html", player=player, achievements=rows)


@pages_bp.route("/leaderboard")
@login_required
def leaderboard_page():
    db = get_db()
    uid = session["user_id"]
    player = get_player_summary(uid)
    entries = [
        dict(r)
        for r in db.execute(
            "SELECT * FROM leaderboard ORDER BY xp DESC, completed_missions DESC, current_streak DESC"
        ).fetchall()
    ]
    return render_template("leaderboard.html", player=player, entries=entries)


@pages_bp.route("/challenges")
@login_required
def challenges_page():
    db = get_db()
    uid = session["user_id"]
    player = get_player_summary(uid)
    challenges = [
        dict(c)
        for c in db.execute(
            """SELECT dc.*,
                      CASE WHEN udc.id IS NOT NULL THEN 1 ELSE 0 END AS completed_today
               FROM daily_challenges dc
               LEFT JOIN user_daily_challenges udc
                 ON udc.challenge_id = dc.id AND udc.user_id = ? AND udc.completed_date = date('now')""",
            (uid,),
        ).fetchall()
    ]
    return render_template("challenges.html", player=player, challenges=challenges)
