import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


class Config:
    # Use a stable environment-provided key in deployments; local development gets an ephemeral key.
    SECRET_KEY = os.environ.get("CLOUDLAB_SECRET_KEY") or os.urandom(32).hex()
    # SQLite default; swap DATABASE_URL for PostgreSQL later
    DATABASE_PATH = os.environ.get("CLOUDLAB_DB_PATH", str(BASE_DIR / "cloudlab.db"))
    DATABASE_URL = os.environ.get("DATABASE_URL", f"sqlite:///{DATABASE_PATH}")

    # Isolated Docker Lab settings
    LAB_IMAGE = os.environ.get("CLOUDLAB_LINUX_IMAGE", "cloudlab-linux-lab:latest")
    LAB_MEMORY_LIMIT = "128m"
    LAB_CPU_LIMIT = "0.5"
    LAB_PIDS_LIMIT = "64"
    LAB_EXEC_TIMEOUT = 8
    LAB_SESSION_TTL_SECONDS = 1800  # 30 minutes
    LAB_CONTAINER_USER = "cadet"
