import json
from werkzeug.security import generate_password_hash
from db.catalog import BREAK_SCENARIOS, MISSIONS, TIMED_CHALLENGES, WORLDS


def seed_all(db):
    """Idempotent seed/upgrade for all 6 worlds, 42 missions, achievements, challenges, break mode, and NPCs."""
    # 1. Worlds (upsert so Phase 1 DB upgrades cleanly)
    for slug, order_idx, name, subtitle, diff, story, color, req, impl in WORLDS:
        db.execute(
            """INSERT INTO worlds (slug, order_index, name, subtitle, difficulty, story, theme_color, required_missions_to_unlock, is_implemented)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
               ON CONFLICT(slug) DO UPDATE SET
                   name = excluded.name,
                   subtitle = excluded.subtitle,
                   difficulty = excluded.difficulty,
                   story = excluded.story,
                   theme_color = excluded.theme_color,
                   required_missions_to_unlock = excluded.required_missions_to_unlock,
                   is_implemented = excluded.is_implemented""",
            (slug, order_idx, name, subtitle, diff, story, color, req, impl),
        )

    world_rows = {r["slug"]: r["id"] for r in db.execute("SELECT id, slug FROM worlds").fetchall()}

    # 2. Upsert all 42 missions & replace their lesson/quiz/lab definitions cleanly
    for m in MISSIONS:
        wid = world_rows[m["world_slug"]]
        objectives = [
            "Complete interactive Phaser 3 Mini-Game (20 XP)",
            "Study English/Hinglish Learning Room (30 XP)",
            "Verify Practical Lab inside isolated container (50 XP)",
            "Pass Clearance Quiz (30 XP)",
        ]
        if m["is_boss"]:
            objectives.append("Boss Battle Victory Bonus (+150 XP total mission value)")

        # Match either by slug or by (world_id, mission_number) for Phase 1 upgrades
        existing_by_pos = db.execute(
            "SELECT id FROM missions WHERE world_id = ? AND mission_number = ?",
            (wid, m["mission_number"]),
        ).fetchone()

        if existing_by_pos:
            mid = existing_by_pos["id"]
            db.execute(
                """UPDATE missions
                   SET slug = ?, title = ?, subtitle = ?, story = ?, briefing = ?,
                       objectives_json = ?, minigame_json = ?, lab_setup_cmd = ?,
                       is_boss = ?, is_playable = 1, xp_reward = ?, coin_reward = ?
                   WHERE id = ?""",
                (
                    m["slug"], m["title"], m["subtitle"], m["story"], m["briefing"],
                    json.dumps(objectives), json.dumps(m["minigame"]), m["lab_setup_cmd"],
                    m["is_boss"], m["xp_reward"], m["coin_reward"], mid,
                ),
            )
        else:
            cur = db.execute(
                """INSERT INTO missions (world_id, mission_number, slug, title, subtitle, story, briefing,
                                         objectives_json, minigame_json, lab_setup_cmd, is_boss, is_playable, xp_reward, coin_reward)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?, ?)""",
                (
                    wid, m["mission_number"], m["slug"], m["title"], m["subtitle"], m["story"], m["briefing"],
                    json.dumps(objectives), json.dumps(m["minigame"]), m["lab_setup_cmd"],
                    m["is_boss"], m["xp_reward"], m["coin_reward"],
                ),
            )
            mid = cur.lastrowid

        # Lesson
        les = m["lesson"]
        db.execute("DELETE FROM lessons WHERE mission_id = ?", (mid,))
        db.execute(
            """INSERT INTO lessons (mission_id, title, english_content_json, hinglish_content_json, technical_notes_json, examples_json, xp_reward)
               VALUES (?, ?, ?, ?, ?, ?, 30)""",
            (
                mid, les["title"], json.dumps(les["english"]), json.dumps(les["hinglish"]),
                json.dumps(les["notes"]), json.dumps(les["examples"]),
            ),
        )

        # Quiz + Questions
        db.execute("DELETE FROM quizzes WHERE mission_id = ?", (mid,))
        q_cur = db.execute(
            "INSERT INTO quizzes (mission_id, title, passing_score, xp_reward) VALUES (?, ?, 66, 30)",
            (mid, f"{m['title']} – Security Clearance Quiz"),
        )
        quiz_id = q_cur.lastrowid
        for idx, q in enumerate(m["questions"], start=1):
            db.execute(
                """INSERT INTO quiz_questions (quiz_id, question_order, question_text, options_json, correct_index, hint, explanation)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (quiz_id, idx, q["text"], json.dumps(q["options"]), q["correct_index"], q["hint"], q["explanation"]),
            )

        # Lab Tasks
        db.execute("DELETE FROM lab_tasks WHERE mission_id = ?", (mid,))
        for idx, lt in enumerate(m["lab_tasks"], start=1):
            db.execute(
                """INSERT INTO lab_tasks (mission_id, task_order, title, instruction, hint, check_command, expected_substring)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (mid, idx, lt["title"], lt["instruction"], lt["hint"], lt["check_command"], lt["expected_substring"]),
            )

    # 3. Achievements (upsert)
    achievements = [
        ("first-login", "Command Center Cadet", "Enlisted in CloudLab and initialized your engineer profile.", "shield-check", "#00d4ff", 10, 25),
        ("minigame-ace", "Signal Router", "Completed your first interactive DevOps mini-game.", "cpu", "#ff7a00", 15, 20),
        ("lab-pioneer", "Container Diver", "Completed a live practical lab inside an isolated Docker container.", "terminal", "#10b981", 25, 40),
        ("linux-savior", "Savior of Linux City Sector 7", "Completed Mission 01: Save the Linux City.", "award", "#fbbf24", 50, 75),
        ("quiz-whiz", "Zero-Error Clearance", "Passed a mission quiz with a 100% score.", "zap", "#a855f7", 20, 30),
        ("world-1-master", "Linux City Hero", "Defeated the Linux Boss Battle and saved Linux City.", "shield", "#00d4ff", 75, 100),
        ("world-2-master", "Docker Factory Commander", "Defeated the Docker Boss Battle and restored container assembly.", "box", "#ff7a00", 75, 100),
        ("world-3-master", "Cloud Kingdom Guardian", "Defeated the Cloud Boss Battle and secured the architecture.", "cloud", "#38bdf8", 75, 100),
        ("world-4-master", "Terraform Architect", "Defeated the Terraform Boss Battle with declarative IaC.", "layers", "#a855f7", 75, 100),
        ("world-5-master", "Ansible Fleet Marshal", "Defeated the Ansible Boss Battle across multi-tier servers.", "cpu", "#f59e0b", 75, 100),
        ("world-6-master", "DevOps Master Legend", "Defeated the Final CI/CD Boss Battle and saved the universe!", "trophy", "#ef4444", 150, 250),
        ("chaos-breaker", "Chaos Troubleshooter", "Intentionally broke and repaired a system in Break Something Mode.", "wrench", "#10b981", 30, 40),
        ("speed-responder", "Rapid Incident Responder", "Cleared a timed Challenge Mode incident before the clock expired.", "clock", "#ff7a00", 25, 30),
    ]
    for slug, name, desc, icon, color, xpb, cb in achievements:
        db.execute(
            """INSERT INTO achievements (slug, name, description, icon, badge_color, xp_bonus, coin_bonus)
               VALUES (?, ?, ?, ?, ?, ?, ?)
               ON CONFLICT(slug) DO UPDATE SET
                   name = excluded.name, description = excluded.description,
                   badge_color = excluded.badge_color, xp_bonus = excluded.xp_bonus, coin_bonus = excluded.coin_bonus""",
            (slug, name, desc, icon, color, xpb, cb),
        )

    # 4. Daily Challenges
    challenges = [
        ("daily-pwd", "30-Second Recon: Current Path", "Which Linux command prints the absolute path of your current working directory?", "3-letter command starting with p...", "pwd", 25, 20),
        ("daily-hidden", "Spot the Hidden Beacon", "Which flag do you add to `ls` to view hidden files starting with a dot (`.`)?", "Try -a or -la", "-a", 25, 20),
        ("daily-parent", "Step Back One Directory", "Type the exact command to move up one directory level in Linux.", "Uses two dots after cd", "cd ..", 30, 25),
        ("daily-docker-ps", "Inspect Stopped Containers", "Which Docker command lists ALL containers including stopped ones?", "docker ps with all flag", "docker ps -a", 30, 25),
        ("daily-tf-plan", "Preview Infrastructure Changes", "Which Terraform command previews changes before provisioning?", "terraform ...", "terraform plan", 30, 25),
    ]
    for slug, title, desc, hint, ans, xp, coin in challenges:
        db.execute(
            """INSERT INTO daily_challenges (slug, title, description, command_hint, expected_answer, xp_reward, coin_reward)
               VALUES (?, ?, ?, ?, ?, ?, ?)
               ON CONFLICT(slug) DO UPDATE SET title = excluded.title, description = excluded.description""",
            (slug, title, desc, hint, ans, xp, coin),
        )

    # 5. Break Something Scenarios
    for row in BREAK_SCENARIOS:
        db.execute(
            """INSERT INTO break_scenarios (slug, category, title, description, break_instruction, fix_instruction,
                                            setup_cmd, break_check_cmd, break_expected, fix_check_cmd, fix_expected, xp_reward, coin_reward)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
               ON CONFLICT(slug) DO UPDATE SET
                   title = excluded.title, description = excluded.description,
                   break_instruction = excluded.break_instruction, fix_instruction = excluded.fix_instruction,
                   setup_cmd = excluded.setup_cmd, break_check_cmd = excluded.break_check_cmd,
                   break_expected = excluded.break_expected, fix_check_cmd = excluded.fix_check_cmd,
                   fix_expected = excluded.fix_expected""",
            row,
        )

    # 6. Timed Challenges
    for slug, cat, title, prompt, opts, cidx, exp, tlim, xp, coin in TIMED_CHALLENGES:
        db.execute(
            """INSERT INTO timed_challenges (slug, category, title, prompt, options_json, correct_index, explanation, time_limit_sec, xp_reward, coin_reward)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
               ON CONFLICT(slug) DO UPDATE SET
                   title = excluded.title, prompt = excluded.prompt, options_json = excluded.options_json,
                   correct_index = excluded.correct_index, explanation = excluded.explanation""",
            (slug, cat, title, prompt, json.dumps(opts), cidx, exp, tlim, xp, coin),
        )

    # 7. Seed NPC Leaderboard Engineers if absent
    npcs = [
        ("NovaKube", "nova@cloudlab.sim", "cyber-sentinel", 1420, 980, 10, "Automation Engineer", 14, 2, 11),
        ("KernelVex", "vex@cloudlab.sim", "neural-hacker", 890, 620, 6, "Cloud Explorer", 8, 1, 7),
        ("AriaByte", "aria@cloudlab.sim", "cloud-architect", 510, 390, 4, "Container Specialist", 4, 0, 5),
        ("ZeroDayKai", "kai@cloudlab.sim", "ops-ranger", 240, 180, 2, "Linux Explorer", 2, 0, 3),
    ]
    dummy_hash = generate_password_hash("npc-locked-account-do-not-login")
    for uname, email, avatar, xp, coins, lvl, rank_t, cm, bb, streak in npcs:
        existing_u = db.execute("SELECT id FROM users WHERE username = ?", (uname,)).fetchone()
        if not existing_u:
            db.execute(
                "INSERT INTO users (username, email, password_hash, is_npc) VALUES (?, ?, ?, 1)",
                (uname, email, dummy_hash),
            )
            uid = db.execute("SELECT id FROM users WHERE username = ?", (uname,)).fetchone()["id"]
            db.execute(
                """INSERT INTO player_profiles (user_id, avatar, xp, coins, level, rank_title, completed_missions_count, boss_battles_count)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (uid, avatar, xp, coins, lvl, rank_t, cm, bb),
            )
            db.execute(
                "INSERT INTO daily_streaks (user_id, current_streak, longest_streak) VALUES (?, ?, ?)",
                (uid, streak, streak),
            )
            db.execute(
                """INSERT INTO leaderboard (user_id, username, avatar, rank_title, level, xp, completed_missions, current_streak, boss_battles)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (uid, uname, avatar, rank_t, lvl, xp, cm, streak, bb),
            )

    db.commit()
