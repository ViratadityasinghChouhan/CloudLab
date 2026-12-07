# CloudLab – The DevOps Mission Universe (Complete Platform)

A futuristic, gamified DevOps adventure platform with **6 Digital Worlds (42 Missions + 6 Boss Battles)**, **Break Something Mode**, **30-Second Challenge Mode**, **Daily Challenges**, **Leaderboard**, **Achievement Vault**, and **isolated Docker container practical labs**.

**Live app:** [Open CloudLab on AWS](http://3.6.93.226:5050)

---

## MacBook Air M1 Setup (Avoid iCloud Desktop Stall)

> **Important macOS Tip**: If your Desktop is synced with iCloud Drive ("Optimize Mac Storage"), macOS may turn `.venv` files into `dataless` cloud placeholders, causing Python imports to hang. Keep the project in a non-iCloud folder like `~/Projects/cloudlab` (or right-click the folder in Finder -> **Keep Downloaded**).

```bash
mkdir -p ~/Projects
cp -R "/Users/virat/Desktop/devops game" ~/Projects/cloudlab
cd ~/Projects/cloudlab
rm -rf .venv
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Build the Isolated Docker Lab Image

Make sure **Docker Desktop** is running, then build (or rebuild) the lab image containing `bash`, `git`, `python3`, `py3-yaml`, `iproute2`, and `cloudlab-tool`:

```bash
docker build -t cloudlab-linux-lab:latest docker/linux-lab
```

### Start CloudLab

```bash
python3 app.py
```

Open the live AWS app: [http://3.6.93.226:5050](http://3.6.93.226:5050).

For a local run, open http://127.0.0.1:5050.
