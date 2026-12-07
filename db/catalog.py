"""Complete CloudLab Universe Catalog: 6 Worlds, 42 Missions, Break Scenarios, and Timed Challenges."""


def _m(
    world_slug, num, slug, title, subtitle, story, briefing,
    mg_title, mg_tasks, mg_pool,
    en_secs, hi_secs, notes, examples,
    lab_setup, lab_tasks,
    questions, is_boss=0,
):
    return {
        "world_slug": world_slug,
        "mission_number": num,
        "slug": slug,
        "title": title,
        "subtitle": subtitle,
        "story": story,
        "briefing": briefing,
        "is_boss": is_boss,
        "xp_reward": 250 if is_boss else 130,
        "coin_reward": 200 if is_boss else 100,
        "minigame": {
            "header": mg_title,
            "tasks": mg_tasks,
            "pool": mg_pool,
        },
        "lesson": {
            "title": f"{title} – Technical Field Guide",
            "english": en_secs,
            "hinglish": hi_secs,
            "notes": notes,
            "examples": examples,
        },
        "lab_setup_cmd": lab_setup,
        "lab_tasks": lab_tasks,
        "questions": questions,
    }


def _sec(h, b):
    return {"heading": h, "body": b}


def _ex(cmd, desc):
    return {"cmd": cmd, "desc": desc}


def _q(text, opts, idx, hint, exp):
    return {"text": text, "options": opts, "correct_index": idx, "hint": hint, "explanation": exp}


def _lt(title, inst, hint, check, expected):
    return {"title": title, "instruction": inst, "hint": hint, "check_command": check, "expected_substring": expected}


def _mg(node, prompt, answer, clue):
    return {"node": node, "prompt": prompt, "answer": answer, "clue": clue}


WORLDS = [
    ("linux-city", 1, "Linux City", "Core OS & CLI Rescue Sector", "Beginner",
     "Linux City is facing critical system failures. Restore navigation, files, permissions, accounts, services, and networking.",
     "#00d4ff", 0, 1),
    ("docker-factory", 2, "Docker Factory", "Container Assembly & Runtime", "Beginner to Intermediate",
     "The Docker Factory has stopped working. Containers are crashing and microservices are offline across every bay.",
     "#ff7a00", 7, 1),
    ("cloud-kingdom", 3, "Cloud Kingdom", "Cloud Infrastructure & Security", "Intermediate",
     "Cloud Kingdom infrastructure is misconfigured. Restore compute nodes, object storage, IAM policies, VPCs, databases, and defenses.",
     "#38bdf8", 14, 1),
    ("terraform-builder", 4, "Terraform Builder", "Infrastructure as Code Forge", "Intermediate to Advanced",
     "The digital infrastructure was wiped. Rebuild networks, servers, state, and reusable modules declaratively with Terraform.",
     "#a855f7", 21, 1),
    ("ansible-kingdom", 5, "Ansible Automation Kingdom", "Fleet Configuration Matrix", "Intermediate to Advanced",
     "Hundreds of servers need synchronized configuration. Replace manual SSH toil with Ansible inventories, playbooks, roles, and handlers.",
     "#f59e0b", 28, 1),
    ("cicd-arena", 6, "CI/CD Arena", "Automated Deployment Coliseum", "Advanced",
     "The deployment pipeline is dead. Repair Git branches, pull requests, automated tests, Docker builds, and continuous delivery.",
     "#ef4444", 35, 1),
]


MISSIONS = [
    # ==================== WORLD 1: LINUX CITY ====================
    _m(
        "linux-city", 1, "save-the-linux-city",
        "Save the Linux City", "Linux Navigation & System Orientation",
        "ALERT: Sector 7 of Linux City has gone dark! Power terminals are unresponsive and the recovery beacon is hidden in the server filesystem.",
        "Use `whoami`, `pwd`, `ls -la`, `cd`, and `cat` inside the isolated server to find the hidden override code and broadcast the recovery beacon.",
        "LINUX CITY // NEURAL COMMAND ROUTER",
        [
            _mg("NODE-01: PATHWAY", "Reveal your current working directory path.", "pwd", "Print Working Directory"),
            _mg("NODE-02: SCANNER", "List ALL files including hidden dotfiles.", "ls -la", "List with -a flag"),
            _mg("NODE-03: PORTAL", "Enter the sector7 directory.", "cd sector7", "Change Directory"),
            _mg("NODE-04: DECODER", "Print distress.log contents to terminal.", "cat distress.log", "Concatenate file output"),
        ],
        ["pwd", "ls -la", "cd sector7", "cat distress.log", "whoami"],
        [
            _sec("1. Checking Identity & Location", "`whoami` prints your active username (`cadet`). `pwd` (Print Working Directory) shows your exact current folder path."),
            _sec("2. Exploring & Moving", "`ls -la` lists all files including hidden dotfiles starting with `.`. `cd <dir>` enters a folder, and `cd ..` steps up one level."),
            _sec("3. Reading Logs", "`cat <file>` displays text file contents directly in your terminal."),
        ],
        [
            _sec("1. Identity aur Location Check Karna", "`whoami` aapka username dikhata hai (`cadet`). `pwd` batata hai aap abhi kis folder me ho."),
            _sec("2. Files Dekhna aur Folder Badalna", "`ls -la` se hidden files (`.`) bhi dikhti hain. `cd <folder>` se andar jaate hain aur `cd ..` se wapas upar."),
            _sec("3. File Padhna", "`cat <file>` file ka poora text terminal par print kar deta hai."),
        ],
        ["Linux paths use `/` forward slashes.", "Commands are strictly case-sensitive.", "Lab sessions run as non-root `cadet` for safety."],
        [_ex("whoami", "Show current user"), _ex("pwd", "Show current path"), _ex("ls -la", "List hidden files"), _ex("cat distress.log", "Read log file")],
        "",
        [
            _lt("Log Operator Identity", "Run `whoami` and save your username to `/home/cadet/operator.txt` (`whoami > /home/cadet/operator.txt`).", "Run: whoami > /home/cadet/operator.txt", "cat /home/cadet/operator.txt 2>/dev/null", "cadet"),
            _lt("Discover Hidden Code & Restore Beacon", "Inspect `/home/cadet/linux_city/sector7` with `ls -la`, read `.override_code`, and write it into `/home/cadet/linux_city/beacon_ack.txt`.", "Run: cat /home/cadet/linux_city/sector7/.override_code then echo CLOUDLAB-SECTOR7-ONLINE > /home/cadet/linux_city/beacon_ack.txt", "cat /home/cadet/linux_city/beacon_ack.txt 2>/dev/null", "CLOUDLAB-SECTOR7-ONLINE"),
            _lt("Initialize Restored Folder", "Create directory `/home/cadet/linux_city/restored` with `mkdir`.", "Run: mkdir -p /home/cadet/linux_city/restored", "test -d /home/cadet/linux_city/restored && echo DIR_READY", "DIR_READY"),
        ],
        [
            _q("Which command prints the full path of your current directory?", ["ls -la", "pwd", "whoami", "cat /"], 1, "Print Working Directory.", "`pwd` prints your current working directory."),
            _q("Which command reveals hidden files starting with a dot (`.`)?", ["ls -a", "cd .", "pwd -h", "cat *"], 0, "Pass the 'all' flag to ls.", "`ls -a` or `ls -la` reveals dotfiles."),
            _q("Which command moves up one directory level?", ["cd /", "cd ~", "cd ..", "pwd .."], 2, "Two dots mean parent directory.", "`cd ..` moves to the parent directory."),
        ],
    ),
    _m(
        "linux-city", 2, "find-the-missing-files",
        "Find the Missing Files", "File Operations (mkdir, touch, cp, mv, rm)",
        "During the Sector 7 surge, configuration files were scattered into `/home/cadet/lost_files` and rogue `.tmp` junk files filled the cache.",
        "Create a clean `archive` directory, create a manifest file with `touch`, copy the key config with `cp`, move the stray log with `mv`, and delete the junk file with `rm`.",
        "LINUX CITY // FILE DISPATCH MATRIX",
        [
            _mg("NODE-01: FORGE", "Create an empty file named status.flag.", "touch status.flag", "Creates an empty file"),
            _mg("NODE-02: CLONE", "Duplicate core.conf to backup.conf.", "cp core.conf backup.conf", "Copy command"),
            _mg("NODE-03: RELOCATE", "Move alert.log into logs/ folder.", "mv alert.log logs/", "Move or rename"),
            _mg("NODE-04: PURGE", "Remove corrupted junk.tmp file.", "rm junk.tmp", "Delete file"),
        ],
        ["touch status.flag", "cp core.conf backup.conf", "mv alert.log logs/", "rm junk.tmp", "mkdir archive"],
        [
            _sec("Creating Files & Folders", "`mkdir -p dir/sub` creates nested folders safely. `touch file.txt` creates an empty file."),
            _sec("Copying, Moving & Deleting", "`cp src dst` copies a file. `mv src dst` moves or renames a file. `rm file` deletes a file permanently (`rm -r dir` deletes folders)."),
        ],
        [
            _sec("Files aur Folders Banana", "`mkdir -p dir/sub` se folders bante hain. `touch file.txt` se khaali file banti hai."),
            _sec("Copy, Move aur Delete", "`cp` file copy karta hai, `mv` move ya rename karta hai, aur `rm` file delete karta hai."),
        ],
        ["`rm` does NOT use a Recycle Bin—double check filenames before deleting.", "`mv` works for both moving across folders and renaming."],
        [_ex("mkdir -p ~/archive", "Create directory"), _ex("touch ~/ready.flag", "Create empty file"), _ex("cp a.conf b.conf", "Copy file"), _ex("mv old.log ~/archive/", "Move file"), _ex("rm junk.tmp", "Remove file")],
        "mkdir -p /home/cadet/lost_files && printf 'PORT=8080\n' > /home/cadet/lost_files/core.conf && printf 'ERR=0\n' > /home/cadet/lost_files/stray.log && printf 'JUNK\n' > /home/cadet/lost_files/corrupt.tmp",
        [
            _lt("Create Archive & Marker", "Create `/home/cadet/archive` using `mkdir` and create `/home/cadet/archive/manifest.txt` using `touch`.", "Run: mkdir -p /home/cadet/archive && touch /home/cadet/archive/manifest.txt", "test -f /home/cadet/archive/manifest.txt && echo OK", "OK"),
            _lt("Copy Core Config", "Copy `/home/cadet/lost_files/core.conf` to `/home/cadet/archive/core.conf` using `cp`.", "Run: cp /home/cadet/lost_files/core.conf /home/cadet/archive/core.conf", "cat /home/cadet/archive/core.conf 2>/dev/null", "PORT=8080"),
            _lt("Move Stray Log & Purge Junk", "Move `/home/cadet/lost_files/stray.log` into `/home/cadet/archive/` and delete `/home/cadet/lost_files/corrupt.tmp` with `rm`.", "Run: mv /home/cadet/lost_files/stray.log /home/cadet/archive/ && rm /home/cadet/lost_files/corrupt.tmp", "test -f /home/cadet/archive/stray.log && test ! -f /home/cadet/lost_files/corrupt.tmp && echo CLEAN", "CLEAN"),
        ],
        [
            _q("Which command creates an empty file or updates its timestamp?", ["mkdir", "touch", "cp", "cat"], 1, "Starts with t...", "`touch` creates an empty file if it doesn't exist."),
            _q("Which command renames `a.txt` to `b.txt`?", ["cp a.txt b.txt", "rm a.txt b.txt", "mv a.txt b.txt", "touch a.txt b.txt"], 2, "Same command used for moving files.", "`mv a.txt b.txt` renames `a.txt` without leaving a duplicate."),
            _q("What flag allows `rm` to delete a non-empty directory?", ["-a", "-r", "-p", "-l"], 1, "Stands for recursive.", "`rm -r` recursively deletes directories and their contents."),
        ],
    ),
    _m(
        "linux-city", 3, "unlock-the-security-gate",
        "Unlock the Security Gate", "File Permissions (chmod, chown)",
        "The Sector 3 Security Gate script `unlock_gate.sh` lost execute permissions, and `secret.key` is readable by everyone (`777`).",
        "Use `ls -l` to inspect permissions, add execute permission to `unlock_gate.sh` (`chmod +x` or `755`), run it, and lock down `secret.key` to `chmod 600`.",
        "LINUX CITY // PERMISSION FIREWALL",
        [
            _mg("NODE-01: INSPECT", "View detailed permissions of files.", "ls -l", "Long listing format"),
            _mg("NODE-02: EXECUTE", "Make script.sh executable for owner.", "chmod +x script.sh", "Add execute bit"),
            _mg("NODE-03: LOCKDOWN", "Allow read/write ONLY for owner (rw-------).", "chmod 600 key.pem", "Numeric 600 mode"),
            _mg("NODE-04: OWNERSHIP", "Change file owner to cadet.", "chown cadet app.conf", "Change owner"),
        ],
        ["ls -l", "chmod +x script.sh", "chmod 600 key.pem", "chown cadet app.conf", "pwd"],
        [
            _sec("Reading Permission Bits", "`ls -l` prints permissions like `-rwxr-xr--`. `r=4` (read), `w=2` (write), `x=1` (execute) for Owner, Group, Others."),
            _sec("chmod & chown", "`chmod 755 script.sh` gives `rwx` to owner and `r-x` to group/others. `chmod 600 secret.key` restricts access strictly to the owner. `chown user:group file` changes ownership."),
        ],
        [
            _sec("Permission Bits Samajhna", "`ls -l` me `r=4`, `w=2`, `x=1` hota hai. Teeno numbers Owner, Group aur Others ke liye hote hain."),
            _sec("chmod aur chown", "`chmod +x` ya `chmod 755` script ko runnable banata hai. `chmod 600` se sirf owner hi file padh/likh sakta hai."),
        ],
        ["Never set `777` on SSH keys or secrets—`600` is the industry standard.", "Only `root` (or CAP_CHOWN) can transfer ownership to another user with `chown`."],
        [_ex("ls -l", "Inspect permissions"), _ex("chmod 755 gate.sh", "Owner rwx, others rx"), _ex("chmod 600 secret.key", "Owner read/write only"), _ex("chown cadet:cadet data.log", "Set owner and group")],
        "mkdir -p /home/cadet/gate && printf '#!/bin/sh\necho GATE_OPEN > /home/cadet/gate/status.txt\n' > /home/cadet/gate/unlock_gate.sh && chmod 644 /home/cadet/gate/unlock_gate.sh && printf 'TOPSECRET\n' > /home/cadet/gate/secret.key && chmod 644 /home/cadet/gate/secret.key",
        [
            _lt("Make Gate Script Executable & Run It", "Grant execute permission on `/home/cadet/gate/unlock_gate.sh` (`chmod +x` or `chmod 755`) and execute it (`./unlock_gate.sh`).", "Run: chmod 755 /home/cadet/gate/unlock_gate.sh && /home/cadet/gate/unlock_gate.sh", "cat /home/cadet/gate/status.txt 2>/dev/null", "GATE_OPEN"),
            _lt("Lock Down Secret Key", "Restrict `/home/cadet/gate/secret.key` to owner read/write only (`chmod 600`).", "Run: chmod 600 /home/cadet/gate/secret.key", "ls -l /home/cadet/gate/secret.key", "-rw-------"),
        ],
        [
            _q("In numeric Linux permissions, what value represents read + write + execute (`rwx`)?", ["5", "6", "7", "4"], 2, "4 + 2 + 1 = ?", "`r=4`, `w=2`, `x=1`, so `rwx = 7`."),
            _q("Which permission mode is safest for a private key file?", ["chmod 777", "chmod 600", "chmod 644", "chmod 111"], 1, "Only owner should read/write.", "`chmod 600` gives `rw-------` exclusively to the file owner."),
            _q("Which command changes who owns a file?", ["chmod", "chown", "chgrp", "whoami"], 1, "Short for change owner.", "`chown` changes the user (and optionally group) owner."),
        ],
    ),
    _m(
        "linux-city", 4, "rescue-the-user-accounts",
        "Rescue the User Accounts", "Users & Groups Inspection",
        "An identity sync glitch scrambled group audits across Linux City. Operators need an accurate audit report of active user IDs and `/etc/passwd` entries.",
        "Inspect user identity (`id`), group memberships (`groups`), `/etc/passwd`, and `/etc/group`, and build the operator audit report.",
        "LINUX CITY // IDENTITY REGISTRY",
        [
            _mg("NODE-01: UID CHECK", "Display UID, GID, and groups for current user.", "id", "Identity command"),
            _mg("NODE-02: GROUPS", "Print group names you belong to.", "groups", "Plural of group"),
            _mg("NODE-03: PASSWD", "Inspect local user accounts database.", "cat /etc/passwd", "Account list file"),
            _mg("NODE-04: GROUP DB", "Inspect local group definitions.", "cat /etc/group", "Group list file"),
        ],
        ["id", "groups", "cat /etc/passwd", "cat /etc/group", "chmod 600"],
        [
            _sec("Users, UIDs & Groups", "Every Linux user has a numeric UID and primary GID. Root always has UID `0`. Run `id` to see your UID, GID, and groups."),
            _sec("/etc/passwd and /etc/group", "`/etc/passwd` lists system users (username, UID, GID, home directory, shell). `/etc/group` lists all groups and members."),
        ],
        [
            _sec("Users aur Groups", "Har Linux user ka ek numeric UID hota hai (`root` ka UID `0` hota hai). `id` command aapka UID aur groups dikhata hai."),
            _sec("/etc/passwd aur /etc/group", "`/etc/passwd` me sabhi users aur unke home folders ki list hoti hai. `/etc/group` me groups ki details hoti hain."),
        ],
        ["Passwords are NOT stored in `/etc/passwd` anymore—hashes live in `/etc/shadow` (root-only).", "Standard commands `useradd`, `usermod -aG`, and `groupadd` manage accounts when running as root."],
        [_ex("id", "Print UID, GID, and groups"), _ex("groups", "List user groups"), _ex("grep cadet /etc/passwd", "Find cadet account entry"), _ex("cat /etc/group", "Inspect groups file")],
        "mkdir -p /home/cadet/audit",
        [
            _lt("Record Full Identity Output", "Run `id` and save its output to `/home/cadet/audit/my_id.txt`.", "Run: id > /home/cadet/audit/my_id.txt", "cat /home/cadet/audit/my_id.txt 2>/dev/null", "uid="),
            _lt("Extract Account Record", "Save the `cadet` line from `/etc/passwd` into `/home/cadet/audit/cadet_account.txt`.", "Run: grep cadet /etc/passwd > /home/cadet/audit/cadet_account.txt", "cat /home/cadet/audit/cadet_account.txt 2>/dev/null", "/home/cadet"),
        ],
        [
            _q("Which UID is always reserved for the `root` superuser in Linux?", ["1", "100", "0", "1000"], 2, "Starts at zero.", "UID `0` is always `root`."),
            _q("Where are local user account definitions (username, home dir, login shell) stored?", ["/etc/users", "/etc/passwd", "/var/log/users", "/home/accounts"], 1, "Historical name despite not holding passwords anymore.", "`/etc/passwd` stores account metadata."),
            _q("Which command prints your UID, GID, and group memberships together?", ["ls", "id", "pwd", "cat"], 1, "Two-letter identity command.", "`id` displays UID, GID, and groups."),
        ],
    ),
    _m(
        "linux-city", 5, "restart-the-city-services",
        "Restart the City Services", "System Services & Daemon Recovery",
        "The Linux City Power Grid daemon crashed! Service logs point to a stale lockfile blocking startup.",
        "Inspect the service status script and logs in `/home/cadet/services`, remove the stale lockfile, and start the daemon cleanly.",
        "LINUX CITY // SERVICE CONTROL",
        [
            _mg("NODE-01: STATUS", "Check whether nginx service is active.", "systemctl status nginx", "Service status"),
            _mg("NODE-02: RESTART", "Restart a failed service.", "systemctl restart nginx", "Restart daemon"),
            _mg("NODE-03: BOOT", "Enable service to start on boot.", "systemctl enable nginx", "Boot persistence"),
            _mg("NODE-04: PROCESSES", "List running processes on the server.", "ps aux", "Process snapshot"),
        ],
        ["systemctl status nginx", "systemctl restart nginx", "systemctl enable nginx", "ps aux", "ls -l"],
        [
            _sec("Daemons & systemd (`systemctl`)", "Background services (web servers, databases) are called daemons. Modern Linux uses `systemd` with `systemctl start|stop|restart|status|enable <service>`."),
            _sec("Inspecting Processes & Locks", "Use `ps` to view running processes and check `/var/log` or service log files when a service refuses to start (e.g., stale `.lock` or `.pid` files)."),
        ],
        [
            _sec("Daemons aur systemctl", "Background me chalne wale programs ko daemon kehte hain. `systemctl status/start/restart` se unhe manage karte hain."),
            _sec("Processes aur Lockfiles", "`ps` se running processes dikhte hain. Agar service start na ho rahi ho to logs check karo—kabhi stale `.lock` file problem karti hai."),
        ],
        ["`systemctl enable` creates boot symlinks; `systemctl start` starts the service immediately.", "In lightweight containers without systemd PID 1, services are managed directly via scripts or container entrypoints."],
        [_ex("systemctl status nginx", "Check daemon state"), _ex("systemctl restart api", "Restart failed service"), _ex("ps aux", "List all running processes"), _ex("cat service.log", "Read failure cause")],
        "mkdir -p /home/cadet/services && printf 'ERROR: Stale lockfile /home/cadet/services/grid.lock found. Remove it before starting.\n' > /home/cadet/services/grid.log && touch /home/cadet/services/grid.lock && printf '#!/bin/sh\nif [ -f /home/cadet/services/grid.lock ]; then\n  echo FAILED: stale lockfile exists\n  exit 1\nfi\necho RUNNING > /home/cadet/services/grid.state\necho Power Grid Daemon STARTED\n' > /home/cadet/services/gridctl && chmod 755 /home/cadet/services/gridctl",
        [
            _lt("Diagnose & Clear Stale Lock", "Read `/home/cadet/services/grid.log` and remove `/home/cadet/services/grid.lock`.", "Run: cat /home/cadet/services/grid.log && rm /home/cadet/services/grid.lock", "test ! -f /home/cadet/services/grid.lock && echo UNLOCKED", "UNLOCKED"),
            _lt("Start Power Grid Service", "Execute `/home/cadet/services/gridctl` to bring the daemon back to `RUNNING` state.", "Run: /home/cadet/services/gridctl", "cat /home/cadet/services/grid.state 2>/dev/null", "RUNNING"),
        ],
        [
            _q("Which command makes a systemd service start automatically after a server reboot?", ["systemctl status", "systemctl enable", "systemctl reload", "ps aux"], 1, "Think of enabling at boot.", "`systemctl enable <service>` configures auto-start on boot."),
            _q("Which command shows running processes on a Linux machine?", ["ps", "cd", "mkdir", "chmod"], 0, "Process Status.", "`ps` (e.g., `ps aux` or `ps -ef`) lists active processes."),
            _q("If a daemon crashes on startup, what should you inspect first?", ["Its log file", "Delete /etc", "Reboot blindly", "Change username"], 0, "Logs record why startup failed.", "Always read the service log or `journalctl -u <service>` first."),
        ],
    ),
    _m(
        "linux-city", 6, "repair-the-network-tower",
        "Repair the Network Tower", "Linux Networking Diagnostics",
        "The Network Tower's loopback test failed and its local host resolution file `/home/cadet/network/hosts.conf` points `api.linuxcity` to a dead address.",
        "Inspect interfaces (`ip addr`), test loopback connectivity (`ping -c 1 127.0.0.1`), and repair `hosts.conf` so `api.linuxcity` resolves to `127.0.0.1`.",
        "LINUX CITY // NETWORK RELAY",
        [
            _mg("NODE-01: INTERFACE", "Show IP addresses of network interfaces.", "ip addr", "IP configuration"),
            _mg("NODE-02: REACHABILITY", "Test packet reachability to 127.0.0.1.", "ping -c 1 127.0.0.1", "ICMP echo"),
            _mg("NODE-03: SOCKETS", "Inspect listening TCP/UDP ports.", "ss -tuln", "Socket statistics"),
            _mg("NODE-04: DNS", "Query DNS record for a hostname.", "nslookup cloudlab.dev", "Name resolution"),
        ],
        ["ip addr", "ping -c 1 127.0.0.1", "ss -tuln", "nslookup cloudlab.dev", "cat /etc/hosts"],
        [
            _sec("Interfaces & Loopback", "`ip addr` (or `ip a`) shows network cards and IP addresses. `127.0.0.1` is always localhost (your own machine)."),
            _sec("Testing Connectivity & DNS", "`ping -c 2 127.0.0.1` sends 2 ICMP packets. `ss -tuln` lists open listening ports. Local hostname overrides live in `/etc/hosts`."),
        ],
        [
            _sec("Interfaces aur Loopback", "`ip addr` se machine ke IP addresses dikhte hain. `127.0.0.1` hamesha localhost hota hai."),
            _sec("Ping, Ports aur DNS", "`ping` connectivity check karta hai, `ss -tuln` open ports dikhata hai, aur `/etc/hosts` local DNS mapping rakhta hai."),
        ],
        ["Always pass `-c <count>` to `ping` in Linux, otherwise it pings forever!", "Because labs run with `--network=none` for security, only loopback `127.0.0.1` is active."],
        [_ex("ip addr", "Inspect network interfaces"), _ex("ping -c 1 127.0.0.1", "Verify local TCP/IP stack"), _ex("ss -tuln", "Show listening ports"), _ex("cat /etc/hosts", "Inspect local host mappings")],
        "mkdir -p /home/cadet/network && printf '0.0.0.0 api.linuxcity\n' > /home/cadet/network/hosts.conf",
        [
            _lt("Verify Loopback Stack", "Ping `127.0.0.1` once and save output to `/home/cadet/network/ping.log` (`ping -c 1 127.0.0.1 > /home/cadet/network/ping.log`).", "Run: ping -c 1 127.0.0.1 > /home/cadet/network/ping.log", "cat /home/cadet/network/ping.log 2>/dev/null", "127.0.0.1"),
            _lt("Repair Host Resolution", "Update `/home/cadet/network/hosts.conf` so `api.linuxcity` maps to `127.0.0.1`.", "Run: echo '127.0.0.1 api.linuxcity' > /home/cadet/network/hosts.conf", "cat /home/cadet/network/hosts.conf 2>/dev/null", "127.0.0.1 api.linuxcity"),
        ],
        [
            _q("Which IP address always refers to the local machine itself (loopback)?", ["192.168.1.1", "10.0.0.1", "127.0.0.1", "8.8.8.8"], 2, "Home sweet 127...", "`127.0.0.1` is the IPv4 loopback address."),
            _q("Which flag limits how many packets `ping` sends on Linux?", ["-n", "-c", "-t", "-p"], 1, "Stands for count.", "`ping -c 3 <host>` sends 3 packets and stops."),
            _q("Which command lists listening TCP and UDP sockets?", ["ss -tuln", "pwd -n", "chmod -l", "mkdir -p"], 0, "Socket Statistics.", "`ss -tuln` shows listening TCP/UDP numeric ports."),
        ],
    ),
    _m(
        "linux-city", 7, "linux-boss-battle",
        "Linux Boss Battle", "Full Linux City Troubleshooting Challenge",
        "BOSS ALERT: The Linux City Core Mainframe suffered a cascading failure! Corrupt temp files, broken permissions, a locked service, and missing telemetry folders all hit at once.",
        "Combine navigation, file cleanup, `chmod`, and service recovery in `/home/cadet/boss_linux` to restore the mainframe and unlock World 2: Docker Factory!",
        "LINUX CITY // CORE BOSS BATTLE",
        [
            _mg("CORE-01: RECON", "Locate hidden mainframe logs.", "ls -la", "Reveal hidden files"),
            _mg("CORE-02: UNLOCK", "Restore execute bit on core_boot.sh.", "chmod 755 core_boot.sh", "Executable permission"),
            _mg("CORE-03: CLEANSE", "Delete panic.lock blocking boot.", "rm panic.lock", "Remove lockfile"),
            _mg("CORE-04: VERIFY", "Inspect restored core status.", "cat core.status", "Read status file"),
        ],
        ["ls -la", "chmod 755 core_boot.sh", "rm panic.lock", "cat core.status", "pwd"],
        [
            _sec("Boss Strategy: Systematic Troubleshooting", "1) Inspect files (`ls -la`, `cat`). 2) Clear blockers (`rm`). 3) Fix permissions (`chmod`). 4) Launch recovery and verify output."),
        ],
        [
            _sec("Boss Strategy: Step-by-Step Troubleshooting", "1) `ls -la` aur `cat` se problem dekho. 2) Lockfiles `rm` karo. 3) `chmod` se permissions theek karo. 4) Script run karke verify karo."),
        ],
        ["Boss Battles award 150 XP bonus upon mission completion and unlock the next World!"],
        [_ex("ls -la ~/boss_linux", "Inspect mainframe folder"), _ex("rm ~/boss_linux/.panic.lock", "Clear hidden lock"), _ex("chmod 755 ~/boss_linux/core_boot.sh", "Fix boot permissions")],
        "mkdir -p /home/cadet/boss_linux && touch /home/cadet/boss_linux/.panic.lock && printf '#!/bin/sh\nif [ -f /home/cadet/boss_linux/.panic.lock ]; then echo BLOCKED; exit 1; fi\nmkdir -p /home/cadet/boss_linux/telemetry\necho MAINFRAME_SAVED > /home/cadet/boss_linux/telemetry/status.ok\n' > /home/cadet/boss_linux/core_boot.sh && chmod 644 /home/cadet/boss_linux/core_boot.sh",
        [
            _lt("Remove Hidden Panic Lock", "Find and delete the hidden `.panic.lock` file in `/home/cadet/boss_linux`.", "Run: ls -la /home/cadet/boss_linux && rm /home/cadet/boss_linux/.panic.lock", "test ! -f /home/cadet/boss_linux/.panic.lock && echo CLEARED", "CLEARED"),
            _lt("Fix Permissions & Boot Mainframe", "Make `/home/cadet/boss_linux/core_boot.sh` executable (`chmod 755`) and run it.", "Run: chmod 755 /home/cadet/boss_linux/core_boot.sh && /home/cadet/boss_linux/core_boot.sh", "cat /home/cadet/boss_linux/telemetry/status.ok 2>/dev/null", "MAINFRAME_SAVED"),
        ],
        [
            _q("During a production Linux outage, what is the best first step?", ["Delete /home", "Inspect logs and hidden files", "Run chmod 777 *", "Restart blindly"], 1, "Observe before mutating.", "Always diagnose logs and directory state first."),
            _q("Why would `./core_boot.sh` fail with 'Permission denied'?", ["Missing execute bit", "Too many folders", "Bad DNS", "No swap"], 0, "Needs +x.", "Scripts require execute permission (`chmod +x` or `755`)."),
            _q("Which command removes a hidden file named `.panic.lock`?", ["rm .panic.lock", "ls .panic.lock", "cd .panic.lock", "pwd .panic.lock"], 0, "Standard remove command.", "`rm .panic.lock` deletes the hidden file."),
        ],
        is_boss=1,
    ),

    # ==================== WORLD 2: DOCKER FACTORY ====================
    _m(
        "docker-factory", 1, "build-your-first-container",
        "Build Your First Container", "Docker Images, Containers & Run Lifecycle",
        "Bay 1 of the Docker Factory is cold. The assembly line needs a clean container run manifest and a verified `docker run` launch plan.",
        "Learn images vs containers and write your container launch spec in `/home/cadet/docker_m1/run.sh`, then validate it.",
        "DOCKER FACTORY // CONTAINER LAUNCHPAD",
        [
            _mg("BAY-01: FETCH", "Pull alpine image from registry.", "docker pull alpine", "Download image"),
            _mg("BAY-02: LAUNCH", "Run nginx container in detached mode.", "docker run -d nginx", "-d runs in background"),
            _mg("BAY-03: INSPECT", "List currently running containers.", "docker ps", "Process status"),
            _mg("BAY-04: IMAGES", "List downloaded local images.", "docker images", "Local image cache"),
        ],
        ["docker pull alpine", "docker run -d nginx", "docker ps", "docker images", "docker rm"],
        [
            _sec("Images vs Containers", "A Docker **Image** is a read-only blueprint (OS + app + dependencies). A **Container** is a live running instance of that image."),
            _sec("Core Lifecycle Commands", "`docker run -d -p 8080:80 --name web nginx` starts a container in background (`-d`) mapping host port `8080` to container port `80`."),
        ],
        [
            _sec("Image aur Container Kya Hai?", "**Image** ek blueprint/template hai, aur **Container** us blueprint se chalne wala live process hai."),
            _sec("Core Commands", "`docker run -d -p 8080:80 nginx` background me container chalata hai aur port map karta hai."),
        ],
        ["`-d` means detached (background); `-p HOST:CONTAINER` maps network ports.", "Multiple isolated containers can run from the same image."],
        [_ex("docker pull alpine:3.20", "Download image"), _ex("docker run -d -p 8080:80 nginx", "Run background container"), _ex("docker ps", "Show running containers")],
        "mkdir -p /home/cadet/docker_m1",
        [
            _lt("Create Container Launch Command", "Write a script `/home/cadet/docker_m1/launch.txt` containing `docker run -d -p 8080:80 --name web nginx`.", "Run: echo 'docker run -d -p 8080:80 --name web nginx' > /home/cadet/docker_m1/launch.txt", "cat /home/cadet/docker_m1/launch.txt 2>/dev/null", "docker run -d"),
            _lt("Verify Port Mapping Flag", "Ensure your command maps port `8080:80` and sets `--name web`.", "Check launch.txt includes -p 8080:80 --name web", "cat /home/cadet/docker_m1/launch.txt 2>/dev/null", "8080:80"),
        ],
        [
            _q("What is the difference between a Docker image and a container?", ["Image is a running process", "Image is a blueprint; container is a running instance", "They are identical", "Containers cannot stop"], 1, "Blueprint vs instance.", "An image is a static template; a container is a running instance."),
            _q("Which `docker run` flag runs the container in the background?", ["-i", "-d", "-p", "-v"], 1, "Detached mode.", "`-d` runs the container detached in the background."),
            _q("Which command lists only running containers?", ["docker images", "docker ps", "docker build", "docker stop"], 1, "Like Linux `ps`.", "`docker ps` lists active containers (`-a` shows stopped ones too)."),
        ],
    ),
    _m(
        "docker-factory", 2, "rescue-the-broken-container",
        "Rescue the Broken Container", "Debugging with ps, logs, stop, rm",
        "A rogue worker container crashed in Bay 2! Its logs contain the crash reason, and the stale container record must be cleaned up.",
        "Inspect the simulated container crash log in `/home/cadet/docker_m2/crash.log`, extract the error code, and record the cleanup command sequence.",
        "DOCKER FACTORY // CRASH TRIAGE",
        [
            _mg("BAY-01: FIND ALL", "List both running and stopped containers.", "docker ps -a", "Include exited containers"),
            _mg("BAY-02: LOGS", "Read stdout/stderr of container web.", "docker logs web", "Inspect container logs"),
            _mg("BAY-03: HALT", "Gracefully stop running container web.", "docker stop web", "SIGTERM stop"),
            _mg("BAY-04: CLEANUP", "Remove stopped container web.", "docker rm web", "Delete container"),
        ],
        ["docker ps -a", "docker logs web", "docker stop web", "docker rm web", "docker build ."],
        [
            _sec("Finding Stopped Containers & Logs", "Crashed containers disappear from `docker ps`—use `docker ps -a` to see exited containers, then `docker logs <name>` to read why they crashed."),
            _sec("Stopping & Removing", "`docker stop <name>` stops a container cleanly; `docker rm <name>` deletes the stopped container so you can reuse its name."),
        ],
        [
            _sec("Crash Container Kaise Dhundein?", "Crash hua container `docker ps` me nahi dikhta—`docker ps -a` chalao aur `docker logs <name>` se error padho."),
            _sec("Stop aur Remove", "`docker stop` container ko band karta hai aur `docker rm` uska naam free karta hai."),
        ],
        ["Use `docker logs -f <name>` to stream live logs in real time."],
        [_ex("docker ps -a", "See exited containers"), _ex("docker logs api-1", "Read crash logs"), _ex("docker stop api-1 && docker rm api-1", "Stop and remove")],
        "mkdir -p /home/cadet/docker_m2 && printf '2026-12-02 ERROR_CODE=ENV_PORT_MISSING\nContainer exited with code 1\n' > /home/cadet/docker_m2/crash.log",
        [
            _lt("Extract Crash Error Code", "Read `/home/cadet/docker_m2/crash.log` and write the error code `ENV_PORT_MISSING` to `/home/cadet/docker_m2/root_cause.txt`.", "Run: echo ENV_PORT_MISSING > /home/cadet/docker_m2/root_cause.txt", "cat /home/cadet/docker_m2/root_cause.txt 2>/dev/null", "ENV_PORT_MISSING"),
            _lt("Record Cleanup Command", "Write `docker rm` command for container `broken-api` into `/home/cadet/docker_m2/cleanup.txt`.", "Run: echo 'docker rm broken-api' > /home/cadet/docker_m2/cleanup.txt", "cat /home/cadet/docker_m2/cleanup.txt 2>/dev/null", "docker rm broken-api"),
        ],
        [
            _q("Why doesn't an exited container appear in `docker ps`?", ["It was deleted", "`docker ps` only shows running containers", "Docker crashed", "Needs -d"], 1, "Pass -a to see all.", "`docker ps -a` displays both running and stopped containers."),
            _q("Which command prints the stdout/stderr output from a container?", ["docker inspect", "docker logs", "docker exec", "docker cp"], 1, "Think of log files.", "`docker logs <container>` displays its logs."),
            _q("Before reusing a stopped container's `--name`, what must you run?", ["docker rm <name>", "docker pull <name>", "docker ps", "docker login"], 0, "Remove the old stopped container.", "`docker rm` removes the stopped container record."),
        ],
    ),
    _m(
        "docker-factory", 3, "create-the-docker-image",
        "Create the Docker Image", "Dockerfile & docker build",
        "Bay 3 lost its application Dockerfile! Without a valid `Dockerfile`, the factory cannot package the Python microservice.",
        "Author a real `Dockerfile` in `/home/cadet/docker_m3/Dockerfile` using `FROM`, `WORKDIR`, `COPY`, `EXPOSE`, and `CMD`, and validate it with `cloudlab-tool docker-lint`.",
        "DOCKER FACTORY // IMAGE COMPILER",
        [
            _mg("LAYER-01: BASE", "Specify base image python:3.12-alpine.", "FROM python:3.12-alpine", "First Dockerfile line"),
            _mg("LAYER-02: DIR", "Set container working directory to /app.", "WORKDIR /app", "Working folder"),
            _mg("LAYER-03: FILES", "Copy local files into container /app.", "COPY . .", "Copy source"),
            _mg("LAYER-04: BUILD", "Build image tagged myapp:1.0.", "docker build -t myapp:1.0 .", "Build command"),
        ],
        ["FROM python:3.12-alpine", "WORKDIR /app", "COPY . .", "docker build -t myapp:1.0 .", "docker logs"],
        [
            _sec("Anatomy of a Dockerfile", "A `Dockerfile` is a recipe: `FROM` chooses base OS/runtime, `WORKDIR` sets folder, `COPY` copies code, `RUN` installs packages during build, `EXPOSE` documents port, and `CMD` runs the app at startup."),
            _sec("Building with Tags", "`docker build -t myapp:1.0 .` builds the image from the current directory (`.`)."),
        ],
        [
            _sec("Dockerfile Kya Hai?", "`Dockerfile` image banane ki recipe hai: `FROM` (base), `WORKDIR` (folder), `COPY` (files), `RUN` (install), `CMD` (start command)."),
            _sec("Build Karna", "`docker build -t myapp:1.0 .` current folder se image build karta hai."),
        ],
        ["Put `COPY requirements.txt` + `RUN pip install` BEFORE `COPY . .` so Docker caches dependency layers!"],
        [_ex("FROM python:3.12-alpine", "Base image"), _ex("WORKDIR /app", "Set workdir"), _ex("CMD [\"python3\", \"app.py\"]", "Container entrypoint"), _ex("cloudlab-tool docker-lint Dockerfile", "Lint your Dockerfile")],
        "mkdir -p /home/cadet/docker_m3 && printf 'print(\"ok\")\n' > /home/cadet/docker_m3/app.py",
        [
            _lt("Author Valid Dockerfile", "Create `/home/cadet/docker_m3/Dockerfile` containing `FROM`, `WORKDIR /app`, `COPY`, and `CMD`.", "Example: printf 'FROM python:3.12-alpine\\nWORKDIR /app\\nCOPY . .\\nCMD [\"python3\",\"app.py\"]\\n' > /home/cadet/docker_m3/Dockerfile", "cloudlab-tool docker-lint /home/cadet/docker_m3/Dockerfile", "DOCKERFILE_VALID"),
        ],
        [
            _q("Which Dockerfile instruction MUST come first (after optional ARG)?", ["RUN", "COPY", "FROM", "CMD"], 2, "Sets the base image.", "`FROM` initializes the build stage from a base image."),
            _q("What is the difference between `RUN` and `CMD`?", ["No difference", "`RUN` executes during image build; `CMD` runs when container starts", "`CMD` runs at build time", "`RUN` is for ports"], 1, "Build time vs runtime.", "`RUN` bakes layers into the image; `CMD` defines the default runtime command."),
            _q("What does the `.` at the end of `docker build -t app:v1 .` mean?", ["Hidden file", "Current directory build context", "Port 80", "Detached"], 1, "Build context path.", "The `.` passes the current directory as the build context."),
        ],
    ),
    _m(
        "docker-factory", 4, "connect-the-container-network",
        "Connect the Container Network", "Bridge Networks & Container DNS",
        "The web frontend cannot talk to the Redis cache in Bay 4 because both containers were launched on the default bridge without a user-defined network.",
        "Configure a custom bridge network spec in `/home/cadet/docker_m4/net.txt` enabling automatic container-name DNS resolution.",
        "DOCKER FACTORY // BRIDGE ROUTING",
        [
            _mg("NET-01: CREATE", "Create a custom bridge network app-net.", "docker network create app-net", "New bridge"),
            _mg("NET-02: LIST", "List all Docker networks.", "docker network ls", "Show networks"),
            _mg("NET-03: ATTACH", "Attach container to app-net on launch.", "--network app-net", "Run flag"),
            _mg("NET-04: INSPECT", "Inspect network subnet and connected containers.", "docker network inspect app-net", "Network details"),
        ],
        ["docker network create app-net", "docker network ls", "--network app-net", "docker network inspect app-net", "docker volume ls"],
        [
            _sec("User-Defined Bridge Networks", "Containers on a user-defined bridge (`docker network create app-net`) can reach each other by **container name** (e.g. `http://redis:6379`) via Docker's built-in DNS!"),
        ],
        [
            _sec("Docker Network DNS", "Jab aap `docker network create app-net` banate ho, to usme jude containers ek dusre ko seedha naam se call kar sakte hain (IP ki zarurat nahi)."),
        ],
        ["Default `bridge` does NOT provide automatic container-name DNS—always create a named network."],
        [_ex("docker network create app-net", "Create bridge network"), _ex("docker run -d --network app-net --name db postgres", "Join network")],
        "mkdir -p /home/cadet/docker_m4",
        [
            _lt("Define Network Creation & Attachment", "Create `/home/cadet/docker_m4/net.txt` with `docker network create app-net` and `--network app-net`.", "Run: printf 'docker network create app-net\\ndocker run -d --network app-net --name api nginx\\n' > /home/cadet/docker_m4/net.txt", "cat /home/cadet/docker_m4/net.txt 2>/dev/null", "docker network create app-net"),
            _lt("Include Container Network Flag", "Ensure `/home/cadet/docker_m4/net.txt` attaches the container using `--network app-net`.", "Include --network app-net in net.txt", "cat /home/cadet/docker_m4/net.txt 2>/dev/null", "--network app-net"),
        ],
        [
            _q("Why prefer a user-defined bridge network over the default bridge?", ["Faster CPU", "Built-in DNS resolution by container name", "Free SSL", "Auto backups"], 1, "Name-to-IP resolution.", "User-defined bridges give automatic DNS lookup between containers."),
            _q("Which command creates a new Docker network?", ["docker net new", "docker network create", "docker bridge add", "docker ps --net"], 1, "docker network ...", "`docker network create <name>` creates the network."),
            _q("What flag connects a `docker run` container to `app-net`?", ["-p app-net", "-v app-net", "--network app-net", "--name app-net"], 2, "Matches network command.", "`--network <name>` attaches the container."),
        ],
    ),
    _m(
        "docker-factory", 5, "manage-persistent-storage",
        "Manage Persistent Storage", "Docker Volumes & Bind Mounts",
        "Every time Bay 5 restarts its database container, all player records vanish! Containers are ephemeral unless backed by persistent volumes.",
        "Configure a named Docker volume (`pgdata`) and mount command in `/home/cadet/docker_m5/volume.txt`.",
        "DOCKER FACTORY // STORAGE VAULT",
        [
            _mg("VOL-01: CREATE", "Create a named volume pgdata.", "docker volume create pgdata", "Create volume"),
            _mg("VOL-02: MOUNT", "Mount pgdata to /var/lib/data inside container.", "-v pgdata:/var/lib/data", "Volume mount flag"),
            _mg("VOL-03: LIST", "List all Docker volumes.", "docker volume ls", "Inspect volumes"),
            _mg("VOL-04: PRUNE", "Remove unused dangling volumes.", "docker volume prune", "Clean unused volumes"),
        ],
        ["docker volume create pgdata", "-v pgdata:/var/lib/data", "docker volume ls", "docker volume prune", "docker build"],
        [
            _sec("Named Volumes vs Bind Mounts", "Container filesystems disappear on `docker rm`. **Named volumes** (`-v pgdata:/var/lib/postgresql/data`) are managed by Docker and survive container replacement. **Bind mounts** (`-v $(pwd):/app`) map a host folder for local dev."),
        ],
        [
            _sec("Persistent Storage Kyun Zaroori Hai?", "Container delete hote hi uska data ud jata hai. **Named Volume** (`-v pgdata:/data`) data ko safe rakhta hai."),
        ],
        ["Never store production database data inside a container's writable layer without a volume."],
        [_ex("docker volume create pgdata", "Create volume"), _ex("docker run -d -v pgdata:/data alpine", "Attach volume")],
        "mkdir -p /home/cadet/docker_m5",
        [
            _lt("Create Volume & Mount Spec", "Write `docker volume create pgdata` and `-v pgdata:/data` into `/home/cadet/docker_m5/volume.txt`.", "Run: printf 'docker volume create pgdata\\ndocker run -d -v pgdata:/data postgres\\n' > /home/cadet/docker_m5/volume.txt", "cat /home/cadet/docker_m5/volume.txt 2>/dev/null", "pgdata:/data"),
        ],
        [
            _q("What happens to data inside a container's writable layer when you run `docker rm`?", ["Saved forever", "Deleted with the container", "Sent to Docker Hub", "Moved to /tmp"], 1, "Containers are ephemeral.", "Container-layer data is lost unless stored in a volume or bind mount."),
            _q("Which flag mounts named volume `dbdata` to `/data`?", ["-p dbdata:/data", "-v dbdata:/data", "-e dbdata:/data", "-n dbdata:/data"], 1, "v for volume.", "`-v dbdata:/data` mounts the volume."),
            _q("Which command lists all Docker volumes?", ["docker volume ls", "docker ls volume", "docker ps -v", "docker df"], 0, "docker volume ...", "`docker volume ls` lists volumes."),
        ],
    ),
    _m(
        "docker-factory", 6, "launch-multiple-containers",
        "Launch Multiple Containers", "Docker Compose Multi-Service Stacks",
        "Managing 5 separate `docker run` commands manually in Bay 6 is error-prone. Orchestrate the web and Redis services together with Docker Compose!",
        "Author a valid `/home/cadet/docker_m6/docker-compose.yml` defining `services` (`web` and `redis`) and validate it with `cloudlab-tool compose-check`.",
        "DOCKER FACTORY // COMPOSE ORCHESTRATOR",
        [
            _mg("CMP-01: UP", "Start all services in detached mode.", "docker compose up -d", "Start stack"),
            _mg("CMP-02: STATUS", "Check status of compose services.", "docker compose ps", "Stack status"),
            _mg("CMP-03: LOGS", "View combined logs of all services.", "docker compose logs", "Aggregate logs"),
            _mg("CMP-04: DOWN", "Stop and remove stack containers & network.", "docker compose down", "Tear down stack"),
        ],
        ["docker compose up -d", "docker compose ps", "docker compose logs", "docker compose down", "docker pull"],
        [
            _sec("Declarative Multi-Container Stacks", "`docker-compose.yml` defines `services`, `ports`, `volumes`, and `depends_on` in YAML. Docker Compose automatically creates a shared network for all services in the file."),
        ],
        [
            _sec("Docker Compose Kya Karta Hai?", "Ek `docker-compose.yml` file me web, database aur cache sab ek sath define karke `docker compose up -d` se start kar sakte ho."),
        ],
        ["YAML indentation uses spaces (2 spaces per level)—never tabs!"],
        [_ex("docker compose up -d", "Boot full stack"), _ex("cloudlab-tool compose-check docker-compose.yml", "Validate Compose YAML")],
        "mkdir -p /home/cadet/docker_m6",
        [
            _lt("Author docker-compose.yml", "Create `/home/cadet/docker_m6/docker-compose.yml` with `services:` containing `web` (with `image:` and `ports:`) and `redis` (with `image:`).", "Write YAML with services -> web (image, ports) and redis (image), then run cloudlab-tool compose-check", "cloudlab-tool compose-check /home/cadet/docker_m6/docker-compose.yml", "COMPOSE_VALID"),
        ],
        [
            _q("Which command starts all services defined in `docker-compose.yml` in the background?", ["docker compose start", "docker compose up -d", "docker run compose", "docker build ."], 1, "up + detached.", "`docker compose up -d` builds/starts all stack services."),
            _q("Does Docker Compose automatically create a shared network for services?", ["Yes", "No, never", "Only on Windows", "Only with root"], 0, "Yes, default project network.", "Compose automatically wires services on a shared bridge network."),
            _q("Which command stops and removes the containers and network created by Compose?", ["docker compose rm", "docker compose down", "docker stop all", "docker exit"], 1, "Opposite of up.", "`docker compose down` stops and removes containers and the default network."),
        ],
    ),
    _m(
        "docker-factory", 7, "docker-boss-battle",
        "Docker Boss Battle", "Deploy a Working Containerized App Stack",
        "BOSS ALERT: The entire Docker Factory production pipeline is down! You must package the app with a `Dockerfile` AND orchestrate it with `docker-compose.yml`.",
        "Create both `/home/cadet/docker_boss/Dockerfile` and `/home/cadet/docker_boss/docker-compose.yml` and pass both automated linters to unlock World 3: Cloud Kingdom!",
        "DOCKER FACTORY // CORE BOSS BATTLE",
        [
            _mg("BOSS-01: RECIPE", "Define base image in Dockerfile.", "FROM python:3.12-alpine", "Base layer"),
            _mg("BOSS-02: BUILD", "Build tagged production image.", "docker build -t prod-api:1.0 .", "Compile image"),
            _mg("BOSS-03: STACK", "Boot multi-container stack.", "docker compose up -d", "Launch stack"),
            _mg("BOSS-04: VERIFY", "Inspect live service health.", "docker compose ps", "Verify running"),
        ],
        ["FROM python:3.12-alpine", "docker build -t prod-api:1.0 .", "docker compose up -d", "docker compose ps", "rm -rf"],
        [
            _sec("Production Packaging Checklist", "Combine a clean `Dockerfile` (minimal base image, `WORKDIR`, `COPY`, `EXPOSE`, `CMD`) with `docker-compose.yml` (ports, volumes, service dependencies)."),
        ],
        [
            _sec("Production Checklist", "Clean `Dockerfile` aur `docker-compose.yml` dono ko verify karke stack deploy karo."),
        ],
        ["Completing this Boss Battle unlocks World 3: Cloud Kingdom!"],
        [_ex("cloudlab-tool docker-lint Dockerfile", "Verify Dockerfile"), _ex("cloudlab-tool compose-check docker-compose.yml", "Verify Compose stack")],
        "mkdir -p /home/cadet/docker_boss && printf 'print(\"cloudlab api\")\n' > /home/cadet/docker_boss/server.py",
        [
            _lt("Build Production Dockerfile", "Create valid `/home/cadet/docker_boss/Dockerfile` (`FROM`, `WORKDIR`, `COPY`, `CMD`).", "Run: cloudlab-tool docker-lint /home/cadet/docker_boss/Dockerfile", "cloudlab-tool docker-lint /home/cadet/docker_boss/Dockerfile", "DOCKERFILE_VALID"),
            _lt("Build Compose Stack", "Create valid `/home/cadet/docker_boss/docker-compose.yml` with `web` and `db` services.", "Run: cloudlab-tool compose-check /home/cadet/docker_boss/docker-compose.yml", "cloudlab-tool compose-check /home/cadet/docker_boss/docker-compose.yml", "COMPOSE_VALID"),
        ],
        [
            _q("Why use `alpine` base images in production Dockerfiles?", ["Smaller image size and reduced attack surface", "Pre-installed games", "Ignores ports", "Skips CMD"], 0, "Minimal footprint.", "Alpine images are tiny (~7MB base) and faster/safer to ship."),
            _q("Which file defines multiple cooperating containers, networks, and volumes?", ["Dockerfile", "docker-compose.yml", "hosts.conf", ".gitignore"], 1, "Compose YAML.", "`docker-compose.yml` orchestrates multi-container stacks."),
            _q("Which command streams live logs from a Compose stack?", ["docker compose logs -f", "docker ps -l", "docker build -f", "docker rm -f"], 0, "logs + follow flag.", "`docker compose logs -f` tails logs across services."),
        ],
        is_boss=1,
    ),

    # ==================== WORLD 3: CLOUD KINGDOM ====================
    _m(
        "cloud-kingdom", 1, "launch-compute-city",
        "Launch the Compute City", "Virtual Compute Nodes & Sizing (EC2)",
        "Cloud Kingdom's compute fleet went offline. Provision a right-sized virtual compute node specification in the safe CloudLab sandbox.",
        "Define a compute instance spec `/home/cadet/cloud_m1/compute.json` with `instance_type`, `image_id`, and `region` without oversizing expensive GPU nodes.",
        "CLOUD KINGDOM // COMPUTE DISPATCH",
        [
            _mg("VM-01: IMAGE", "Select Linux AMI image template.", "ami-linux-arm64", "Machine image"),
            _mg("VM-02: SIZE", "Choose cost-efficient micro compute size.", "t4g.micro", "ARM64 Graviton micro"),
            _mg("VM-03: FIREWALL", "Attach Security Group allowing port 443.", "sg-web-https", "Virtual firewall"),
            _mg("VM-04: KEYPAIR", "Attach SSH keypair for secure login.", "cadet-ssh-key", "Key-based auth"),
        ],
        ["ami-linux-arm64", "t4g.micro", "sg-web-https", "cadet-ssh-key", "p4d.24xlarge"],
        [
            _sec("Virtual Compute Instances (EC2)", "Cloud virtual machines combine an **Image/AMI** (OS template), **Instance Type** (CPU/RAM sizing like `t4g.micro`), **Security Group** (firewall), and **Key Pair** (SSH access)."),
        ],
        [
            _sec("Cloud Compute Instances", "Cloud VM launch karne ke liye AMI (OS), Instance Type (CPU/RAM), Security Group (firewall), aur Key Pair chahiye hota hai."),
        ],
        ["Always start with right-sized small instances (`micro`/`small`) to avoid runaway cloud bills."],
        [_ex("cloudlab-tool cloud-check compute.json", "Validate cloud compute spec")],
        "mkdir -p /home/cadet/cloud_m1",
        [
            _lt("Author Compute Instance Spec", "Create `/home/cadet/cloud_m1/compute.json` with valid JSON containing `\"kind\": \"compute\"`, `\"instance_type\": \"t4g.micro\"`, `\"image_id\"`, and `\"security_group\"`.", "Validate with: cloudlab-tool cloud-check /home/cadet/cloud_m1/compute.json", "cloudlab-tool cloud-check /home/cadet/cloud_m1/compute.json", "CLOUD_SPEC_VALID"),
        ],
        [
            _q("Why should beginners avoid launching huge GPU instances like `p4d.24xlarge` for a tiny web app?", ["Massive unnecessary cost", "Doesn't support Linux", "No network card", "Blocked by Git"], 0, "Cost control.", "Oversized instances burn huge cloud budgets immediately."),
            _q("What controls inbound/outbound traffic to a cloud VM instance?", ["AMI", "Security Group", "S3 Bucket", "Tag"], 1, "Virtual firewall.", "Security Groups act as stateful virtual firewalls."),
            _q("What defines the OS and pre-installed software of a cloud VM?", ["AMI / Machine Image", "VPC", "NAT Gateway", "Route53"], 0, "Image template.", "An AMI/Image provides the root volume template."),
        ],
    ),
    _m(
        "cloud-kingdom", 2, "rescue-lost-s3-storage",
        "Rescue the Lost Storage", "Object Storage, Buckets & Encryption (S3)",
        "A static assets bucket was accidentally exposed to public writes and lost versioning.",
        "Author a secure object storage bucket config `/home/cadet/cloud_m2/bucket.json` with `" + '"public_access_block": true' + "` and `" + '"versioning": true' + "`.",
        "CLOUD KINGDOM // OBJECT VAULT",
        [
            _mg("S3-01: PRIVACY", "Block all public ACLs and policies.", "public_access_block", "Prevent leaks"),
            _mg("S3-02: RECOVERY", "Keep previous object versions on overwrite.", "versioning", "Protect against deletion"),
            _mg("S3-03: CIPHER", "Encrypt objects stored on disk.", "AES256", "Server-side encryption"),
            _mg("S3-04: TIERING", "Archive cold logs to low-cost storage.", "lifecycle_rule", "Cost optimization"),
        ],
        ["public_access_block", "versioning", "AES256", "lifecycle_rule", "chmod 777"],
        [
            _sec("Object Storage Buckets (S3)", "Object storage stores files (objects) inside globally unique **Buckets**. Always enable **Block Public Access**, **Encryption**, and **Versioning** to prevent data leaks and accidental deletion."),
        ],
        [
            _sec("Object Storage Buckets", "Buckets me files objects ki tarah store hoti hain. Security ke liye Public Access Block, Versioning aur Encryption hamesha ON rakho."),
        ],
        ["Buckets are NOT POSIX filesystems—you interact via HTTP APIs/CLI rather than `cd`."],
        [_ex("cloudlab-tool cloud-check bucket.json", "Audit bucket security JSON")],
        "mkdir -p /home/cadet/cloud_m2",
        [
            _lt("Harden Object Bucket Config", "Create `/home/cadet/cloud_m2/bucket.json` with `\"kind\": \"bucket\"`, `\"bucket_name\"`, `\"public_access_block\": true`, and `\"versioning\": true`.", "Validate with: cloudlab-tool cloud-check /home/cadet/cloud_m2/bucket.json", "cloudlab-tool cloud-check /home/cadet/cloud_m2/bucket.json", "CLOUD_SPEC_VALID"),
        ],
        [
            _q("Which setting prevents accidental public exposure of an object storage bucket?", ["Versioning", "Public Access Block", "Lifecycle rule", "CORS"], 1, "Blocks public ACLs.", "Public Access Block overrides accidental public bucket permissions."),
            _q("How does bucket versioning protect against accidental overwrites?", ["Deletes old files", "Retains previous object versions", "Disables downloads", "Compresses CPU"], 1, "Keeps history.", "Versioning preserves prior versions of every object."),
            _q("How can you automatically move 90-day-old logs to cheaper cold storage?", ["Lifecycle rule", "Security Group", "AMI", "SSH key"], 0, "Age-based transition.", "Lifecycle policies transition or expire objects automatically."),
        ],
    ),
    _m(
        "cloud-kingdom", 3, "repair-iam-security",
        "Repair IAM Security", "Least-Privilege IAM Policies",
        "SECURITY BREACH: A junior script granted `\"Action\": \"*\"` and `\"Resource\": \"*\"` to a public web service role!",
        "Fix `/home/cadet/cloud_m3/iam_policy.json` by replacing the dangerous wildcard admin access with least-privilege read-only bucket actions.",
        "CLOUD KINGDOM // IAM GUARDIAN",
        [
            _mg("IAM-01: PRINCIPLE", "Grant only minimum permissions needed.", "Least Privilege", "Core security rule"),
            _mg("IAM-02: EFFECT", "Explicitly allow or deny an action.", "Allow / Deny", "Explicit Deny wins"),
            _mg("IAM-03: IDENTITY", "Temporary credentials assumed by a service.", "IAM Role", "No static keys"),
            _mg("IAM-04: MFA", "Second authentication factor for humans.", "MFA", "Protect root & admins"),
        ],
        ["Least Privilege", "Allow / Deny", "IAM Role", "MFA", "Action: *"],
        [
            _sec("IAM & Least Privilege", "Identity & Access Management (IAM) controls **who** can do **what** on **which resource**. Never use `\"Action\": \"*\"` on application roles; grant only the exact actions needed, and use IAM Roles instead of hardcoded secret keys."),
        ],
        [
            _sec("IAM Security", "Application ko sirf utni hi permission do jitni kaam ke liye zaroori hai (Least Privilege). Kabhi `Action: *` aur frontend me secret keys mat rakho."),
        ],
        ["Never embed cloud access keys in frontend JS or Git repositories!"],
        [_ex("cloudlab-tool cloud-check iam_policy.json", "Verify least-privilege IAM policy")],
        "mkdir -p /home/cadet/cloud_m3 && printf '{\n  \"kind\": \"iam_policy\",\n  \"Effect\": \"Allow\",\n  \"Action\": \"*\",\n  \"Resource\": \"*\"\n}\n' > /home/cadet/cloud_m3/iam_policy.json",
        [
            _lt("Eliminate Wildcard Admin Access", "Edit `/home/cadet/cloud_m3/iam_policy.json` so `\"Action\"` is `\"s3:GetObject\"` and `\"Resource\"` is `\"arn:cloud:s3:::assets-bucket/*\"`.", "Validate with: cloudlab-tool cloud-check /home/cadet/cloud_m3/iam_policy.json", "cloudlab-tool cloud-check /home/cadet/cloud_m3/iam_policy.json", "CLOUD_SPEC_VALID"),
        ],
        [
            _q("What does the Principle of Least Privilege mean?", ["Give everyone admin", "Grant only the minimum permissions required for the task", "Disable passwords", "Share root keys"], 1, "Minimum required access.", "Least privilege limits blast radius if credentials leak."),
            _q("Why should applications running on cloud compute use IAM Roles instead of static keys?", ["Roles rotate short-lived credentials automatically", "Roles skip firewalls", "Roles cost less RAM", "Keys don't work on Linux"], 0, "Temporary auto-rotated creds.", "IAM Roles eliminate hardcoded long-lived secrets."),
            _q("In IAM policy evaluation, what happens if one policy allows and another explicitly denies?", ["Allow wins", "Explicit Deny always wins", "Random", "Prompt user"], 1, "Deny overrides Allow.", "An explicit Deny always overrides any Allow."),
        ],
    ),
    _m(
        "cloud-kingdom", 4, "reconnect-vpc-network",
        "Reconnect the VPC Network", "VPC, Subnets, CIDR & Route Tables",
        "The Cloud Kingdom's Virtual Private Cloud (VPC) has overlapping subnet CIDRs and a missing Internet Gateway route.",
        "Repair `/home/cadet/cloud_m4/vpc.json` with a valid `/16` VPC CIDR, distinct `/24` public & private subnets, and `\"internet_gateway\": true`.",
        "CLOUD KINGDOM // VPC MATRIX",
        [
            _mg("VPC-01: BLOCK", "Private IP range for the entire VPC.", "10.0.0.0/16", "CIDR block"),
            _mg("VPC-02: PUBLIC", "Subnet routed to Internet Gateway.", "Public Subnet", "Holds Load Balancers"),
            _mg("VPC-03: PRIVATE", "Isolated subnet for databases & backend.", "Private Subnet", "No direct internet"),
            _mg("VPC-04: EGRESS", "Allows private subnet outbound updates.", "NAT Gateway", "Outbound only"),
        ],
        ["10.0.0.0/16", "Public Subnet", "Private Subnet", "NAT Gateway", "127.0.0.1"],
        [
            _sec("VPC Architecture", "A VPC is your isolated virtual network (`10.0.0.0/16`). Divide it into **Public Subnets** (with an Internet Gateway route for Load Balancers) and **Private Subnets** (for app servers and databases)."),
        ],
        [
            _sec("VPC Network", "VPC aapka private cloud network hai. Public subnet me Load Balancer aur Private subnet me Database rakha jata hai safety ke liye."),
        ],
        ["Subnet CIDR ranges inside the same VPC must never overlap."],
        [_ex("cloudlab-tool cloud-check vpc.json", "Validate VPC topology")],
        "mkdir -p /home/cadet/cloud_m4 && printf '{\n  \"kind\": \"vpc\",\n  \"cidr\": \"10.0.0.0/16\",\n  \"public_subnet\": \"10.0.1.0/24\",\n  \"private_subnet\": \"10.0.1.0/24\",\n  \"internet_gateway\": false\n}\n' > /home/cadet/cloud_m4/vpc.json",
        [
            _lt("Fix Overlapping Subnets & Enable IGW", "Update `/home/cadet/cloud_m4/vpc.json` so `private_subnet` is `\"10.0.2.0/24\"` and `internet_gateway` is `true`.", "Validate with: cloudlab-tool cloud-check /home/cadet/cloud_m4/vpc.json", "cloudlab-tool cloud-check /home/cadet/cloud_m4/vpc.json", "CLOUD_SPEC_VALID"),
        ],
        [
            _q("Where should production databases be placed inside a VPC?", ["Public Subnet", "Private Subnet", "Internet Gateway", "Outside VPC"], 1, "Keep DBs off the public internet.", "Databases belong in Private Subnets with no public IP."),
            _q("Which component lets instances in a Private Subnet fetch OS updates outbound without allowing inbound internet connections?", ["Internet Gateway", "NAT Gateway", "S3 Bucket", "SSH Key"], 1, "Network Address Translation.", "A NAT Gateway handles outbound-only internet traffic."),
            _q("Can two subnets in the same VPC share the exact same CIDR range `10.0.1.0/24`?", ["Yes", "No, CIDRs cannot overlap", "Only in IPv6", "Only on port 80"], 1, "IP routing requires unique ranges.", "Subnet CIDRs within a VPC must be disjoint."),
        ],
    ),
    _m(
        "cloud-kingdom", 5, "restore-the-database",
        "Restore the Database", "Managed Databases (RDS) & Security Groups",
        "The Kingdom's relational database is exposed to `0.0.0.0/0` on port 5432 and has automated backups disabled!",
        "Harden `/home/cadet/cloud_m5/rds.json` so port `5432` only allows traffic from the app subnet (`10.0.2.0/24`) and `backup_retention_days` >= 7.",
        "CLOUD KINGDOM // DATABASE CITADEL",
        [
            _mg("DB-01: PORT", "Default PostgreSQL TCP port.", "5432", "Postgres port"),
            _mg("DB-02: FIREWALL", "Restrict DB ingress to app tier only.", "10.0.2.0/24", "No 0.0.0.0/0"),
            _mg("DB-03: HA", "Replicate DB across two availability zones.", "Multi-AZ", "High availability"),
            _mg("DB-04: RECOVERY", "Automated daily snapshots for rollback.", "Backups", "Disaster recovery"),
        ],
        ["5432", "10.0.2.0/24", "Multi-AZ", "Backups", "0.0.0.0/0"],
        [
            _sec("Managed Databases & Security", "Managed databases automate patching, **Multi-AZ failover**, and **automated backups**. Never open database ports (`5432`/`3306`) to `0.0.0.0/0`—allow only your application's Security Group or private CIDR."),
        ],
        [
            _sec("Managed Database Security", "Database port (`5432` ya `3306`) kabhi bhi `0.0.0.0/0` par open mat rakho, aur automated backups hamesha ON rakho."),
        ],
        ["Encrypt database storage at rest and in transit (TLS)."],
        [_ex("cloudlab-tool cloud-check rds.json", "Audit database security JSON")],
        "mkdir -p /home/cadet/cloud_m5 && printf '{\n  \"kind\": \"rds\",\n  \"engine\": \"postgres\",\n  \"port\": 5432,\n  \"allowed_cidr\": \"0.0.0.0/0\",\n  \"backup_retention_days\": 0\n}\n' > /home/cadet/cloud_m5/rds.json",
        [
            _lt("Restrict DB Ingress & Enable Backups", "Edit `/home/cadet/cloud_m5/rds.json` to set `\"allowed_cidr\": \"10.0.2.0/24\"` and `\"backup_retention_days\": 7`.", "Validate with: cloudlab-tool cloud-check /home/cadet/cloud_m5/rds.json", "cloudlab-tool cloud-check /home/cadet/cloud_m5/rds.json", "CLOUD_SPEC_VALID"),
        ],
        [
            _q("Why is `0.0.0.0/0` dangerous on port 5432?", ["Slows queries", "Exposes your database to the entire internet", "Breaks backups", "Changes SQL syntax"], 1, "0.0.0.0/0 means every IP on Earth.", "Allowing all IPs exposes the DB to brute-force and exploits."),
            _q("What does Multi-AZ deployment provide for a managed database?", ["Cheaper disk", "High availability with automatic failover", "Free domain", "Public IP"], 1, "Redundancy across zones.", "Multi-AZ maintains a synchronous standby replica in another zone."),
            _q("Which setting lets you restore a database to yesterday's state?", ["Public IP", "Automated Backups", "SSH key", "Load Balancer"], 1, "Snapshots & transaction logs.", "Automated backups enable point-in-time recovery."),
        ],
    ),
    _m(
        "cloud-kingdom", 6, "protect-the-application",
        "Protect the Application", "Load Balancers & Monitoring (CloudWatch)",
        "Traffic spikes are overwhelming single web servers and operators have zero visibility into 5xx error spikes.",
        "Configure `/home/cadet/cloud_m6/lb_monitor.json` with an HTTPS Load Balancer health check (`/health`) and a `5xx` alarm.",
        "CLOUD KINGDOM // EDGE SHIELD",
        [
            _mg("EDGE-01: LB", "Distribute traffic across healthy servers.", "Load Balancer", "Traffic distribution"),
            _mg("EDGE-02: PROBE", "Endpoint checked to detect crashed nodes.", "/health", "Health check path"),
            _mg("EDGE-03: TLS", "Encrypt client-to-edge web traffic.", "HTTPS 443", "TLS termination"),
            _mg("EDGE-04: ALERT", "Trigger notification on high error rate.", "Metric Alarm", "Observability"),
        ],
        ["Load Balancer", "/health", "HTTPS 443", "Metric Alarm", "HTTP 21"],
        [
            _sec("Load Balancing & Observability", "A **Load Balancer** terminates HTTPS (443), checks target `/health`, and routes traffic only to healthy instances. **Monitoring/Alarms** alert engineers automatically when CPU or HTTP 5xx errors spike."),
        ],
        [
            _sec("Load Balancer aur Monitoring", "Load Balancer traffic ko healthy servers me baant ta hai, aur Metric Alarms errors badhne par alert bhejte hain."),
        ],
        ["Never route traffic directly to backend nodes if a health check fails."],
        [_ex("cloudlab-tool cloud-check lb_monitor.json", "Validate LB & alarm config")],
        "mkdir -p /home/cadet/cloud_m6",
        [
            _lt("Define Load Balancer & Alarm Spec", "Create `/home/cadet/cloud_m6/lb_monitor.json` with `\"kind\": \"lb_monitor\"`, `\"protocol\": \"HTTPS\"`, `\"health_check\": \"/health\"`, and `\"alarm_metric\": \"HTTP_5XX\"`.", "Validate with: cloudlab-tool cloud-check /home/cadet/cloud_m6/lb_monitor.json", "cloudlab-tool cloud-check /home/cadet/cloud_m6/lb_monitor.json", "CLOUD_SPEC_VALID"),
        ],
        [
            _q("How does a Load Balancer avoid sending users to a crashed backend instance?", ["DNS cache", "Periodic health checks", "Rebooting user browser", "Disabling HTTPS"], 1, "Probing /health.", "Failed health checks remove unhealthy targets from rotation."),
            _q("Which metric should trigger an urgent alert for server-side failures?", ["HTTP 200", "HTTP 5xx count", "Disk serial number", "Username length"], 1, "5xx = server errors.", "A spike in HTTP 5xx errors signals application/backend failure."),
            _q("What port does HTTPS traffic use by default?", ["22", "80", "443", "5432"], 2, "Encrypted web port.", "HTTPS uses TCP port 443."),
        ],
    ),
    _m(
        "cloud-kingdom", 7, "cloud-boss-battle",
        "Cloud Boss Battle", "Deploy a Secure Cloud Architecture",
        "BOSS ALERT: Deploy a complete production-grade Cloud Kingdom stack combining secure IAM least privilege and a segmented VPC!",
        "Pass both IAM and VPC security checks inside `/home/cadet/cloud_boss/` to unlock World 4: Terraform Builder!",
        "CLOUD KINGDOM // ARCHITECT BOSS",
        [
            _mg("ARCH-01: NET", "Segment public and private tiers.", "VPC", "Network isolation"),
            _mg("ARCH-02: AUTH", "Enforce least-privilege permissions.", "IAM Policy", "Zero wildcards"),
            _mg("ARCH-03: EDGE", "Route HTTPS through Load Balancer.", "HTTPS 443", "Edge security"),
            _mg("ARCH-04: WATCH", "Monitor metrics & 5xx alarms.", "Cloud Alarm", "Observability"),
        ],
        ["VPC", "IAM Policy", "HTTPS 443", "Cloud Alarm", "Action: *"],
        [
            _sec("Cloud Architecture Review", "A resilient cloud workload combines isolated VPC subnets, least-privilege IAM, encrypted storage, private DBs, and Load Balancer health monitoring."),
        ],
        [
            _sec("Cloud Architecture", "Strong cloud architecture me VPC isolation, Least-Privilege IAM aur monitoring ek sath kaam karte hain."),
        ],
        ["Completing this Boss Battle unlocks World 4: Terraform Builder!"],
        [_ex("cloudlab-tool cloud-check iam.json", "Audit IAM"), _ex("cloudlab-tool cloud-check vpc.json", "Audit VPC")],
        "mkdir -p /home/cadet/cloud_boss",
        [
            _lt("Deploy Least-Privilege IAM Policy", "Create `/home/cadet/cloud_boss/iam.json` (`\"kind\": \"iam_policy\"`, no `*` Action/Resource).", "Run: cloudlab-tool cloud-check /home/cadet/cloud_boss/iam.json", "cloudlab-tool cloud-check /home/cadet/cloud_boss/iam.json", "CLOUD_SPEC_VALID"),
            _lt("Deploy Segmented VPC Spec", "Create `/home/cadet/cloud_boss/vpc.json` (`\"kind\": \"vpc\"`, non-overlapping subnets, `\"internet_gateway\": true`).", "Run: cloudlab-tool cloud-check /home/cadet/cloud_boss/vpc.json", "cloudlab-tool cloud-check /home/cadet/cloud_boss/vpc.json", "CLOUD_SPEC_VALID"),
        ],
        [
            _q("Which combination represents a secure 3-tier cloud deployment?", ["Public DB + Action *", "LB in Public Subnet + App/DB in Private Subnet + Least-Privilege IAM", "Single root VM", "Open port 22 to 0.0.0.0/0"], 1, "Defense in depth.", "Layered networking + least privilege protects every tier."),
            _q("Why keep credentials out of frontend JavaScript?", ["Makes bundle smaller", "Anyone inspecting browser code can steal them", "JS doesn't support JSON", "CSS breaks"], 1, "Browser code is public.", "Frontend code runs on user machines and is completely visible."),
            _q("What happens when you complete a Boss Battle?", ["XP resets", "150 XP bonus & next world unlock progression", "Account locks", "DB wipes"], 1, "Big reward!", "Boss Battles award major XP and progress world unlocks."),
        ],
        is_boss=1,
    ),

    # ==================== WORLD 4: TERRAFORM BUILDER ====================
    _m(
        "terraform-builder", 1, "discover-iac",
        "Discover Infrastructure as Code", "Terraform Providers & Workflow",
        "Manual click-ops destroyed the Infrastructure Forge. Reconstruct it cleanly using declarative Terraform HCL.",
        "Author `/home/cadet/tf_m1/main.tf` with a `provider` block and run `cloudlab-tool tf-plan /home/cadet/tf_m1`.",
        "TERRAFORM BUILDER // IAC ENGINE",
        [
            _mg("TF-01: INIT", "Initialize working directory & download providers.", "terraform init", "Initialize plugins"),
            _mg("TF-02: PLAN", "Preview infrastructure changes before applying.", "terraform plan", "Dry-run diff"),
            _mg("TF-03: APPLY", "Provision real infrastructure from plan.", "terraform apply", "Execute changes"),
            _mg("TF-04: DESTROY", "Tear down Terraform-managed resources.", "terraform destroy", "Clean teardown"),
        ],
        ["terraform init", "terraform plan", "terraform apply", "terraform destroy", "docker ps"],
        [
            _sec("What is Infrastructure as Code (IaC)?", "Instead of clicking buttons in a web console, Terraform lets you describe servers and networks in `.tf` text files (HCL) that can be versioned in Git and reviewed."),
            _sec("Core Terraform Workflow", "`terraform init` -> `terraform plan` (preview) -> `terraform apply` (build) -> `terraform destroy` (tear down)."),
        ],
        [
            _sec("Infrastructure as Code Kya Hai?", "Console me manual clicks ki jagah `.tf` code files likhkar servers aur networks banana IaC kehlata hai."),
            _sec("Terraform Workflow", "`init` -> `plan` (preview) -> `apply` (banana) -> `destroy` (hatana)."),
        ],
        ["Always run `terraform plan` before `apply` to avoid accidental deletions!"],
        [_ex("cloudlab-tool tf-plan /home/cadet/tf_m1", "Preview Terraform HCL")],
        "mkdir -p /home/cadet/tf_m1",
        [
            _lt("Declare Terraform Provider", "Create `/home/cadet/tf_m1/main.tf` containing a `provider \"cloudlab\" { region = \"us-east-1\" }` block.", "Run: cloudlab-tool tf-plan /home/cadet/tf_m1", "cloudlab-tool tf-plan /home/cadet/tf_m1", "TF_PLAN_VALID"),
        ],
        [
            _q("Which command downloads provider plugins and initializes a Terraform folder?", ["terraform plan", "terraform init", "terraform apply", "terraform fmt"], 1, "First step.", "`terraform init` initializes providers and backend."),
            _q("Why run `terraform plan` before `terraform apply`?", ["To preview creations, updates, and deletions safely", "To delete state", "To install Docker", "To compile C++"], 0, "Dry run.", "`terraform plan` shows the execution diff without mutating resources."),
            _q("What language are `.tf` files written in?", ["SQL", "HCL (HashiCorp Configuration Language)", "PHP", "Bash"], 1, "HashiCorp Configuration Language.", "Terraform uses HCL."),
        ],
    ),
    _m(
        "terraform-builder", 2, "build-first-server",
        "Build Your First Server", "Terraform Resource Blocks",
        "The Forge needs a compute resource defined declaratively in HCL.",
        "Add a `resource \"cloudlab_server\" \"web\"` block to `/home/cadet/tf_m2/main.tf` and run `cloudlab-tool tf-apply /home/cadet/tf_m2`.",
        "TERRAFORM BUILDER // RESOURCE FORGE",
        [
            _mg("RES-01: BLOCK", "Keyword to declare an infrastructure object.", "resource", "Resource block"),
            _mg("RES-02: TYPE", "Provider resource type e.g. cloudlab_server.", "Resource Type", "First string label"),
            _mg("RES-03: NAME", "Local identifier used inside Terraform.", "Local Name", "Second string label"),
            _mg("RES-04: APPLY", "Create resource and write state file.", "terraform apply", "Provision resource"),
        ],
        ["resource", "Resource Type", "Local Name", "terraform apply", "playbook"],
        [
            _sec("Terraform Resource Syntax", "A resource block has two labels: `resource \"<TYPE>\" \"<LOCAL_NAME>\" { ... }`. Inside the braces, set attributes like `size = \"micro\"` and `image = \"linux-arm64\"`."),
        ],
        [
            _sec("Resource Syntax", "`resource \"cloudlab_server\" \"web\" { ... }` me pehla naam type hota hai aur dusra aapka local reference naam."),
        ],
        ["Resource local names only need to be unique per module."],
        [_ex("cloudlab-tool tf-apply /home/cadet/tf_m2", "Apply resource and write state")],
        "mkdir -p /home/cadet/tf_m2",
        [
            _lt("Define Server Resource & Apply", "In `/home/cadet/tf_m2/main.tf`, declare `provider \"cloudlab\" { region = \"us-east-1\" }` and `resource \"cloudlab_server\" \"web\" { size = \"micro\" }`, then run `cloudlab-tool tf-apply /home/cadet/tf_m2`.", "Run: cloudlab-tool tf-apply /home/cadet/tf_m2", "cat /home/cadet/tf_m2/terraform.tfstate 2>/dev/null", "cloudlab_server.web"),
        ],
        [
            _q("In `resource \"cloudlab_server\" \"web\" {}`, what is `\"web\"`?", ["Cloud region", "Local resource name", "OS password", "Docker image"], 1, "Second label.", "`web` is the local Terraform identifier."),
            _q("Which command creates the resources described in `.tf` files?", ["terraform show", "terraform apply", "terraform validate", "terraform init"], 1, "Applies the plan.", "`terraform apply` provisions the infrastructure."),
            _q("What file extension do Terraform configuration files use?", [".yml", ".tf", ".sh", ".py"], 1, "Two letters.", "`.tf` is standard for Terraform HCL."),
        ],
    ),
    _m(
        "terraform-builder", 3, "create-a-network-tf",
        "Create a Network", "Variables & Outputs in Terraform",
        "Hardcoding CIDR blocks and regions across `.tf` files makes reuse impossible. Parameterize your network with `variable` and expose its ID via `output`.",
        "Define `variable \"vpc_cidr\"`, `resource \"cloudlab_vpc\" \"main\"`, and `output \"vpc_id\"` in `/home/cadet/tf_m3/main.tf`.",
        "TERRAFORM BUILDER // PARAMETRIZED GRID",
        [
            _mg("VAR-01: INPUT", "Declare reusable input parameter.", "variable", "Input block"),
            _mg("VAR-02: REF", "Reference variable inside a resource.", "var.vpc_cidr", "var prefix"),
            _mg("VAR-03: EXPORT", "Print value after terraform apply.", "output", "Output block"),
            _mg("VAR-04: DEFAULTS", "Set values automatically via file.", "terraform.tfvars", "Variable values file"),
        ],
        ["variable", "var.vpc_cidr", "output", "terraform.tfvars", "rm -rf"],
        [
            _sec("Variables & Outputs", "`variable \"vpc_cidr\" { default = \"10.0.0.0/16\" }` avoids magic strings. Reference it with `var.vpc_cidr`. `output \"vpc_id\" { value = cloudlab_vpc.main.id }` prints useful values after apply."),
        ],
        [
            _sec("Variables aur Outputs", "`variable` se code reusable banta hai (`var.name`), aur `output` apply ke baad important values print karta hai."),
        ],
        ["Mark sensitive variables (like DB passwords) with `sensitive = true`."],
        [_ex("cloudlab-tool tf-plan /home/cadet/tf_m3", "Verify variables and outputs")],
        "mkdir -p /home/cadet/tf_m3",
        [
            _lt("Parameterize VPC with Variable & Output", "Create `/home/cadet/tf_m3/main.tf` with a `provider`, `variable \"vpc_cidr\"`, `resource \"cloudlab_vpc\" \"main\"`, and `output \"vpc_id\"`.", "Validate with: cloudlab-tool tf-plan /home/cadet/tf_m3", "cloudlab-tool tf-plan /home/cadet/tf_m3", "TF_PLAN_VALID"),
            _lt("Verify Output Block Present", "Confirm `output` is declared in `/home/cadet/tf_m3/main.tf`.", "Add output \"vpc_id\" { value = \"vpc-1\" }", "grep -E 'output[[:space:]]+\"' /home/cadet/tf_m3/main.tf 2>/dev/null", "output"),
        ],
        [
            _q("How do you reference a declared variable named `region` inside a resource?", ["$region", "var.region", "env.region", "out.region"], 1, "var prefix.", "Use `var.<variable_name>`."),
            _q("What is the purpose of an `output` block?", ["Delete resources", "Expose values like IPs or IDs after apply", "Install providers", "Create SSH keys"], 1, "Prints summary values.", "`output` surfaces key attributes after provisioning."),
            _q("Which file automatically supplies variable values without CLI flags?", ["vars.txt", "terraform.tfvars", "package.json", "hosts.ini"], 1, "*.tfvars", "`terraform.tfvars` is auto-loaded by Terraform."),
        ],
    ),
    _m(
        "terraform-builder", 4, "repair-broken-terraform",
        "Repair Broken Terraform Code", "Debugging HCL Syntax & Missing Braces",
        "An engineer pushed broken HCL to `/home/cadet/tf_m4/broken.tf` with unbalanced braces and a typo keyword `resorce`.",
        "Fix `/home/cadet/tf_m4/broken.tf` so `cloudlab-tool tf-plan /home/cadet/tf_m4` succeeds cleanly.",
        "TERRAFORM BUILDER // SYNTAX DIAGNOSTIC",
        [
            _mg("DBG-01: CHECK", "Validate HCL syntax without touching cloud.", "terraform validate", "Syntax check"),
            _mg("DBG-02: FORMAT", "Auto-format .tf files to canonical style.", "terraform fmt", "Clean formatting"),
            _mg("DBG-03: PLAN", "Verify resource graph builds cleanly.", "terraform plan", "Plan graph"),
            _mg("DBG-04: BRACES", "Ensure every `{` has matching `}`.", "Balanced Braces", "HCL parser rule"),
        ],
        ["terraform validate", "terraform fmt", "terraform plan", "Balanced Braces", "chmod 600"],
        [
            _sec("Debugging Terraform HCL", "Use `terraform fmt` to fix indentation and spot unclosed `{}` braces, and `terraform validate` to catch misspelled block types (`resource`, `provider`, `variable`)."),
        ],
        [
            _sec("Broken Terraform Fix Karna", "`terraform fmt` aur `terraform validate` se syntax errors, galat keywords aur missing braces turant pakad me aate hain."),
        ],
        ["Never edit `.tf` files manually in production without running `fmt` + `validate` + `plan`."],
        [_ex("cloudlab-tool tf-plan /home/cadet/tf_m4", "Test HCL syntax")],
        "mkdir -p /home/cadet/tf_m4 && printf 'provider \"cloudlab\" {\n  region = \"us-east-1\"\n}\n\nresorce \"cloudlab_server\" \"api\" {\n  size = \"small\"\n\n' > /home/cadet/tf_m4/broken.tf",
        [
            _lt("Fix HCL Typo & Missing Closing Brace", "Fix `resorce` -> `resource` and add the missing `}` in `/home/cadet/tf_m4/broken.tf`.", "Run: cloudlab-tool tf-plan /home/cadet/tf_m4", "cloudlab-tool tf-plan /home/cadet/tf_m4", "TF_PLAN_VALID"),
        ],
        [
            _q("Which command checks HCL syntax and internal consistency without accessing remote APIs?", ["terraform destroy", "terraform validate", "terraform state rm", "docker ps"], 1, "Validates syntax.", "`terraform validate` verifies syntax and attribute types."),
            _q("Which command automatically formats `.tf` files to standard indentation?", ["terraform fmt", "terraform plan", "terraform apply", "terraform init"], 0, "Short for format.", "`terraform fmt` rewrites files in canonical HCL style."),
            _q("What happens if a `{` brace is left unclosed in a `.tf` file?", ["Terraform ignores it", "HCL parsing fails with syntax error", "Auto-closes", "Creates 2 servers"], 1, "Invalid syntax.", "Unbalanced braces always cause a parser failure."),
        ],
    ),
    _m(
        "terraform-builder", 5, "manage-infrastructure-state",
        "Manage Infrastructure State", "Terraform State Files & Drift",
        "A teammate deleted a server manually in the console, causing state drift between `terraform.tfstate` and reality.",
        "Apply `/home/cadet/tf_m5` to generate `terraform.tfstate`, inspect it, and run `cloudlab-tool tf-destroy /home/cadet/tf_m5` to verify clean state teardown.",
        "TERRAFORM BUILDER // STATE GUARD",
        [
            _mg("ST-01: FILE", "JSON file mapping HCL to real resource IDs.", "terraform.tfstate", "State file"),
            _mg("ST-02: INSPECT", "List tracked resources in state.", "terraform state list", "Read state"),
            _mg("ST-03: DRIFT", "Manual console edits breaking state match.", "State Drift", "Avoid click-ops"),
            _mg("ST-04: LOCK", "Prevent two engineers applying concurrently.", "State Locking", "Prevent corruption"),
        ],
        ["terraform.tfstate", "terraform state list", "State Drift", "State Locking", "git branch"],
        [
            _sec("How Terraform State Works", "`terraform.tfstate` maps your `.tf` resource names to real infrastructure IDs. In teams, store state remotely (with **State Locking**) and NEVER commit `.tfstate` secrets to public Git."),
        ],
        [
            _sec("Terraform State Kya Hai?", "`terraform.tfstate` file yaad rakhti hai ki code se kaunse real resources bane hain. Team projects me remote state + locking use karte hain."),
        ],
        ["Never edit `terraform.tfstate` by hand unless performing emergency state surgery."],
        [_ex("cloudlab-tool tf-apply /home/cadet/tf_m5", "Generate state"), _ex("cloudlab-tool tf-destroy /home/cadet/tf_m5", "Destroy tracked resources")],
        "mkdir -p /home/cadet/tf_m5 && printf 'provider \"cloudlab\" {\n  region = \"us-east-1\"\n}\nresource \"cloudlab_server\" \"db\" {\n  size = \"medium\"\n}\n' > /home/cadet/tf_m5/main.tf",
        [
            _lt("Apply & Generate State", "Run `cloudlab-tool tf-apply /home/cadet/tf_m5` to provision `cloudlab_server.db` into `terraform.tfstate`.", "Run: cloudlab-tool tf-apply /home/cadet/tf_m5", "cat /home/cadet/tf_m5/terraform.tfstate 2>/dev/null", "cloudlab_server.db"),
            _lt("Clean Teardown via Destroy", "Run `cloudlab-tool tf-destroy /home/cadet/tf_m5` to remove resources cleanly.", "Run: cloudlab-tool tf-destroy /home/cadet/tf_m5", "cat /home/cadet/tf_m5/terraform.tfstate 2>/dev/null", "\"resources\": []"),
        ],
        [
            _q("Why should teams enable State Locking on remote Terraform state?", ["Speeds up CPU", "Prevents two concurrent `apply` runs from corrupting state", "Hides outputs", "Skips init"], 1, "Concurrency safety.", "State locking prevents simultaneous writes from corrupting `.tfstate`."),
            _q("What is 'configuration drift'?", ["Fast internet", "When manual console changes diverge from `.tf` code", "Running terraform fmt", "Using modules"], 1, "Code vs reality mismatch.", "Manual edits create drift between actual resources and Terraform code."),
            _q("Should `terraform.tfstate` be committed to a public GitHub repo?", ["Yes, always", "No—it can contain sensitive secrets", "Only on Fridays", "Required for init"], 1, "May hold plaintext secrets.", "State files often contain passwords/keys and should stay in secure remote backends."),
        ],
    ),
    _m(
        "terraform-builder", 6, "rebuild-cloud-city-modules",
        "Rebuild the Cloud City", "Reusable Terraform Modules",
        "Copy-pasting 100 lines of VPC+server HCL for dev, staging, and prod is unmaintainable. Package it into a reusable **Module**!",
        "Create a module at `/home/cadet/tf_m6/modules/app/main.tf` and call it from `/home/cadet/tf_m6/main.tf` using a `module` block.",
        "TERRAFORM BUILDER // MODULE FACTORY",
        [
            _mg("MOD-01: CALL", "Invoke a reusable folder of .tf files.", "module \"app\"", "Module block"),
            _mg("MOD-02: PATH", "Point module to local folder or registry.", "source = \"./modules/app\"", "Source attribute"),
            _mg("MOD-03: INIT", "Must re-run after adding a new module.", "terraform init", "Register module"),
            _mg("MOD-04: DRY", "Don't Repeat Yourself across environments.", "Reusability", "Core IaC benefit"),
        ],
        ["module \"app\"", "source = \"./modules/app\"", "terraform init", "Reusability", "docker stop"],
        [
            _sec("Terraform Modules", "Any folder with `.tf` files can be reused as a **Module** via `module \"prod_app\" { source = \"./modules/app\" }`. Always run `terraform init` after adding or changing module sources."),
        ],
        [
            _sec("Terraform Modules", "Bar-bar same code copy karne ke bajay ek reusable `module` folder banao aur `source` se call karo."),
        ],
        ["Pass environment differences (like `instance_count`) into modules via variables."],
        [_ex("cloudlab-tool tf-plan /home/cadet/tf_m6", "Verify root + module HCL")],
        "mkdir -p /home/cadet/tf_m6/modules/app && printf 'resource \"cloudlab_server\" \"node\" {\n  size = \"micro\"\n}\n' > /home/cadet/tf_m6/modules/app/main.tf",
        [
            _lt("Invoke Reusable Module", "Create `/home/cadet/tf_m6/main.tf` with `provider \"cloudlab\" { region = \"us-east-1\" }` and `module \"city_app\" { source = \"./modules/app\" }`.", "Run: cloudlab-tool tf-plan /home/cadet/tf_m6", "cloudlab-tool tf-plan /home/cadet/tf_m6", "TF_PLAN_VALID"),
            _lt("Verify Module Reference", "Confirm `main.tf` references `./modules/app`.", "Check module source path", "grep 'modules/app' /home/cadet/tf_m6/main.tf 2>/dev/null", "modules/app"),
        ],
        [
            _q("After adding a new `module` block to `main.tf`, which command must you run?", ["terraform destroy", "terraform init", "terraform fmt", "docker ps"], 1, "Install/register modules.", "`terraform init` downloads/registers new modules."),
            _q("Which attribute inside a `module` block specifies where the module code lives?", ["from", "source", "path", "target"], 1, "Where code comes from.", "`source` points to a local path or Terraform Registry."),
            _q("Why use Terraform modules across dev, staging, and prod?", ["Eliminates duplicate HCL and enforces consistency", "Deletes state", "Avoids variables", "Disables plan"], 0, "DRY principle.", "Modules keep environments consistent with zero copy-paste."),
        ],
    ),
    _m(
        "terraform-builder", 7, "terraform-boss-battle",
        "Terraform Boss Battle", "Provision Complete IaC Stack",
        "BOSS ALERT: Provision the entire Cloud City infrastructure from zero using Terraform provider, variables, VPC + server resources, outputs, and `apply`!",
        "Author `/home/cadet/tf_boss/main.tf` and execute `cloudlab-tool tf-apply /home/cadet/tf_boss` to unlock World 5: Ansible Automation Kingdom!",
        "TERRAFORM BUILDER // MASTER ARCHITECT",
        [
            _mg("BOSS-01: PROVIDER", "Configure target cloud provider.", "provider", "Plugin setup"),
            _mg("BOSS-02: VARS", "Avoid hardcoded values.", "variable", "Parameterize"),
            _mg("BOSS-03: BUILD", "Plan and apply full stack.", "terraform apply", "Provision stack"),
            _mg("BOSS-04: STATE", "Verify state tracks all resources.", "terraform.tfstate", "Tracked resources"),
        ],
        ["provider", "variable", "terraform apply", "terraform.tfstate", "Action: *"],
        [
            _sec("End-to-End IaC Delivery", "Combine `provider`, `variable`, `resource` (VPC + Server), and `output`, validate via `plan`, and persist state with `apply`."),
        ],
        [
            _sec("Full IaC Delivery", "`provider`, `variable`, `resource` aur `output` ko ek sath likhkar `apply` karo."),
        ],
        ["Completing this Boss Battle unlocks World 5: Ansible Automation Kingdom!"],
        [_ex("cloudlab-tool tf-apply /home/cadet/tf_boss", "Apply complete Terraform stack")],
        "mkdir -p /home/cadet/tf_boss",
        [
            _lt("Author Complete Terraform Stack", "Create `/home/cadet/tf_boss/main.tf` with `provider \"cloudlab\"`, `variable`, `resource \"cloudlab_vpc\" \"net\"`, `resource \"cloudlab_server\" \"app\"`, and `output`.", "Validate and apply: cloudlab-tool tf-apply /home/cadet/tf_boss", "cat /home/cadet/tf_boss/terraform.tfstate 2>/dev/null", "cloudlab_server.app"),
            _lt("Verify VPC Also Provisioned", "Ensure `cloudlab_vpc.net` is recorded in `terraform.tfstate`.", "Run tf-apply after adding cloudlab_vpc.net", "cat /home/cadet/tf_boss/terraform.tfstate 2>/dev/null", "cloudlab_vpc.net"),
        ],
        [
            _q("In what order should you run Terraform commands to deploy safely?", ["destroy -> init -> apply", "init -> plan -> apply", "apply -> init -> plan", "plan -> destroy -> init"], 1, "Initialize, preview, apply.", "`init`, then `plan`, then `apply`."),
            _q("Where does Terraform record the IDs of created resources?", ["main.tf", "terraform.tfstate", "Dockerfile", ".env"], 1, "State file.", "`terraform.tfstate` tracks created resources."),
            _q("How do you pass a variable `env` into a resource?", ["var.env", "$env", "module.env", "out.env"], 0, "var prefix.", "`var.env` accesses the declared variable."),
        ],
        is_boss=1,
    ),

    # ==================== WORLD 5: ANSIBLE AUTOMATION KINGDOM ====================
    _m(
        "ansible-kingdom", 1, "meet-automation-robot",
        "Meet the Automation Robot", "Agentless SSH & Control Node Basics",
        "Manual SSH on 200 servers is failing! Initialize the Ansible Automation Kingdom by preparing the control node configuration.",
        "Learn agentless architecture and create a valid `ansible.cfg` in `/home/cadet/ansible_m1/ansible.cfg`.",
        "ANSIBLE KINGDOM // CONTROL NODE",
        [
            _mg("ANS-01: AGENTLESS", "Protocol Ansible uses to manage Linux nodes.", "SSH", "No agent required"),
            _mg("ANS-02: PUSH", "Default execution direction from control node.", "Push Model", "Control pushes tasks"),
            _mg("ANS-03: IDEMPOTENT", "Running twice produces the exact same safe state.", "Idempotency", "Safe re-runs"),
            _mg("ANS-04: CONFIG", "Default Ansible settings file.", "ansible.cfg", "Control config"),
        ],
        ["SSH", "Push Model", "Idempotency", "ansible.cfg", "FROM alpine"],
        [
            _sec("Why Ansible?", "Ansible is **agentless**—managed servers only need SSH and Python! It uses a **push model** and is **idempotent**, meaning running a playbook 10 times produces the exact same safe state without breaking servers."),
        ],
        [
            _sec("Ansible Kyun Khaas Hai?", "Ansible me target servers par koi agent install nahi karna padta—yeh seedha **SSH** se kaam karta hai aur **idempotent** hai."),
        ],
        ["The machine you run Ansible FROM is called the Control Node; target servers are Managed Nodes."],
        [_ex("cat ansible.cfg", "Inspect control node configuration")],
        "mkdir -p /home/cadet/ansible_m1",
        [
            _lt("Configure Control Node", "Create `/home/cadet/ansible_m1/ansible.cfg` containing `[defaults]` and `inventory = ./hosts.ini`.", "Run: printf '[defaults]\\ninventory = ./hosts.ini\\n' > /home/cadet/ansible_m1/ansible.cfg", "cat /home/cadet/ansible_m1/ansible.cfg 2>/dev/null", "inventory = ./hosts.ini"),
        ],
        [
            _q("What does 'agentless' mean in Ansible?", ["No special daemon needs to be installed on managed servers", "No passwords exist", "Only works offline", "Requires Docker"], 0, "Uses standard SSH.", "Managed Linux nodes only need SSH and Python."),
            _q("What does 'idempotent' mean?", ["Runs only once ever", "Applying the same task repeatedly yields the same end state safely", "Deletes files on retry", "Requires root"], 1, "Safe to re-run.", "Idempotent modules only make changes when current state differs from desired state."),
            _q("Which transport protocol does Ansible use by default for Linux servers?", ["FTP", "SSH", "SMTP", "ICMP"], 1, "Secure Shell.", "Ansible connects to Linux targets over SSH."),
        ],
    ),
    _m(
        "ansible-kingdom", 2, "connect-multiple-servers",
        "Connect Multiple Servers", "Ad-Hoc Commands (`ansible all -m ping`)",
        "Operators need a quick one-liner to check disk space and connectivity across all fleet servers without writing a full script.",
        "Author ad-hoc command specs in `/home/cadet/ansible_m2/adhoc.txt` using `-m ping` and `-a \"uptime\"`.",
        "ANSIBLE KINGDOM // AD-HOC RELAY",
        [
            _mg("ADH-01: PING", "Test SSH & Python readiness on all hosts.", "ansible all -m ping", "Module ping"),
            _mg("ADH-02: SHELL", "Run quick command uptime via -a.", "ansible web -a uptime", "Argument flag"),
            _mg("ADH-03: PRIV", "Escalate to sudo privileges.", "--become", "Root escalation"),
            _mg("ADH-04: TARGET", "Target only database servers group.", "ansible db -m ping", "Group filter"),
        ],
        ["ansible all -m ping", "ansible web -a uptime", "--become", "ansible db -m ping", "terraform init"],
        [
            _sec("Ad-Hoc Commands", "Ad-hoc commands are quick one-liners: `ansible <group> -i hosts.ini -m <module> -a \"<args>\"`. Note that Ansible's `ping` module tests SSH + Python execution, not ICMP!"),
        ],
        [
            _sec("Ad-Hoc Commands", "Chhote urgent kaam ke liye `ansible all -m ping` ya `ansible web -a uptime` jaise one-liner chalate hain."),
        ],
        ["Use `--become` (formerly `--sudo`) when an ad-hoc task needs root privileges."],
        [_ex("ansible all -i hosts.ini -m ping", "Verify fleet connectivity")],
        "mkdir -p /home/cadet/ansible_m2",
        [
            _lt("Record Ad-Hoc Fleet Commands", "Write `ansible all -m ping` and `ansible web -a uptime` into `/home/cadet/ansible_m2/adhoc.txt`.", "Run: printf 'ansible all -m ping\\nansible web -a uptime\\n' > /home/cadet/ansible_m2/adhoc.txt", "cat /home/cadet/ansible_m2/adhoc.txt 2>/dev/null", "ansible all -m ping"),
        ],
        [
            _q("What does `ansible all -m ping` actually test?", ["ICMP network latency", "SSH connectivity and Python availability on target nodes", "DNS TTL", "Docker Hub"], 1, "Not ICMP ping!", "Ansible's `ping` module verifies SSH login + Python execution."),
            _q("Which flag specifies the module name in an Ansible ad-hoc command?", ["-a", "-m", "-i", "-u"], 1, "m for module.", "`-m` selects the Ansible module."),
            _q("Which flag executes commands with `sudo` privileges?", ["--root", "--become", "--admin", "--force"], 1, "Become superuser.", "`--become` elevates privileges on managed nodes."),
        ],
    ),
    _m(
        "ansible-kingdom", 3, "create-first-inventory",
        "Create Your First Inventory", "INI Inventories, Groups & Host Vars",
        "Target servers are currently an unsorted mess. Group them cleanly into `[web]` and `[db]` inside an Ansible inventory.",
        "Create `/home/cadet/ansible_m3/hosts.ini` with `[web]` and `[db]` groups and validate it.",
        "ANSIBLE KINGDOM // FLEET DIRECTORY",
        [
            _mg("INV-01: GROUP", "Group header for web servers.", "[web]", "INI section"),
            _mg("INV-02: FILE", "Pass inventory file on CLI.", "-i hosts.ini", "Inventory flag"),
            _mg("INV-03: USER", "Set SSH login username per host.", "ansible_user=ubuntu", "Host variable"),
            _mg("INV-04: ALL", "Built-in group matching every host.", "all", "Default group"),
        ],
        ["[web]", "-i hosts.ini", "ansible_user=ubuntu", "all", "FROM nginx"],
        [
            _sec("Ansible Inventories", "An inventory file (`hosts.ini`) lists managed host IPs/hostnames organized under `[group_name]` headers so playbooks can target specific tiers like `[web]` or `[db]`."),
        ],
        [
            _sec("Inventory File", "`hosts.ini` me servers ko `[web]` aur `[db]` jaise groups me list karte hain."),
        ],
        ["Use `[web:vars]` in INI inventories to assign variables to an entire group."],
        [_ex("cloudlab-tool ansible-run hosts.ini playbook.yml", "Verify inventory parsing")],
        "mkdir -p /home/cadet/ansible_m3",
        [
            _lt("Build Grouped Inventory", "Create `/home/cadet/ansible_m3/hosts.ini` containing `[web]` with at least one host (e.g. `10.0.2.10`) and `[db]` with at least one host (`10.0.2.20`).", "Run: printf '[web]\\n10.0.2.10\\n\\n[db]\\n10.0.2.20\\n' > /home/cadet/ansible_m3/hosts.ini", "grep -E '^\\[web\\]' /home/cadet/ansible_m3/hosts.ini && grep -E '^\\[db\\]' /home/cadet/ansible_m3/hosts.ini && echo INV_OK", "INV_OK"),
        ],
        [
            _q("How are server groups defined inside an INI inventory file?", ["<web>", "[web]", "{web}", "(web)"], 1, "Square brackets.", "Group headers use `[group_name]` syntax."),
            _q("Which CLI flag tells Ansible which inventory file to read?", ["-f", "-i", "-m", "-p"], 1, "i for inventory.", "`-i hosts.ini` specifies the inventory."),
            _q("Which special built-in group always targets every host in the inventory?", ["every", "global", "all", "root"], 2, "3 letters.", "`all` matches every host."),
        ],
    ),
    _m(
        "ansible-kingdom", 4, "write-first-playbook",
        "Write Your First Playbook", "YAML Playbooks & Tasks",
        "Now automate multi-step server setup by writing a declarative YAML Playbook.",
        "Author `/home/cadet/ansible_m4/playbook.yml` targeting `hosts: web` with `tasks:` and run `cloudlab-tool ansible-run /home/cadet/ansible_m4/hosts.ini /home/cadet/ansible_m4/playbook.yml`.",
        "ANSIBLE KINGDOM // PLAYBOOK STUDIO",
        [
            _mg("PLY-01: HOSTS", "Specify which inventory group to configure.", "hosts: web", "Target group"),
            _mg("PLY-02: TASKS", "List of ordered automation steps.", "tasks:", "Task list"),
            _mg("PLY-03: ESCALATE", "Run play with root privileges.", "become: yes", "Sudo mode"),
            _mg("PLY-04: RUN", "Execute a YAML playbook.", "ansible-playbook", "CLI runner"),
        ],
        ["hosts: web", "tasks:", "become: yes", "ansible-playbook", "docker rm"],
        [
            _sec("Anatomy of a Playbook", "Playbooks are YAML lists of **plays**. Each play specifies `hosts`, optional `become: true`, and `tasks:`—each task calls an Ansible module like `apt`, `copy`, or `service`."),
        ],
        [
            _sec("Playbook Kya Hai?", "Playbook ek YAML file hai jisme `hosts` (kahan chalana hai) aur `tasks` (kya steps karne hain) likhe hote hain."),
        ],
        ["Always name every task (`- name: Install nginx`) for readable logs!"],
        [_ex("cloudlab-tool ansible-run hosts.ini playbook.yml", "Dry-run your playbook")],
        "mkdir -p /home/cadet/ansible_m4 && printf '[web]\\nweb-01\\n' > /home/cadet/ansible_m4/hosts.ini",
        [
            _lt("Author & Execute Playbook", "Create `/home/cadet/ansible_m4/playbook.yml` with `hosts: web` and at least one task under `tasks:`, then run `cloudlab-tool ansible-run`.", "Run: cloudlab-tool ansible-run /home/cadet/ansible_m4/hosts.ini /home/cadet/ansible_m4/playbook.yml", "cloudlab-tool ansible-run /home/cadet/ansible_m4/hosts.ini /home/cadet/ansible_m4/playbook.yml", "ANSIBLE_RUN_OK"),
        ],
        [
            _q("Which command executes an Ansible YAML playbook?", ["ansible-run", "ansible-playbook", "ansible-exec", "terraform apply"], 1, "Includes 'playbook'.", "`ansible-playbook -i hosts.ini playbook.yml` executes playbooks."),
            _q("In a playbook YAML, what key holds the list of module calls to execute?", ["jobs:", "tasks:", "steps:", "stages:"], 1, "List of tasks.", "`tasks:` contains the ordered task items."),
            _q("Which playbook attribute enables privilege escalation (sudo)?", ["root: true", "become: true", "admin: yes", "chmod: 777"], 1, "Same word as `--become`.", "`become: true` enables privilege escalation."),
        ],
    ),
    _m(
        "ansible-kingdom", 5, "install-applications-automatically",
        "Install Applications Automatically", "Modules & Variables in Playbooks",
        "Web servers across the kingdom need `nginx` installed and `app_port` parameterized via Ansible `vars`.",
        "Create `/home/cadet/ansible_m5/install.yml` using `vars:` and two tasks (package install + service ensure started) and validate with `cloudlab-tool ansible-run`.",
        "ANSIBLE KINGDOM // PACKAGE ENGINE",
        [
            _mg("APP-01: PKG", "Install packages on Debian/Ubuntu.", "apt:", "Package module"),
            _mg("APP-02: SVC", "Ensure service is started & enabled.", "service:", "Daemon module"),
            _mg("APP-03: VARS", "Define playbook variables.", "vars:", "Playbook variables"),
            _mg("APP-04: JINJA", "Interpolate variable in YAML.", "{{ app_port }}", "Jinja2 syntax"),
        ],
        ["apt:", "service:", "vars:", "{{ app_port }}", "cd .."],
        [
            _sec("Modules & Variables", "Use built-in modules (`apt`, `dnf`, `copy`, `service`) instead of raw `shell` commands whenever possible so Ansible stays idempotent. Reference variables using Jinja2 braces `\"{{ var_name }}\"`."),
        ],
        [
            _sec("Modules aur Variables", "Raw commands ke bajay `apt`, `copy`, `service` modules use karo aur variables ko `{{ var }}` me likho."),
        ],
        ["Quote YAML strings starting with `{{` so YAML doesn't confuse them with dictionaries!"],
        [_ex("cloudlab-tool ansible-run hosts.ini install.yml", "Run package & service playbook")],
        "mkdir -p /home/cadet/ansible_m5 && printf '[web]\\nweb-01\\nweb-02\\n' > /home/cadet/ansible_m5/hosts.ini",
        [
            _lt("Create Parameterized App Playbook", "Create `/home/cadet/ansible_m5/install.yml` with `hosts: web`, `vars:`, and `tasks:` (at least 2 tasks), then verify with `cloudlab-tool ansible-run`.", "Run: cloudlab-tool ansible-run /home/cadet/ansible_m5/hosts.ini /home/cadet/ansible_m5/install.yml", "cloudlab-tool ansible-run /home/cadet/ansible_m5/hosts.ini /home/cadet/ansible_m5/install.yml", "ANSIBLE_RUN_OK"),
        ],
        [
            _q("How do you insert a variable `http_port` inside an Ansible YAML task?", ["$http_port", "var.http_port", "{{ http_port }}", "<http_port>"], 2, "Double curly braces.", "Ansible uses Jinja2 `{{ variable }}` syntax."),
            _q("Why prefer the `apt` or `service` module over raw `shell` commands?", ["Modules are idempotent and cross-check desired state", "Shell doesn't work in Linux", "Faster CPU", "Skips SSH"], 0, "Idempotency.", "Dedicated modules inspect state before changing anything."),
            _q("Which module copies a file from the control node to managed servers?", ["fetch", "copy", "ping", "apt"], 1, "Copy local -> remote.", "`copy` transfers files to managed nodes."),
        ],
    ),
    _m(
        "ansible-kingdom", 6, "fix-configuration-failures",
        "Fix Configuration Failures", "Handlers & Roles",
        "When nginx config changes, the server keeps serving stale config unless a **Handler** restarts nginx! Plus `/home/cadet/ansible_m6/broken.yml` has invalid YAML tabs.",
        "Fix `/home/cadet/ansible_m6/broken.yml`, add a `handlers:` section triggered by `notify:`, and run `cloudlab-tool ansible-run`.",
        "ANSIBLE KINGDOM // HANDLER MATRIX",
        [
            _mg("HDL-01: TRIGGER", "Tell a task to invoke a handler on change.", "notify:", "Trigger on changed"),
            _mg("HDL-02: SECTION", "Playbook block holding restart tasks.", "handlers:", "Runs once at end"),
            _mg("HDL-03: STRUCTURE", "Reusable directory layout for tasks/vars.", "Ansible Role", "Modular automation"),
            _mg("HDL-04: CHECK", "Preview playbook without modifying hosts.", "--check", "Dry-run mode"),
        ],
        ["notify:", "handlers:", "Ansible Role", "--check", "public_access_block"],
        [
            _sec("Handlers & Roles", "**Handlers** only run when a task reports `changed` and calls `notify: Restart nginx`—preventing needless restarts! **Roles** organize large automation into `tasks/`, `handlers/`, `templates/`, and `vars/` folders."),
        ],
        [
            _sec("Handlers aur Roles", "**Handlers** tabhi chalte hain jab koi config file change ho aur task `notify:` call kare. **Roles** bade automation ko clean folders me organize karte hain."),
        ],
        ["Handlers always run once at the end of a play, even if notified by multiple tasks."],
        [_ex("cloudlab-tool ansible-run hosts.ini broken.yml", "Verify fixed handler playbook")],
        "mkdir -p /home/cadet/ansible_m6 && printf '[web]\\nweb-01\\n' > /home/cadet/ansible_m6/hosts.ini && printf -- '- hosts: web\n  tasks:\n\t- name: Update config\n      debug:\n        msg: updated\n' > /home/cadet/ansible_m6/broken.yml",
        [
            _lt("Fix YAML Tabs & Add Handlers", "Remove the tab character in `/home/cadet/ansible_m6/broken.yml`, add `notify: Restart web` and a `handlers:` block, then run `cloudlab-tool ansible-run`.", "Replace tabs with 2-space indent and add handlers:, then run cloudlab-tool ansible-run", "cloudlab-tool ansible-run /home/cadet/ansible_m6/hosts.ini /home/cadet/ansible_m6/broken.yml", "ANSIBLE_RUN_OK"),
            _lt("Verify Handler Definition", "Ensure `handlers:` exists in `/home/cadet/ansible_m6/broken.yml`.", "Include handlers: block", "grep 'handlers:' /home/cadet/ansible_m6/broken.yml 2>/dev/null", "handlers:"),
        ],
        [
            _q("When does an Ansible handler execute?", ["On every task even if unchanged", "Only when notified by a task that changed state", "Before tasks start", "Only on failure"], 1, "Triggered by notify on change.", "Handlers run once at play end only if notified by a changed task."),
            _q("What happens if you use Tab characters for indentation in Ansible YAML?", ["Works fine", "YAML syntax error", "Converted to JSON", "Runs twice"], 1, "YAML forbids tabs.", "YAML strictly requires spaces, never tabs."),
            _q("What is an Ansible Role?", ["A Linux username", "A standardized folder structure for reusable automation", "An SSH key", "A Docker network"], 1, "Modular folder layout.", "Roles bundle tasks, handlers, vars, and templates cleanly."),
        ],
    ),
    _m(
        "ansible-kingdom", 7, "ansible-boss-battle",
        "Ansible Boss Battle", "Configure Multiple Servers Automatically",
        "BOSS ALERT: Configure the entire multi-tier Ansible Kingdom (`[web]` + `[db]` servers) in a single automated playbook run!",
        "Author `/home/cadet/ansible_boss/hosts.ini` and `/home/cadet/ansible_boss/site.yml` with `vars:`, `tasks:`, and `handlers:` to unlock World 6: CI/CD Arena!",
        "ANSIBLE KINGDOM // FLEET BOSS",
        [
            _mg("BOSS-01: FLEET", "Group web and db tiers in inventory.", "hosts.ini", "Multi-tier inventory"),
            _mg("BOSS-02: PLAY", "Automate packages & configs cleanly.", "site.yml", "Master playbook"),
            _mg("BOSS-03: HANDLER", "Restart services only on config change.", "notify + handlers", "Zero downtime"),
            _mg("BOSS-04: VERIFY", "Execute across all managed nodes.", "ansible-playbook", "Fleet rollout"),
        ],
        ["hosts.ini", "site.yml", "notify + handlers", "ansible-playbook", "rm -rf"],
        [
            _sec("Fleet Automation Mastery", "Master playbooks combine multi-group inventories, variables, idempotent tasks, and handlers to configure dozens or hundreds of servers in seconds."),
        ],
        [
            _sec("Fleet Automation", "Inventory groups, variables, tasks aur handlers ko jodkar poora server fleet ek command se configure karo."),
        ],
        ["Completing this Boss Battle unlocks the final world: World 6 – CI/CD Arena!"],
        [_ex("cloudlab-tool ansible-run hosts.ini site.yml", "Deploy fleet configuration")],
        "mkdir -p /home/cadet/ansible_boss",
        [
            _lt("Create Multi-Tier Fleet Inventory", "Create `/home/cadet/ansible_boss/hosts.ini` with `[web]` and `[db]` server groups.", "Include [web] and [db] hosts", "grep -E '^\\[db\\]' /home/cadet/ansible_boss/hosts.ini 2>/dev/null", "[db]"),
            _lt("Run Master Fleet Playbook", "Create `/home/cadet/ansible_boss/site.yml` with `hosts: all`, `vars:`, `tasks:`, and `handlers:`, then run `cloudlab-tool ansible-run`.", "Run: cloudlab-tool ansible-run /home/cadet/ansible_boss/hosts.ini /home/cadet/ansible_boss/site.yml", "cloudlab-tool ansible-run /home/cadet/ansible_boss/hosts.ini /home/cadet/ansible_boss/site.yml", "ANSIBLE_RUN_OK"),
        ],
        [
            _q("How can one playbook configure both `[web]` and `[db]` differently?", ["Write separate plays in the same YAML file", "Duplicate servers", "Disable SSH", "Remove inventory"], 0, "A playbook is a list of plays.", "Multiple plays in `site.yml` can target `hosts: web` and `hosts: db`."),
            _q("Which flag runs `ansible-playbook` in dry-run mode?", ["--dry", "--check", "--test", "--plan"], 1, "check mode.", "`--check` simulates changes without altering remote servers."),
            _q("Which world unlocks after the Ansible Boss Battle?", ["Linux City", "Docker Factory", "CI/CD Arena", "Terraform Builder"], 2, "World 6.", "CI/CD Arena is the final world."),
        ],
        is_boss=1,
    ),

    # ==================== WORLD 6: CI/CD ARENA ====================
    _m(
        "cicd-arena", 1, "enter-the-git-arena",
        "Enter the Git Arena", "Git Init, Branches & Commits",
        "Developers are overwriting each other's code directly on `main` with zero version history!",
        "Initialize a real Git repository in `/home/cadet/git_m1`, create a feature branch `fix-pipeline`, commit `app.py`, and verify with `git`.",
        "CI/CD ARENA // GIT COMMANDS",
        [
            _mg("GIT-01: INIT", "Create a new local Git repository.", "git init", "Initialize repo"),
            _mg("GIT-02: BRANCH", "Create and switch to branch fix-api.", "git checkout -b fix-api", "Feature branch"),
            _mg("GIT-03: STAGE", "Add modified files to staging area.", "git add .", "Stage changes"),
            _mg("GIT-04: SAVE", "Record staged snapshot in Git history.", "git commit -m \"fix\"", "Create commit"),
        ],
        ["git init", "git checkout -b fix-api", "git add .", "git commit -m \"fix\"", "docker build"],
        [
            _sec("Git Branching & Commits", "`git init` creates a repository. Always create a branch (`git checkout -b feature`) before editing, stage changes (`git add <file>`), and save a snapshot (`git commit -m \"message\"`)."),
        ],
        [
            _sec("Git Branching aur Commits", "Seedha `main` par code edit mat karo—`git checkout -b feature` se nayi branch banao, `git add` aur `git commit` se save karo."),
        ],
        ["Use `git status` constantly to see modified, staged, and untracked files."],
        [_ex("git init", "Initialize repo"), _ex("git checkout -b fix-pipeline", "Create branch"), _ex("git add app.py && git commit -m 'init'", "Commit snapshot")],
        "mkdir -p /home/cadet/git_m1 && printf 'print(\"arena\")\n' > /home/cadet/git_m1/app.py && git config --global user.email 'cadet@cloudlab.dev' && git config --global user.name 'Cadet'",
        [
            _lt("Initialize Git Repo & Feature Branch", "Inside `/home/cadet/git_m1`, run `git init` and create/switch to branch `fix-pipeline` (`git checkout -b fix-pipeline`).", "Run: cd /home/cadet/git_m1 && git init && git checkout -b fix-pipeline", "git -C /home/cadet/git_m1 branch --show-current 2>/dev/null", "fix-pipeline"),
            _lt("Stage & Commit app.py", "Stage `app.py` (`git add app.py`) and commit it (`git commit -m \"rescue\"`).", "Run: git -C /home/cadet/git_m1 add app.py && git -C /home/cadet/git_m1 commit -m 'rescue'", "git -C /home/cadet/git_m1 log -n 1 --oneline 2>/dev/null", "rescue"),
        ],
        [
            _q("Which command creates a new branch named `feat-login` and switches to it immediately?", ["git branch feat-login", "git checkout -b feat-login", "git init feat-login", "git add feat-login"], 1, "checkout -b (or switch -c).", "`git checkout -b <name>` creates and switches to the branch."),
            _q("What command moves modified files into Git's staging area?", ["git commit", "git add", "git push", "git log"], 1, "Stage before committing.", "`git add` stages changes for the next commit."),
            _q("Which command shows which branch you are on and what files changed?", ["git status", "git init", "git clone", "git rm"], 0, "Current repo status.", "`git status` summarizes branch and working tree state."),
        ],
    ),
    _m(
        "cicd-arena", 2, "connect-github-repository",
        "Connect the GitHub Repository", "Remotes, Pull Requests & Branch Protection",
        "Local commits never reach the team if remotes aren't wired and Pull Requests aren't enforcing reviews!",
        "Configure a local bare remote repo + push from `/home/cadet/git_m2/app` and merge cleanly.",
        "CI/CD ARENA // REMOTE & PR FLOW",
        [
            _mg("REM-01: LINK", "Attach remote origin URL to local repo.", "git remote add origin", "Add remote"),
            _mg("REM-02: PUSH", "Upload branch commits to origin.", "git push -u origin main", "Push upstream"),
            _mg("REM-03: REVIEW", "Propose & review branch changes before merge.", "Pull Request", "Code review gate"),
            _mg("REM-04: GUARD", "Require CI pass & review before merging main.", "Branch Protection", "Protect main"),
        ],
        ["git remote add origin", "git push -u origin main", "Pull Request", "Branch Protection", "chmod 777"],
        [
            _sec("Remotes & Pull Requests", "A **Remote** (`origin`) links your local repo to GitHub/GitLab. Developers push feature branches (`git push -u origin feat`) and open a **Pull Request (PR)** so automated CI tests and teammates review code before merging into `main`."),
        ],
        [
            _sec("Remote aur Pull Request", "Apne branch ko `git push` se remote par bhejo aur `main` me merge karne se pehle Pull Request par tests aur review run karo."),
        ],
        ["Enable Branch Protection on `main` so failing tests block merges automatically."],
        [_ex("git remote -v", "Show configured remotes"), _ex("git push -u origin feature", "Push branch to remote")],
        "mkdir -p /home/cadet/git_m2/remote.git /home/cadet/git_m2/app && git init --bare /home/cadet/git_m2/remote.git && git config --global user.email 'cadet@cloudlab.dev' && git config --global user.name 'Cadet' && cd /home/cadet/git_m2/app && git init -b main && printf 'v1\n' > README.md && git add README.md && git commit -m 'initial'",
        [
            _lt("Connect Remote & Push Main Branch", "In `/home/cadet/git_m2/app`, add `origin` pointing to `/home/cadet/git_m2/remote.git` and run `git push -u origin main`.", "Run: cd /home/cadet/git_m2/app && git remote add origin /home/cadet/git_m2/remote.git && git push -u origin main", "git -C /home/cadet/git_m2/remote.git branch 2>/dev/null", "main"),
        ],
        [
            _q("Why use Pull Requests instead of pushing directly to `main`?", ["Allows code review and automated CI checks before merging", "Deletes Git history", "Skips testing", "Avoids branches"], 0, "Quality gate.", "PRs enforce peer review and automated CI checks."),
            _q("What is the conventional default name for the primary remote repository?", ["upstream", "origin", "master", "head"], 1, "Starts with o...", "`origin` is the default remote alias."),
            _q("Which command lists configured remote URLs?", ["git status", "git remote -v", "git log", "git branch"], 1, "Verbose remote list.", "`git remote -v` shows fetch and push URLs."),
        ],
    ),
    _m(
        "cicd-arena", 3, "build-the-ci-pipeline",
        "Build the CI Pipeline", "GitHub Actions YAML Workflows & Automated Testing",
        "Developers are merging untested Python code that breaks production! Set up an automated CI workflow.",
        "Author `.github/workflows/ci.yml` inside `/home/cadet/ci_m3` with `on: [push, pull_request]` and a `test` job, then validate with `cloudlab-tool ci-check`.",
        "CI/CD ARENA // CI BUILDER",
        [
            _mg("CI-01: TRIGGER", "Events that start the workflow.", "on: [push, pull_request]", "Workflow triggers"),
            _mg("CI-02: RUNNER", "Virtual machine OS running the job.", "runs-on: ubuntu-latest", "GitHub runner"),
            _mg("CI-03: CHECKOUT", "Download repo code inside CI runner.", "actions/checkout@v4", "Checkout step"),
            _mg("CI-04: TEST", "Execute automated test suite.", "pytest / unittest", "Verify quality"),
        ],
        ["on: [push, pull_request]", "runs-on: ubuntu-latest", "actions/checkout@v4", "pytest / unittest", "terraform destroy"],
        [
            _sec("GitHub Actions CI Workflows", "Workflows live in `.github/workflows/*.yml`. Define `on:` triggers, `jobs:`, `runs-on: ubuntu-latest`, and `steps:` to checkout code, install dependencies, and run tests automatically."),
        ],
        [
            _sec("CI Pipeline Kya Hai?", "`.github/workflows/ci.yml` me har push/PR par code checkout karke automated tests chalana Continuous Integration (CI) hai."),
        ],
        ["Failing tests in CI immediately turn the PR red and prevent broken merges."],
        [_ex("cloudlab-tool ci-check .github/workflows/ci.yml", "Validate GitHub Actions YAML")],
        "mkdir -p /home/cadet/ci_m3/.github/workflows",
        [
            _lt("Create CI Workflow YAML", "Create `/home/cadet/ci_m3/.github/workflows/ci.yml` with `on:`, `jobs:`, `runs-on: ubuntu-latest`, and `steps:` running tests.", "Validate with: cloudlab-tool ci-check /home/cadet/ci_m3/.github/workflows/ci.yml", "cloudlab-tool ci-check /home/cadet/ci_m3/.github/workflows/ci.yml", "CI_WORKFLOW_VALID"),
        ],
        [
            _q("Where must GitHub Actions workflow YAML files be stored?", [".github/workflows/", "workflows/", ".git/hooks/", "ci/yaml/"], 0, "Inside .github.", "GitHub Actions scans `.github/workflows/*.yml`."),
            _q("Which key defines the OS environment for a GitHub Actions job?", ["image:", "runs-on:", "from:", "hosts:"], 1, "runs-on.", "`runs-on: ubuntu-latest` selects the runner VM."),
            _q("What does `actions/checkout@v4` do?", ["Deploys to AWS", "Checks out your repository code onto the CI runner", "Builds Docker", "Deletes branches"], 1, "Clones repo into runner.", "Without checkout, the runner workspace is empty."),
        ],
    ),
    _m(
        "cicd-arena", 4, "fix-failed-workflow",
        "Fix the Failed Workflow", "Debugging Broken CI YAML & Failing Unit Tests",
        "ALERT: The CI pipeline is red! Both `.github/workflows/ci.yml` (wrong key `run_on` instead of `runs-on`) AND `test_app.py` (broken assertion) are failing.",
        "Fix the YAML key in `/home/cadet/ci_m4/.github/workflows/ci.yml` and repair `/home/cadet/ci_m4/calc.py` so `unittest` passes!",
        "CI/CD ARENA // PIPELINE MEDIC",
        [
            _mg("FIX-01: SYNTAX", "Correct runner key in workflow YAML.", "runs-on:", "Not run_on"),
            _mg("FIX-02: TEST", "Run Python unit tests locally.", "python3 -m unittest", "Run test suite"),
            _mg("FIX-03: LOGS", "Inspect failed step output first.", "CI Job Logs", "Diagnose red X"),
            _mg("FIX-04: GREEN", "Ensure exit code 0 on test step.", "Exit Code 0", "Passing status"),
        ],
        ["runs-on:", "python3 -m unittest", "CI Job Logs", "Exit Code 0", "Action: *"],
        [
            _sec("Debugging Failed Pipelines", "When CI fails, check: 1) YAML syntax (`runs-on`, indentation). 2) Which step returned a non-zero exit code. 3) Run the failing test command locally to reproduce and fix."),
        ],
        [
            _sec("Failed Pipeline Debug Karna", "Red build dekh kar pehle YAML check karo, fir dekho kaunsi test command non-zero exit code de rahi hai aur use local me fix karo."),
        ],
        ["Any command exiting non-zero (e.g., exit code 1) automatically halts the CI job."],
        [_ex("python3 -m unittest discover", "Run unit tests"), _ex("cloudlab-tool ci-check .github/workflows/ci.yml", "Verify workflow YAML")],
        "mkdir -p /home/cadet/ci_m4/.github/workflows && printf 'name: CI\non: [push]\njobs:\n  test:\n    run_on: ubuntu-latest\n    steps:\n      - run: python3 -m unittest\n' > /home/cadet/ci_m4/.github/workflows/ci.yml && printf 'def add(a, b):\n    return a - b\n' > /home/cadet/ci_m4/calc.py && printf 'import unittest\nfrom calc import add\nclass T(unittest.TestCase):\n    def test_add(self):\n        self.assertEqual(add(2, 3), 5)\n' > /home/cadet/ci_m4/test_calc.py",
        [
            _lt("Fix Broken Workflow YAML", "Change `run_on:` to `runs-on:` in `/home/cadet/ci_m4/.github/workflows/ci.yml`.", "Run: cloudlab-tool ci-check /home/cadet/ci_m4/.github/workflows/ci.yml", "cloudlab-tool ci-check /home/cadet/ci_m4/.github/workflows/ci.yml", "CI_WORKFLOW_VALID"),
            _lt("Fix Failing Unit Test Bug", "Fix `add(a, b)` in `/home/cadet/ci_m4/calc.py` to `return a + b` so `unittest` passes.", "Run: cd /home/cadet/ci_m4 && python3 -m unittest", "cd /home/cadet/ci_m4 && python3 -m unittest 2>&1", "OK"),
        ],
        [
            _q("How does a CI runner know whether a step failed?", ["By file size", "A non-zero exit code (e.g. 1)", "By branch name", "By CSS color"], 1, "Unix exit status.", "Exit code 0 means success; non-zero fails the step."),
            _q("Which YAML key is valid in GitHub Actions?", ["run_on:", "runs-on:", "os-type:", "runner:"], 1, "runs-on with hyphen.", "`runs-on:` is the required key."),
            _q("Why run failing tests locally before pushing a fix?", ["Faster feedback loop without waiting for CI queues", "Skips Git", "Deletes repo", "Avoids YAML"], 0, "Fast local iteration.", "Local verification speeds up debugging dramatically."),
        ],
    ),
    _m(
        "cicd-arena", 5, "create-docker-build-pipeline",
        "Create a Docker Build Pipeline", "Automated Container Build & Tagging in CI",
        "Tests are passing, but images are still built manually on laptops! Automate Docker builds inside the CI pipeline.",
        "Create `/home/cadet/ci_m5/.github/workflows/docker-ci.yml` that builds and tags a Docker image using commit SHA (`${{ github.sha }}`), and validate it.",
        "CI/CD ARENA // ARTIFACT PIPELINE",
        [
            _mg("PKG-01: BUILD", "Build image in CI runner.", "docker build", "Compile artifact"),
            _mg("PKG-02: TAG", "Tag image uniquely with Git commit SHA.", "${{ github.sha }}", "Immutable tag"),
            _mg("PKG-03: AUTH", "Log into container registry via CI secret.", "${{ secrets.REGISTRY_TOKEN }}", "Never hardcode token"),
            _mg("PKG-04: PUSH", "Publish tested image to registry.", "docker push", "Ship artifact"),
        ],
        ["docker build", "${{ github.sha }}", "${{ secrets.REGISTRY_TOKEN }}", "docker push", "chmod 777"],
        [
            _sec("Automated Docker Build & Push", "CI builds immutable container images tagged with `${{ github.sha }}` (never only `latest`), authenticates using `${{ secrets.* }}`, and pushes only after tests pass."),
        ],
        [
            _sec("CI me Docker Build", "Tests pass hone ke baad CI pipeline `docker build` karke commit SHA tag lagati hai aur encrypted `${{ secrets }}` se registry me push karti hai."),
        ],
        ["NEVER print or hardcode registry passwords in workflow YAML—use encrypted Repository Secrets!"],
        [_ex("cloudlab-tool ci-check .github/workflows/docker-ci.yml", "Verify Docker CI workflow")],
        "mkdir -p /home/cadet/ci_m5/.github/workflows",
        [
            _lt("Author Docker Build CI Workflow", "Create `/home/cadet/ci_m5/.github/workflows/docker-ci.yml` with `on:`, `jobs:`, `runs-on:`, and a step running `docker build` + `docker push`.", "Validate with: cloudlab-tool ci-check /home/cadet/ci_m5/.github/workflows/docker-ci.yml", "cloudlab-tool ci-check /home/cadet/ci_m5/.github/workflows/docker-ci.yml", "CI_WORKFLOW_VALID"),
            _lt("Include Docker Build Step", "Verify your workflow contains `docker build`.", "Add - run: docker build -t app:${{ github.sha }} .", "grep 'docker build' /home/cadet/ci_m5/.github/workflows/docker-ci.yml 2>/dev/null", "docker build"),
        ],
        [
            _q("Why tag production Docker images with `${{ github.sha }}` instead of only `:latest`?", ["Every release is traceable and rollback-safe", "Shorter command", "Skips Dockerfile", "Free storage"], 0, "Immutability & traceability.", "Commit SHA tags map every running container to exact source code."),
            _q("Where should container registry passwords/tokens be stored for GitHub Actions?", ["Plaintext in YAML", "GitHub Encrypted Secrets", "README.md", "Dockerfile ENV"], 1, "Encrypted secrets.", "Use `${{ secrets.TOKEN }}` so credentials stay encrypted and masked in logs."),
            _q("Should `docker push` run before or after automated tests pass?", ["Before tests", "After tests pass", "Skip tests", "At random"], 1, "Gate bad artifacts.", "Only push artifacts that passed all automated checks."),
        ],
    ),
    _m(
        "cicd-arena", 6, "deploy-automatically",
        "Deploy Automatically", "Continuous Deployment (CD) & Rollbacks",
        "Manual SSH deployments cause human error and downtime. Wire Continuous Deployment (`needs: build`) triggered only on merges to `main`!",
        "Author `/home/cadet/ci_m6/.github/workflows/cd.yml` with separate `test` and `deploy` jobs chained via `needs: test`.",
        "CI/CD ARENA // CONTINUOUS DELIVERY",
        [
            _mg("CD-01: TRIGGER", "Deploy only when main branch updates.", "branches: [main]", "Main gate"),
            _mg("CD-02: ORDER", "Ensure deploy waits for test job to pass.", "needs: test", "Job dependency"),
            _mg("CD-03: ENV", "Target production environment approval.", "environment: production", "CD environment"),
            _mg("CD-04: ROLLBACK", "Re-deploy previous SHA if health check fails.", "Rollback", "Fast recovery"),
        ],
        ["branches: [main]", "needs: test", "environment: production", "Rollback", "docker rm -f"],
        [
            _sec("Continuous Deployment (CD)", "CD chains `deploy` after `build`/`test` using `needs: test`, restricts triggers to `main`, and verifies post-deploy `/health` checks so failed releases roll back cleanly."),
        ],
        [
            _sec("Continuous Deployment", "`needs: test` se deploy tabhi chalta hai jab tests pass hon, aur sirf `main` branch par production deploy hota hai."),
        ],
        ["Use GitHub Environments with required reviewers for sensitive production rollouts."],
        [_ex("cloudlab-tool ci-check .github/workflows/cd.yml", "Verify CD job dependency pipeline")],
        "mkdir -p /home/cadet/ci_m6/.github/workflows",
        [
            _lt("Build Chained CI/CD Workflow", "Create `/home/cadet/ci_m6/.github/workflows/cd.yml` with `test` and `deploy` jobs where `deploy` declares `needs: test`.", "Validate with: cloudlab-tool ci-check /home/cadet/ci_m6/.github/workflows/cd.yml", "cloudlab-tool ci-check /home/cadet/ci_m6/.github/workflows/cd.yml", "CI_WORKFLOW_VALID"),
            _lt("Verify Job Dependency", "Ensure `needs: test` appears in `cd.yml`.", "Include needs: test under deploy job", "grep -E 'needs:[[:space:]]*test' /home/cadet/ci_m6/.github/workflows/cd.yml 2>/dev/null", "test"),
        ],
        [
            _q("How do you ensure the `deploy` job only runs after `test` succeeds?", ["needs: test", "after: test", "wait: test", "depend: test"], 0, "GitHub Actions keyword.", "`needs: test` forces sequential execution and halts if `test` fails."),
            _q("Why restrict production CD triggers to `branches: [main]`?", ["Prevents experimental PR branches from deploying to prod", "Makes YAML shorter", "Disables Git", "Bypasses tests"], 0, "Protect production.", "Only reviewed, merged `main` commits should ship to production."),
            _q("What allows fast recovery if a newly deployed version crashes?", ["Deleting Git", "Rolling back to the previous known-good image SHA", "Turning off monitoring", "chmod 000"], 1, "Immutable SHA tags.", "Re-deploying the prior SHA restores service in seconds."),
        ],
    ),
    _m(
        "cicd-arena", 7, "final-boss-battle",
        "Final Boss Battle", "Complete Automated Deployment Pipeline",
        "FINAL BOSS: Every system in the Universe depends on you! Repair the app test, package a `Dockerfile`, and wire an end-to-end CI/CD GitHub Actions workflow!",
        "Fix `/home/cadet/final_boss/app.py`, pass `unittest`, pass `docker-lint`, and pass `ci-check` on `.github/workflows/pipeline.yml` to become a **DevOps Master**!",
        "CI/CD ARENA // FINAL BOSS",
        [
            _mg("FINAL-01: CODE", "Fix and pass automated unit tests.", "unittest OK", "Green tests"),
            _mg("FINAL-02: IMAGE", "Validate production Dockerfile.", "docker-lint", "Containerized"),
            _mg("FINAL-03: PIPELINE", "Chain test -> build -> deploy jobs.", "needs: test", "Automated CD"),
            _mg("FINAL-04: VICTORY", "Ship clean artifact to production.", "DevOps Master", "Save universe"),
        ],
        ["unittest OK", "docker-lint", "needs: test", "DevOps Master", "Action: *"],
        [
            _sec("Full DevOps Pipeline Mastery", "Code -> Automated Tests -> Immutable Docker Image -> Chained CI/CD Deployment. You now command the entire DevOps lifecycle!"),
        ],
        [
            _sec("DevOps Master Lifecycle", "Code -> Tests -> Docker Build -> Automated Deploy! Aapne poore CloudLab universe ko bacha liya!"),
        ],
        ["Completing the Final Boss Battle earns 150 XP + DevOps Master commendation!"],
        [_ex("python3 -m unittest", "Pass tests"), _ex("cloudlab-tool docker-lint Dockerfile", "Verify image"), _ex("cloudlab-tool ci-check .github/workflows/pipeline.yml", "Verify pipeline")],
        "mkdir -p /home/cadet/final_boss/.github/workflows && printf 'def health():\n    return \"DOWN\"\n' > /home/cadet/final_boss/app.py && printf 'import unittest\nfrom app import health\nclass T(unittest.TestCase):\n    def test_h(self):\n        self.assertEqual(health(), \"OK\")\n' > /home/cadet/final_boss/test_app.py",
        [
            _lt("Pass Automated App Tests", "Fix `health()` in `/home/cadet/final_boss/app.py` to return `\"OK\"` so `python3 -m unittest` passes.", "Run: cd /home/cadet/final_boss && python3 -m unittest", "cd /home/cadet/final_boss && python3 -m unittest 2>&1", "OK"),
            _lt("Create Production Dockerfile", "Create valid `/home/cadet/final_boss/Dockerfile` (`FROM`, `WORKDIR`, `COPY`, `CMD`).", "Run: cloudlab-tool docker-lint /home/cadet/final_boss/Dockerfile", "cloudlab-tool docker-lint /home/cadet/final_boss/Dockerfile", "DOCKERFILE_VALID"),
            _lt("Wire End-to-End CI/CD Pipeline", "Create `/home/cadet/final_boss/.github/workflows/pipeline.yml` with `test` and `deploy` (`needs: test`).", "Run: cloudlab-tool ci-check /home/cadet/final_boss/.github/workflows/pipeline.yml", "cloudlab-tool ci-check /home/cadet/final_boss/.github/workflows/pipeline.yml", "CI_WORKFLOW_VALID"),
        ],
        [
            _q("In a complete CI/CD pipeline, what is the correct stage order?", ["Deploy -> Test -> Code", "Code -> Test -> Build Image -> Deploy", "Build -> Delete -> Test", "Code -> Deploy -> Test"], 1, "Test before building/deploying.", "Test early, build once, deploy verified artifacts."),
            _q("Why run CI/CD inside isolated containers/runners?", ["Reproducible builds independent of developer laptops", "Uses more RAM", "Requires manual SSH", "Avoids Git"], 0, "Clean reproducible environments.", "Eliminates 'works on my machine' bugs."),
            _q("What happens if the `test` job fails in a `needs: test` pipeline?", ["Deploy runs anyway", "Deploy is skipped automatically", "Secrets are deleted", "Repo resets"], 1, "Safety gate.", "Downstream jobs are skipped when upstream `needs:` jobs fail."),
        ],
        is_boss=1,
    ),
]


BREAK_SCENARIOS = [
    (
        "break-linux-service", "Linux Services",
        "Crash & Recover the Grid Daemon",
        "Intentionally break the Linux Grid service by injecting a stale lockfile or bad state, then diagnose logs and restore it.",
        "Create a blocking lockfile at `/home/cadet/break_svc/app.lock` (`touch /home/cadet/break_svc/app.lock`) and run `/home/cadet/break_svc/start.sh` to trigger the outage.",
        "Remove `/home/cadet/break_svc/app.lock` and re-run `/home/cadet/break_svc/start.sh` to restore `ONLINE` state.",
        "mkdir -p /home/cadet/break_svc && printf '#!/bin/sh\nif [ -f /home/cadet/break_svc/app.lock ]; then echo CRASHED > /home/cadet/break_svc/state; echo ERR_LOCKED; exit 1; fi\necho ONLINE > /home/cadet/break_svc/state\necho RESTORED\n' > /home/cadet/break_svc/start.sh && chmod 755 /home/cadet/break_svc/start.sh && echo ONLINE > /home/cadet/break_svc/state",
        "cat /home/cadet/break_svc/state 2>/dev/null", "CRASHED",
        "cat /home/cadet/break_svc/state 2>/dev/null", "ONLINE",
        40, 30,
    ),
    (
        "break-file-perms", "File Permissions",
        "Lockout & Permission Recovery",
        "Simulate a real admin mistake: remove all permissions (`chmod 000`) on `runner.sh`, observe the permission denied failure, then restore `chmod 755`.",
        "Lock out `/home/cadet/break_perm/runner.sh` with `chmod 000 /home/cadet/break_perm/runner.sh`.",
        "Restore execute permissions with `chmod 755 /home/cadet/break_perm/runner.sh` and run it so `ok.flag` says `FIXED`.",
        "mkdir -p /home/cadet/break_perm && printf '#!/bin/sh\necho FIXED > /home/cadet/break_perm/ok.flag\n' > /home/cadet/break_perm/runner.sh && chmod 755 /home/cadet/break_perm/runner.sh",
        "ls -l /home/cadet/break_perm/runner.sh", "----------",
        "cat /home/cadet/break_perm/ok.flag 2>/dev/null", "FIXED",
        40, 30,
    ),
    (
        "break-docker-config", "Docker Containers",
        "Corrupt & Repair a Dockerfile",
        "Break a working Dockerfile by replacing `FROM` with an invalid instruction, verify the linter catches it, then repair it.",
        "Overwrite `/home/cadet/break_docker/Dockerfile` with `BROKEN alpine:3.20` (`echo 'BROKEN alpine:3.20' > /home/cadet/break_docker/Dockerfile`).",
        "Restore a valid `Dockerfile` (`FROM`, `WORKDIR`, `COPY`, `CMD`) and verify `cloudlab-tool docker-lint /home/cadet/break_docker/Dockerfile` passes.",
        "mkdir -p /home/cadet/break_docker && printf 'FROM alpine:3.20\nWORKDIR /app\nCOPY . .\nCMD [\"sh\"]\n' > /home/cadet/break_docker/Dockerfile",
        "cloudlab-tool docker-lint /home/cadet/break_docker/Dockerfile 2>&1 || true", "ERROR",
        "cloudlab-tool docker-lint /home/cadet/break_docker/Dockerfile 2>&1", "DOCKERFILE_VALID",
        45, 35,
    ),
    (
        "break-network-hosts", "Networking",
        "Corrupt & Repair Host Routing",
        "Break local hostname routing in `hosts.conf` so `db.internal` points to `0.0.0.0`, then troubleshoot and restore `127.0.0.1 db.internal`.",
        "Break `/home/cadet/break_net/hosts.conf` by writing `0.0.0.0 db.internal` into it.",
        "Repair `/home/cadet/break_net/hosts.conf` back to `127.0.0.1 db.internal`.",
        "mkdir -p /home/cadet/break_net && printf '127.0.0.1 db.internal\n' > /home/cadet/break_net/hosts.conf",
        "cat /home/cadet/break_net/hosts.conf 2>/dev/null", "0.0.0.0 db.internal",
        "cat /home/cadet/break_net/hosts.conf 2>/dev/null", "127.0.0.1 db.internal",
        40, 30,
    ),
]


TIMED_CHALLENGES = [
    ("tc-find-30", "Linux", "30s Recon: Reveal Dotfiles", "Which command reveals hidden files starting with a dot inside the current directory?", ["ls -l", "ls -la", "pwd -a", "cat ."], 1, "`ls -la` lists all entries including hidden `.` files.", 30, 30, 25),
    ("tc-chmod-30", "Linux", "Fix Broken Permissions Fast", "A deploy script throws `Permission denied` when run with `./deploy.sh`. Which command fixes it?", ["chmod 644 deploy.sh", "chmod 755 deploy.sh", "rm deploy.sh", "pwd deploy.sh"], 1, "`chmod 755` sets execute (`x`) permission for owner, group, and others.", 30, 30, 25),
    ("tc-docker-30", "Docker", "Spot the Stopped Container", "A container crashed 2 minutes ago and disappeared from `docker ps`. Which command finds it?", ["docker images", "docker ps -a", "docker stop", "docker build"], 1, "`docker ps -a` shows exited containers.", 30, 30, 25),
    ("tc-tf-30", "Terraform", "Catch Bad Terraform Config", "Which HCL block in `main.tf` is invalid?", ['provider "aws" {}', 'resorce "aws_vpc" "v" {}', 'variable "cidr" {}', 'output "id" { value = "1" }'], 1, "`resorce` is a typo—the keyword is `resource`.", 30, 35, 30),
    ("tc-cicd-30", "CI/CD", "Repair Broken GitHub Actions Key", "Your CI workflow fails to parse. Which key is wrong?", ["on: [push]", "runs-on: ubuntu-latest", "run_on: ubuntu-latest", "steps:"], 2, "The valid key is `runs-on:` with a hyphen, not `run_on:`.", 30, 35, 30),
]
