-- CloudLab – The DevOps Mission Universe
-- SQLite schema (standard SQL types for straightforward PostgreSQL migration)

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    is_npc INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS player_profiles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL UNIQUE,
    avatar TEXT NOT NULL DEFAULT 'cyber-sentinel',
    xp INTEGER NOT NULL DEFAULT 0,
    coins INTEGER NOT NULL DEFAULT 50,
    level INTEGER NOT NULL DEFAULT 1,
    rank_title TEXT NOT NULL DEFAULT 'Rookie Engineer',
    completed_missions_count INTEGER NOT NULL DEFAULT 0,
    boss_battles_count INTEGER NOT NULL DEFAULT 0,
    preferred_lang TEXT NOT NULL DEFAULT 'en',
    updated_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS worlds (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    slug TEXT NOT NULL UNIQUE,
    order_index INTEGER NOT NULL,
    name TEXT NOT NULL,
    subtitle TEXT NOT NULL,
    difficulty TEXT NOT NULL,
    story TEXT NOT NULL,
    theme_color TEXT NOT NULL DEFAULT '#00d4ff',
    required_missions_to_unlock INTEGER NOT NULL DEFAULT 0,
    is_implemented INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS missions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    world_id INTEGER NOT NULL,
    mission_number INTEGER NOT NULL,
    slug TEXT NOT NULL UNIQUE,
    title TEXT NOT NULL,
    subtitle TEXT NOT NULL,
    story TEXT NOT NULL,
    briefing TEXT NOT NULL,
    objectives_json TEXT NOT NULL,
    minigame_json TEXT NOT NULL DEFAULT '{}',
    lab_setup_cmd TEXT NOT NULL DEFAULT '',
    is_boss INTEGER NOT NULL DEFAULT 0,
    is_playable INTEGER NOT NULL DEFAULT 1,
    xp_reward INTEGER NOT NULL DEFAULT 130,
    coin_reward INTEGER NOT NULL DEFAULT 100,
    FOREIGN KEY (world_id) REFERENCES worlds(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS lessons (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    mission_id INTEGER NOT NULL UNIQUE,
    title TEXT NOT NULL,
    english_content_json TEXT NOT NULL,
    hinglish_content_json TEXT NOT NULL,
    technical_notes_json TEXT NOT NULL,
    examples_json TEXT NOT NULL,
    xp_reward INTEGER NOT NULL DEFAULT 30,
    FOREIGN KEY (mission_id) REFERENCES missions(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS quizzes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    mission_id INTEGER NOT NULL UNIQUE,
    title TEXT NOT NULL,
    passing_score INTEGER NOT NULL DEFAULT 66,
    xp_reward INTEGER NOT NULL DEFAULT 30,
    FOREIGN KEY (mission_id) REFERENCES missions(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS quiz_questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    quiz_id INTEGER NOT NULL,
    question_order INTEGER NOT NULL,
    question_text TEXT NOT NULL,
    options_json TEXT NOT NULL,
    correct_index INTEGER NOT NULL,
    hint TEXT NOT NULL,
    explanation TEXT NOT NULL,
    FOREIGN KEY (quiz_id) REFERENCES quizzes(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS lab_tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    mission_id INTEGER NOT NULL,
    task_order INTEGER NOT NULL,
    title TEXT NOT NULL,
    instruction TEXT NOT NULL,
    hint TEXT NOT NULL,
    check_command TEXT NOT NULL,
    expected_substring TEXT NOT NULL,
    FOREIGN KEY (mission_id) REFERENCES missions(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS user_progress (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    mission_id INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'locked', -- locked, unlocked, in_progress, completed
    minigame_done INTEGER NOT NULL DEFAULT 0,
    lesson_done INTEGER NOT NULL DEFAULT 0,
    lab_done INTEGER NOT NULL DEFAULT 0,
    quiz_done INTEGER NOT NULL DEFAULT 0,
    quiz_score INTEGER NOT NULL DEFAULT 0,
    completed_at TEXT,
    UNIQUE(user_id, mission_id),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (mission_id) REFERENCES missions(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS achievements (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    slug TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    description TEXT NOT NULL,
    icon TEXT NOT NULL,
    badge_color TEXT NOT NULL DEFAULT '#00d4ff',
    xp_bonus INTEGER NOT NULL DEFAULT 0,
    coin_bonus INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS user_achievements (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    achievement_id INTEGER NOT NULL,
    earned_at TEXT NOT NULL DEFAULT (datetime('now')),
    UNIQUE(user_id, achievement_id),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (achievement_id) REFERENCES achievements(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS rewards (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    mission_id INTEGER,
    source TEXT NOT NULL,
    xp_amount INTEGER NOT NULL DEFAULT 0,
    coin_amount INTEGER NOT NULL DEFAULT 0,
    note TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS daily_streaks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL UNIQUE,
    current_streak INTEGER NOT NULL DEFAULT 1,
    longest_streak INTEGER NOT NULL DEFAULT 1,
    last_active_date TEXT NOT NULL DEFAULT (date('now')),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS leaderboard (
    user_id INTEGER PRIMARY KEY,
    username TEXT NOT NULL,
    avatar TEXT NOT NULL,
    rank_title TEXT NOT NULL,
    level INTEGER NOT NULL DEFAULT 1,
    xp INTEGER NOT NULL DEFAULT 0,
    completed_missions INTEGER NOT NULL DEFAULT 0,
    current_streak INTEGER NOT NULL DEFAULT 1,
    boss_battles INTEGER NOT NULL DEFAULT 0,
    updated_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS daily_challenges (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    slug TEXT NOT NULL UNIQUE,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    command_hint TEXT NOT NULL,
    expected_answer TEXT NOT NULL,
    xp_reward INTEGER NOT NULL DEFAULT 25,
    coin_reward INTEGER NOT NULL DEFAULT 20
);

CREATE TABLE IF NOT EXISTS user_daily_challenges (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    challenge_id INTEGER NOT NULL,
    completed_date TEXT NOT NULL DEFAULT (date('now')),
    UNIQUE(user_id, challenge_id, completed_date),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (challenge_id) REFERENCES daily_challenges(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS lab_sessions (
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
);

CREATE TABLE IF NOT EXISTS break_scenarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    slug TEXT NOT NULL UNIQUE,
    category TEXT NOT NULL,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    break_instruction TEXT NOT NULL,
    fix_instruction TEXT NOT NULL,
    setup_cmd TEXT NOT NULL,
    break_check_cmd TEXT NOT NULL,
    break_expected TEXT NOT NULL,
    fix_check_cmd TEXT NOT NULL,
    fix_expected TEXT NOT NULL,
    xp_reward INTEGER NOT NULL DEFAULT 40,
    coin_reward INTEGER NOT NULL DEFAULT 30
);

CREATE TABLE IF NOT EXISTS user_break_completions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    scenario_id INTEGER NOT NULL,
    completed_at TEXT NOT NULL DEFAULT (datetime('now')),
    UNIQUE(user_id, scenario_id),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (scenario_id) REFERENCES break_scenarios(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS timed_challenges (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    slug TEXT NOT NULL UNIQUE,
    category TEXT NOT NULL,
    title TEXT NOT NULL,
    prompt TEXT NOT NULL,
    options_json TEXT NOT NULL,
    correct_index INTEGER NOT NULL,
    explanation TEXT NOT NULL,
    time_limit_sec INTEGER NOT NULL DEFAULT 30,
    xp_reward INTEGER NOT NULL DEFAULT 30,
    coin_reward INTEGER NOT NULL DEFAULT 25
);
