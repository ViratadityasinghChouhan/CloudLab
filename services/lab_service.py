import json
import secrets
import subprocess
from datetime import datetime, timedelta
from pathlib import Path
from flask import current_app
from db.database import get_db
from services.game_service import (
    award_xp_and_coins,
    check_and_finalize_mission,
    ensure_mission_progress_row,
    grant_achievement,
)

MAX_CMD_LEN = 500


def _run_docker(args, timeout=10):
    return subprocess.run(
        ["docker", *args],
        capture_output=True,
        text=True,
        timeout=timeout,
    )


def check_docker_ready():
    """Check whether Docker daemon is reachable and the Linux lab image exists."""
    image = current_app.config["LAB_IMAGE"]
    try:
        info = _run_docker(["info", "--format", "{{.ServerVersion}}"], timeout=5)
        if info.returncode != 0:
            err = (info.stderr or info.stdout or "").strip()
            return False, f"Docker daemon is not running or unreachable ({err}). Start Docker Desktop first."
        img = _run_docker(["image", "inspect", image], timeout=5)
        if img.returncode != 0:
            lab_dir = Path(current_app.root_path) / "docker" / "linux-lab"
            if lab_dir.is_dir():
                build = _run_docker(["build", "-t", image, str(lab_dir)], timeout=120)
                if build.returncode == 0:
                    return True, None
                b_err = (build.stderr or build.stdout or "").strip()
                return False, f"Failed to build '{image}': {b_err}"
            return False, (
                f"Lab image '{image}' is not built yet. Run: "
                f"docker build -t {image} docker/linux-lab"
            )
        return True, None
    except FileNotFoundError:
        return False, "Docker CLI was not found on PATH. Install Docker Desktop to run isolated labs."
    except subprocess.TimeoutExpired:
        return False, "Docker daemon timed out while checking status."


def cleanup_expired_sessions(db):
    expired = db.execute(
        "SELECT id, container_name FROM lab_sessions WHERE status = 'active' AND expires_at <= datetime('now')"
    ).fetchall()
    for row in expired:
        try:
            _run_docker(["rm", "-f", row["container_name"]], timeout=5)
        except Exception:
            pass
        db.execute("UPDATE lab_sessions SET status = 'expired' WHERE id = ?", (row["id"],))
    if expired:
        db.commit()


def start_or_resume_lab(user_id: int, mission_id: int = None, break_scenario_id: int = None):
    db = get_db()
    cleanup_expired_sessions(db)

    ready, err = check_docker_ready()
    if not ready:
        return None, err

    if break_scenario_id is not None:
        existing = db.execute(
            """SELECT * FROM lab_sessions
               WHERE user_id = ? AND break_scenario_id = ? AND status = 'active'
               ORDER BY id DESC LIMIT 1""",
            (user_id, break_scenario_id),
        ).fetchone()
    else:
        existing = db.execute(
            """SELECT * FROM lab_sessions
               WHERE user_id = ? AND mission_id = ? AND status = 'active'
               ORDER BY id DESC LIMIT 1""",
            (user_id, mission_id),
        ).fetchone()

    if existing:
        inspect = _run_docker(["inspect", "-f", "{{.State.Running}}", existing["container_name"]], timeout=5)
        if inspect.returncode == 0 and inspect.stdout.strip() == "true":
            return dict(existing), None
        db.execute("UPDATE lab_sessions SET status = 'stopped' WHERE id = ?", (existing["id"],))
        db.commit()

    return _spawn_new_container(db, user_id, mission_id=mission_id, break_scenario_id=break_scenario_id)


def _spawn_new_container(db, user_id: int, mission_id: int = None, break_scenario_id: int = None):
    token = secrets.token_hex(12)
    tag = f"b{break_scenario_id}" if break_scenario_id is not None else f"m{mission_id}"
    container_name = f"cloudlab-{tag}-u{user_id}-{token[:8]}"
    cfg = current_app.config
    ttl = cfg["LAB_SESSION_TTL_SECONDS"]

    setup_cmd = ""
    if break_scenario_id is not None:
        sc = db.execute("SELECT setup_cmd FROM break_scenarios WHERE id = ?", (break_scenario_id,)).fetchone()
        setup_cmd = sc["setup_cmd"] if sc else ""
    elif mission_id is not None:
        m = db.execute("SELECT lab_setup_cmd FROM missions WHERE id = ?", (mission_id,)).fetchone()
        setup_cmd = m["lab_setup_cmd"] if m else ""

    init_cmd = f"{setup_cmd} ; sleep {ttl}" if setup_cmd.strip() else f"sleep {ttl}"

    res = _run_docker([
        "run", "-d", "--rm",
        "--name", container_name,
        "--network", "none",
        "--memory", cfg["LAB_MEMORY_LIMIT"],
        "--cpus", cfg["LAB_CPU_LIMIT"],
        "--pids-limit", cfg["LAB_PIDS_LIMIT"],
        "--cap-drop", "ALL",
        "--security-opt", "no-new-privileges",
        "-u", cfg["LAB_CONTAINER_USER"],
        "-w", f"/home/{cfg['LAB_CONTAINER_USER']}",
        cfg["LAB_IMAGE"],
        "sh", "-c", init_cmd,
    ], timeout=15)

    if res.returncode != 0:
        err_msg = (res.stderr or res.stdout or "Failed to launch isolated container.").strip()
        return None, f"Container launch failed: {err_msg}"

    expires_at = (datetime.utcnow() + timedelta(seconds=ttl)).strftime("%Y-%m-%d %H:%M:%S")
    db.execute(
        """INSERT INTO lab_sessions (session_token, user_id, mission_id, break_scenario_id, container_name, status, expires_at)
           VALUES (?, ?, ?, ?, ?, 'active', ?)""",
        (token, user_id, mission_id, break_scenario_id, container_name, expires_at),
    )
    db.commit()
    row = db.execute("SELECT * FROM lab_sessions WHERE session_token = ?", (token,)).fetchone()
    return dict(row), None


def reset_lab_session(user_id: int, mission_id: int = None, break_scenario_id: int = None):
    db = get_db()
    if break_scenario_id is not None:
        active = db.execute(
            "SELECT id, container_name FROM lab_sessions WHERE user_id = ? AND break_scenario_id = ? AND status = 'active'",
            (user_id, break_scenario_id),
        ).fetchall()
    else:
        active = db.execute(
            "SELECT id, container_name FROM lab_sessions WHERE user_id = ? AND mission_id = ? AND status = 'active'",
            (user_id, mission_id),
        ).fetchall()

    for row in active:
        try:
            _run_docker(["rm", "-f", row["container_name"]], timeout=5)
        except Exception:
            pass
        db.execute("UPDATE lab_sessions SET status = 'reset' WHERE id = ?", (row["id"],))
    db.commit()

    ready, err = check_docker_ready()
    if not ready:
        return None, err
    return _spawn_new_container(db, user_id, mission_id=mission_id, break_scenario_id=break_scenario_id)


def exec_in_lab(user_id: int, session_token: str, command: str, cwd: str = "/home/cadet"):
    command = (command or "").strip()
    if not command:
        return None, "Command cannot be empty."
    if len(command) > MAX_CMD_LEN:
        return None, f"Command exceeds {MAX_CMD_LEN} character limit."

    db = get_db()
    sess = db.execute(
        "SELECT * FROM lab_sessions WHERE session_token = ? AND user_id = ? AND status = 'active'",
        (session_token, user_id),
    ).fetchone()
    if not sess:
        return None, "Lab session expired or invalid. Click 'Reset Lab' to launch a fresh container."

    marker = "__CLOUDLAB_PWD__:"
    safe_cwd = cwd if cwd.startswith("/") else "/home/cadet"
    wrapped = (
        f"cd {json.dumps(safe_cwd)} 2>/dev/null || cd /home/cadet; "
        f"{command}; "
        f"__rc=$?; printf '\\n{marker}%s' \"$(pwd)\"; exit $__rc"
    )

    timeout = current_app.config["LAB_EXEC_TIMEOUT"]
    try:
        res = _run_docker(
            ["exec", "-u", current_app.config["LAB_CONTAINER_USER"], sess["container_name"], "sh", "-c", wrapped],
            timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return {
            "stdout": "",
            "stderr": f"Execution timed out after {timeout}s (safety limit).",
            "exit_code": 124,
            "cwd": safe_cwd,
        }, None

    raw_out = res.stdout or ""
    new_cwd = safe_cwd
    if marker in raw_out:
        out_part, pwd_part = raw_out.rsplit(marker, 1)
        raw_out = out_part.rstrip("\n")
        candidate = pwd_part.strip().splitlines()[0] if pwd_part.strip() else safe_cwd
        if candidate.startswith("/"):
            new_cwd = candidate

    return {
        "stdout": raw_out,
        "stderr": (res.stderr or "").rstrip("\n"),
        "exit_code": res.returncode,
        "cwd": new_cwd,
    }, None


def verify_lab_tasks(user_id: int, mission_id: int, session_token: str):
    db = get_db()
    sess = db.execute(
        """SELECT * FROM lab_sessions
           WHERE session_token = ? AND user_id = ? AND mission_id = ? AND status = 'active'""",
        (session_token, user_id, mission_id),
    ).fetchone()
    if not sess:
        return None, "No active lab session found. Launch or reset the lab first."

    tasks = db.execute(
        "SELECT * FROM lab_tasks WHERE mission_id = ? ORDER BY task_order ASC",
        (mission_id,),
    ).fetchall()

    results = []
    passed_ids = []
    for t in tasks:
        try:
            res = _run_docker(
                ["exec", "-u", current_app.config["LAB_CONTAINER_USER"], sess["container_name"], "sh", "-c", t["check_command"]],
                timeout=6,
            )
            passed = t["expected_substring"] in (res.stdout or "")
        except Exception:
            passed = False

        if passed:
            passed_ids.append(t["id"])
        results.append({
            "id": t["id"],
            "task_order": t["task_order"],
            "title": t["title"],
            "passed": passed,
        })

    db.execute(
        "UPDATE lab_sessions SET completed_tasks_json = ? WHERE id = ?",
        (json.dumps(passed_ids), sess["id"]),
    )

    all_passed = len(tasks) > 0 and len(passed_ids) == len(tasks)
    reward_info = None
    unlocked_achievements = []
    mission_completed = False

    if all_passed:
        prog = ensure_mission_progress_row(db, user_id, mission_id)
        if prog["lab_done"] == 0:
            db.execute(
                """UPDATE user_progress
                   SET lab_done = 1,
                       status = CASE WHEN status = 'unlocked' THEN 'in_progress' ELSE status END
                   WHERE id = ?""",
                (prog["id"],),
            )
            reward_info = award_xp_and_coins(
                db, user_id, 50, 40, source="practical_lab", mission_id=mission_id,
                note="Completed isolated practical lab",
            )
            ach = grant_achievement(db, user_id, "lab-pioneer")
            if ach:
                unlocked_achievements.append(ach)

        fin = check_and_finalize_mission(db, user_id, mission_id)
        mission_completed = fin["mission_completed"]
        unlocked_achievements.extend(fin["unlocked_achievements"])

    db.commit()
    return {
        "tasks": results,
        "all_passed": all_passed,
        "reward": reward_info,
        "unlocked_achievements": unlocked_achievements,
        "mission_completed": mission_completed,
    }, None


def verify_break_scenario(user_id: int, scenario_id: int, session_token: str, phase: str):
    db = get_db()
    sess = db.execute(
        """SELECT * FROM lab_sessions
           WHERE session_token = ? AND user_id = ? AND break_scenario_id = ? AND status = 'active'""",
        (session_token, user_id, scenario_id),
    ).fetchone()
    if not sess:
        return None, "No active Break Mode container found. Launch or reset the sandbox first."

    sc = db.execute("SELECT * FROM break_scenarios WHERE id = ?", (scenario_id,)).fetchone()
    if not sc:
        return None, "Scenario not found."

    cmd = sc["break_check_cmd"] if phase == "break" else sc["fix_check_cmd"]
    expected = sc["break_expected"] if phase == "break" else sc["fix_expected"]

    res = _run_docker(
        ["exec", "-u", current_app.config["LAB_CONTAINER_USER"], sess["container_name"], "sh", "-c", cmd],
        timeout=6,
    )
    combined = (res.stdout or "") + "\n" + (res.stderr or "")
    passed = expected in combined

    reward_info = None
    unlocked_achievements = []
    if phase == "fix" and passed:
        already = db.execute(
            "SELECT 1 FROM user_break_completions WHERE user_id = ? AND scenario_id = ?",
            (user_id, scenario_id),
        ).fetchone()
        if not already:
            db.execute(
                "INSERT INTO user_break_completions (user_id, scenario_id) VALUES (?, ?)",
                (user_id, scenario_id),
            )
            reward_info = award_xp_and_coins(
                db, user_id, sc["xp_reward"], sc["coin_reward"],
                source="break_mode", note=f"Break & Repair: {sc['title']}",
            )
            ach = grant_achievement(db, user_id, "chaos-breaker")
            if ach:
                unlocked_achievements.append(ach)
            db.commit()

    return {
        "phase": phase,
        "passed": passed,
        "reward": reward_info,
        "unlocked_achievements": unlocked_achievements,
    }, None
