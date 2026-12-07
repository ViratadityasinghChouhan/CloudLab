import json
from functools import wraps
from flask import Blueprint, jsonify, request, session
from db.database import get_db
from services.auth_service import authenticate_user, register_user
from services.game_service import (
    award_xp_and_coins,
    check_and_finalize_mission,
    ensure_mission_progress_row,
    get_player_summary,
    grant_achievement,
    is_mission_unlocked_for_user,
)
from services.lab_service import (
    exec_in_lab,
    reset_lab_session,
    start_or_resume_lab,
    verify_break_scenario,
    verify_lab_tasks,
)

api_bp = Blueprint("api", __name__, url_prefix="/api")


def api_login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return jsonify({"ok": False, "error": "Authentication required."}), 401
        return view(*args, **kwargs)
    return wrapped


@api_bp.route("/auth/register", methods=["POST"])
def api_register():
    data = request.get_json(silent=True) or {}
    user, err = register_user(
        data.get("username", ""),
        data.get("email", ""),
        data.get("password", ""),
        data.get("avatar", "cyber-sentinel"),
    )
    if err:
        return jsonify({"ok": False, "error": err}), 400
    session["user_id"] = user["id"]
    session["username"] = user["username"]
    return jsonify({"ok": True, "user": user, "redirect": "/dashboard"})


@api_bp.route("/auth/login", methods=["POST"])
def api_login():
    data = request.get_json(silent=True) or {}
    user, err = authenticate_user(data.get("identifier", ""), data.get("password", ""))
    if err:
        return jsonify({"ok": False, "error": err}), 401
    session["user_id"] = user["id"]
    session["username"] = user["username"]
    return jsonify({"ok": True, "user": user, "redirect": "/dashboard"})


@api_bp.route("/auth/logout", methods=["POST"])
def api_logout():
    session.clear()
    return jsonify({"ok": True, "redirect": "/"})


@api_bp.route("/profile/lang", methods=["POST"])
@api_login_required
def api_set_lang():
    data = request.get_json(silent=True) or {}
    lang = "hinglish" if data.get("lang") == "hinglish" else "en"
    db = get_db()
    db.execute("UPDATE player_profiles SET preferred_lang = ? WHERE user_id = ?", (lang, session["user_id"]))
    db.commit()
    return jsonify({"ok": True, "lang": lang})


@api_bp.route("/mission/<int:mission_id>/minigame/complete", methods=["POST"])
@api_login_required
def api_minigame_complete(mission_id: int):
    data = request.get_json(silent=True) or {}
    score = int(data.get("score", 0))
    required_nodes = int(data.get("nodes_repaired", 0))

    if required_nodes < 4 or score < 100:
        return jsonify({"ok": False, "error": "Repair all 4 server nodes in the mini-game first."}), 400

    db = get_db()
    uid = session["user_id"]
    if not is_mission_unlocked_for_user(db, uid, mission_id):
        return jsonify({"ok": False, "error": "Complete previous missions to unlock this mission."}), 403

    prog = ensure_mission_progress_row(db, uid, mission_id)
    reward = None
    unlocked = []
    if prog["minigame_done"] == 0:
        db.execute(
            """UPDATE user_progress
               SET minigame_done = 1,
                   status = CASE WHEN status = 'unlocked' THEN 'in_progress' ELSE status END
               WHERE id = ?""",
            (prog["id"],),
        )
        reward = award_xp_and_coins(
            db, uid, 20, 15, source="minigame", mission_id=mission_id,
            note="Completed interactive DevOps mini-game",
        )
        ach = grant_achievement(db, uid, "minigame-ace")
        if ach:
            unlocked.append(ach)

    fin = check_and_finalize_mission(db, uid, mission_id)
    unlocked.extend(fin["unlocked_achievements"])
    db.commit()

    return jsonify({
        "ok": True,
        "player": get_player_summary(uid),
        "reward": reward,
        "unlocked_achievements": unlocked,
        "mission_completed": fin["mission_completed"],
    })


@api_bp.route("/mission/<int:mission_id>/lesson/complete", methods=["POST"])
@api_login_required
def api_lesson_complete(mission_id: int):
    data = request.get_json(silent=True) or {}
    if not data.get("acknowledged"):
        return jsonify({"ok": False, "error": "Complete the Learning Room checkpoint first."}), 400

    db = get_db()
    uid = session["user_id"]
    if not is_mission_unlocked_for_user(db, uid, mission_id):
        return jsonify({"ok": False, "error": "Complete previous missions to unlock this mission."}), 403

    prog = ensure_mission_progress_row(db, uid, mission_id)
    reward = None
    if prog["lesson_done"] == 0:
        db.execute(
            """UPDATE user_progress
               SET lesson_done = 1,
                   status = CASE WHEN status = 'unlocked' THEN 'in_progress' ELSE status END
               WHERE id = ?""",
            (prog["id"],),
        )
        reward = award_xp_and_coins(
            db, uid, 30, 20, source="lesson", mission_id=mission_id,
            note="Completed Learning Room module",
        )

    fin = check_and_finalize_mission(db, uid, mission_id)
    db.commit()

    return jsonify({
        "ok": True,
        "player": get_player_summary(uid),
        "reward": reward,
        "unlocked_achievements": fin["unlocked_achievements"],
        "mission_completed": fin["mission_completed"],
    })


@api_bp.route("/mission/<int:mission_id>/quiz/submit", methods=["POST"])
@api_login_required
def api_quiz_submit(mission_id: int):
    data = request.get_json(silent=True) or {}
    answers = data.get("answers", {})
    if not isinstance(answers, dict):
        return jsonify({"ok": False, "error": "Invalid answers payload."}), 400

    db = get_db()
    uid = session["user_id"]
    if not is_mission_unlocked_for_user(db, uid, mission_id):
        return jsonify({"ok": False, "error": "Complete previous missions to unlock this mission."}), 403

    quiz = db.execute("SELECT * FROM quizzes WHERE mission_id = ?", (mission_id,)).fetchone()
    if not quiz:
        return jsonify({"ok": False, "error": "Quiz not found."}), 404

    questions = db.execute(
        "SELECT * FROM quiz_questions WHERE quiz_id = ? ORDER BY question_order ASC",
        (quiz["id"],),
    ).fetchall()

    correct_count = 0
    feedback = []
    for q in questions:
        qid_str = str(q["id"])
        selected = answers.get(qid_str)
        is_correct = selected is not None and int(selected) == q["correct_index"]
        if is_correct:
            correct_count += 1
        feedback.append({
            "question_id": q["id"],
            "correct": is_correct,
            "correct_index": q["correct_index"],
            "explanation": q["explanation"],
        })

    score = int((correct_count / len(questions)) * 100) if questions else 0
    passed = score >= quiz["passing_score"]

    prog = ensure_mission_progress_row(db, uid, mission_id)
    reward = None
    unlocked = []
    mission_completed = prog["status"] == "completed"

    if passed:
        if prog["quiz_done"] == 0:
            db.execute(
                """UPDATE user_progress
                   SET quiz_done = 1, quiz_score = ?,
                       status = CASE WHEN status = 'unlocked' THEN 'in_progress' ELSE status END
                   WHERE id = ?""",
                (score, prog["id"]),
            )
            reward = award_xp_and_coins(
                db, uid, quiz["xp_reward"], 25, source="quiz", mission_id=mission_id,
                note=f"Passed {quiz['title']} ({score}%)",
            )
        else:
            db.execute(
                "UPDATE user_progress SET quiz_score = MAX(quiz_score, ?) WHERE id = ?",
                (score, prog["id"]),
            )

        if score == 100:
            ach = grant_achievement(db, uid, "quiz-whiz")
            if ach:
                unlocked.append(ach)

        fin = check_and_finalize_mission(db, uid, mission_id)
        mission_completed = fin["mission_completed"]
        unlocked.extend(fin["unlocked_achievements"])

    db.commit()
    return jsonify({
        "ok": True,
        "passed": passed,
        "score": score,
        "passing_score": quiz["passing_score"],
        "correct_count": correct_count,
        "total_questions": len(questions),
        "feedback": feedback,
        "reward": reward,
        "unlocked_achievements": unlocked,
        "mission_completed": mission_completed,
        "player": get_player_summary(uid),
    })


@api_bp.route("/lab/start", methods=["POST"])
@api_login_required
def api_lab_start():
    data = request.get_json(silent=True) or {}
    mission_id = int(data.get("mission_id", 0))
    db = get_db()
    if not is_mission_unlocked_for_user(db, session["user_id"], mission_id):
        return jsonify({"ok": False, "error": "Complete previous missions first."}), 403
    sess, err = start_or_resume_lab(session["user_id"], mission_id=mission_id)
    if err:
        return jsonify({"ok": False, "error": err}), 400
    return jsonify({
        "ok": True,
        "session_token": sess["session_token"],
        "container_name": sess["container_name"],
        "expires_at": sess["expires_at"],
        "completed_tasks": json.loads(sess["completed_tasks_json"]),
    })


@api_bp.route("/lab/exec", methods=["POST"])
@api_login_required
def api_lab_exec():
    data = request.get_json(silent=True) or {}
    session_token = data.get("session_token", "")
    command = data.get("command", "")
    cwd = data.get("cwd", "/home/cadet")

    result, err = exec_in_lab(session["user_id"], session_token, command, cwd)
    if err:
        return jsonify({"ok": False, "error": err}), 400
    return jsonify({"ok": True, **result})


@api_bp.route("/lab/verify", methods=["POST"])
@api_login_required
def api_lab_verify():
    data = request.get_json(silent=True) or {}
    mission_id = int(data.get("mission_id", 0))
    session_token = data.get("session_token", "")

    result, err = verify_lab_tasks(session["user_id"], mission_id, session_token)
    if err:
        return jsonify({"ok": False, "error": err}), 400
    return jsonify({
        "ok": True,
        **result,
        "player": get_player_summary(session["user_id"]),
    })


@api_bp.route("/lab/reset", methods=["POST"])
@api_login_required
def api_lab_reset():
    data = request.get_json(silent=True) or {}
    mission_id = int(data.get("mission_id", 0))
    sess, err = reset_lab_session(session["user_id"], mission_id=mission_id)
    if err:
        return jsonify({"ok": False, "error": err}), 400
    return jsonify({
        "ok": True,
        "session_token": sess["session_token"],
        "container_name": sess["container_name"],
        "expires_at": sess["expires_at"],
        "completed_tasks": [],
    })


@api_bp.route("/break/start", methods=["POST"])
@api_login_required
def api_break_start():
    data = request.get_json(silent=True) or {}
    scenario_id = int(data.get("scenario_id", 0))
    sess, err = start_or_resume_lab(session["user_id"], break_scenario_id=scenario_id)
    if err:
        return jsonify({"ok": False, "error": err}), 400
    return jsonify({
        "ok": True,
        "session_token": sess["session_token"],
        "container_name": sess["container_name"],
    })


@api_bp.route("/break/reset", methods=["POST"])
@api_login_required
def api_break_reset():
    data = request.get_json(silent=True) or {}
    scenario_id = int(data.get("scenario_id", 0))
    sess, err = reset_lab_session(session["user_id"], break_scenario_id=scenario_id)
    if err:
        return jsonify({"ok": False, "error": err}), 400
    return jsonify({
        "ok": True,
        "session_token": sess["session_token"],
        "container_name": sess["container_name"],
    })


@api_bp.route("/break/verify", methods=["POST"])
@api_login_required
def api_break_verify():
    data = request.get_json(silent=True) or {}
    scenario_id = int(data.get("scenario_id", 0))
    session_token = data.get("session_token", "")
    phase = data.get("phase", "fix")
    if phase not in ("break", "fix"):
        return jsonify({"ok": False, "error": "Invalid phase."}), 400

    res, err = verify_break_scenario(session["user_id"], scenario_id, session_token, phase)
    if err:
        return jsonify({"ok": False, "error": err}), 400
    return jsonify({"ok": True, **res, "player": get_player_summary(session["user_id"])})


@api_bp.route("/timed-challenge/submit", methods=["POST"])
@api_login_required
def api_timed_challenge_submit():
    data = request.get_json(silent=True) or {}
    challenge_id = int(data.get("challenge_id", 0))
    selected = data.get("selected_index")
    elapsed = float(data.get("elapsed_sec", 999))

    db = get_db()
    uid = session["user_id"]
    tc = db.execute("SELECT * FROM timed_challenges WHERE id = ?", (challenge_id,)).fetchone()
    if not tc:
        return jsonify({"ok": False, "error": "Challenge not found."}), 404

    if elapsed > tc["time_limit_sec"]:
        return jsonify({
            "ok": True,
            "passed": False,
            "timed_out": True,
            "explanation": f"Time expired ({tc['time_limit_sec']}s limit)! {tc['explanation']}",
            "player": get_player_summary(uid),
        })

    is_correct = selected is not None and int(selected) == tc["correct_index"]
    unlocked = []
    reward = None
    if is_correct:
        reward = award_xp_and_coins(
            db, uid, tc["xp_reward"], tc["coin_reward"],
            source="challenge_mode", note=f"Timed Challenge: {tc['title']}",
        )
        ach = grant_achievement(db, uid, "speed-responder")
        if ach:
            unlocked.append(ach)
        db.commit()

    return jsonify({
        "ok": True,
        "passed": is_correct,
        "timed_out": False,
        "explanation": tc["explanation"],
        "reward": reward,
        "unlocked_achievements": unlocked,
        "player": get_player_summary(uid),
    })


@api_bp.route("/challenges/submit", methods=["POST"])
@api_login_required
def api_challenge_submit():
    data = request.get_json(silent=True) or {}
    challenge_id = int(data.get("challenge_id", 0))
    answer = (data.get("answer") or "").strip().lower()

    db = get_db()
    uid = session["user_id"]
    ch = db.execute("SELECT * FROM daily_challenges WHERE id = ?", (challenge_id,)).fetchone()
    if not ch:
        return jsonify({"ok": False, "error": "Challenge not found."}), 404

    already = db.execute(
        "SELECT 1 FROM user_daily_challenges WHERE user_id = ? AND challenge_id = ? AND completed_date = date('now')",
        (uid, challenge_id),
    ).fetchone()
    if already:
        return jsonify({"ok": False, "error": "You already completed this daily challenge today."}), 400

    expected = ch["expected_answer"].strip().lower()
    is_match = answer == expected or (expected == "-a" and answer in {"-a", "-la", "ls -a", "ls -la"})
    if not is_match:
        return jsonify({"ok": False, "error": f"Not quite! Hint: {ch['command_hint']}"}), 400

    db.execute(
        "INSERT INTO user_daily_challenges (user_id, challenge_id) VALUES (?, ?)",
        (uid, challenge_id),
    )
    reward = award_xp_and_coins(
        db, uid, ch["xp_reward"], ch["coin_reward"],
        source="daily_challenge", note=f"Daily Challenge: {ch['title']}",
    )
    db.commit()
    return jsonify({"ok": True, "reward": reward, "player": get_player_summary(uid)})


@api_bp.route("/leaderboard", methods=["GET"])
@api_login_required
def api_leaderboard():
    db = get_db()
    entries = [
        dict(r)
        for r in db.execute(
            "SELECT * FROM leaderboard ORDER BY xp DESC, completed_missions DESC, current_streak DESC"
        ).fetchall()
    ]
    return jsonify({"ok": True, "entries": entries})
