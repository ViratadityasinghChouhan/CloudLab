// CloudLab xterm.js Isolated Docker Lab Controller

window.initLabTerminal = function (missionId, onLabVerified) {
  const termHost = document.getElementById("xterm-container");
  if (!termHost || termHost.dataset.initialized === "1") return;
  termHost.dataset.initialized = "1";

  const statusBadge = document.getElementById("lab-conn-status");
  const startBtn = document.getElementById("btn-start-lab");
  const resetBtn = document.getElementById("btn-reset-lab");
  const verifyBtn = document.getElementById("btn-verify-lab");
  const cmdInput = document.getElementById("lab-cmd-input");
  const cmdRunBtn = document.getElementById("btn-run-cmd");

  if (typeof Terminal === "undefined") {
    termHost.innerHTML = `<div style="color:#fca5a5;padding:1rem;">xterm.js failed to load from CDN. Use the command bar below or check internet connectivity.</div>`;
  }

  const term = typeof Terminal !== "undefined" ? new Terminal({
    cursorBlink: true,
    fontFamily: "'JetBrains Mono', monospace",
    fontSize: 13.5,
    rows: 17,
    theme: {
      background: "#02040a",
      foreground: "#e6f1ff",
      cursor: "#00d4ff",
      selectionBackground: "rgba(0, 212, 255, 0.3)",
      cyan: "#00d4ff",
      green: "#10b981",
      yellow: "#ff7a00",
      red: "#ef4444",
    },
  }) : null;

  if (term) {
    term.open(termHost);
    termHost.addEventListener("click", () => term.focus());
  }

  let sessionToken = null;
  let cwd = "/home/cadet";
  let inputBuffer = "";
  let history = [];
  let histIdx = -1;
  let busy = false;

  function writeLine(text) {
    if (term) term.writeln(text);
  }

  function promptText() {
    return `\r\n\x1b[36mcadet@linux-city\x1b[0m:\x1b[33m${cwd}\x1b[0m$ `;
  }

  function writePrompt() {
    if (term) term.write(promptText());
  }

  function updateTaskUI(tasks) {
    if (!Array.isArray(tasks)) return;
    tasks.forEach((t) => {
      const el = document.getElementById(`lab-task-badge-${t.id}`);
      if (el) {
        el.textContent = t.passed ? "VERIFIED" : "PENDING";
        el.className = `tag ${t.passed ? "tag-green" : "tag-orange"}`;
      }
    });
  }

  async function launchLab(endpoint) {
    if (busy) return;
    busy = true;
    statusBadge.textContent = "PROVISIONING CONTAINER...";
    statusBadge.className = "tag tag-orange";
    writeLine("\x1b[36m[CloudLab]\x1b[0m Launching isolated Docker container (--network=none, non-root cadet)...");

    try {
      const data = await window.CloudLab.postJSON(endpoint, { mission_id: missionId });
      sessionToken = data.session_token;
      cwd = "/home/cadet";
      statusBadge.textContent = `ACTIVE (${data.container_name})`;
      statusBadge.className = "tag tag-green";
      verifyBtn.disabled = false;
      resetBtn.disabled = false;
      if (cmdInput) cmdInput.disabled = false;
      if (cmdRunBtn) cmdRunBtn.disabled = false;
      writeLine(`\x1b[32m[READY]\x1b[0m Connected to container ${data.container_name}`);
      writeLine("Type Linux commands directly here OR in the command bar below (e.g. \x1b[36mwhoami\x1b[0m, \x1b[36mpwd\x1b[0m, \x1b[36mls -la\x1b[0m).");
      writePrompt();
      if (term) term.focus();
    } catch (err) {
      statusBadge.textContent = "CONTAINER OFFLINE";
      statusBadge.className = "tag tag-locked";
      writeLine(`\r\n\x1b[31m[ERROR]\x1b[0m ${err.message}`);
      window.CloudLab.toast(err.message, "error");
    } finally {
      busy = false;
    }
  }

  async function executeCommand(cmd, echoCmd = false) {
    if (!sessionToken) {
      window.CloudLab.toast("Click 'Launch Lab Container' first.", "orange");
      return;
    }
    busy = true;
    if (echoCmd && term) {
      term.write(cmd);
    }
    try {
      const res = await window.CloudLab.postJSON("/api/lab/exec", {
        mission_id: missionId,
        session_token: sessionToken,
        command: cmd,
        cwd,
      });
      if (res.cwd) cwd = res.cwd;
      if (res.stdout) {
        res.stdout.split("\n").forEach((line) => writeLine(`\r\n${line}`));
      }
      if (res.stderr) {
        res.stderr.split("\n").forEach((line) => writeLine(`\r\n\x1b[31m${line}\x1b[0m`));
      }
    } catch (err) {
      writeLine(`\r\n\x1b[31m[EXEC ERROR]\x1b[0m ${err.message}`);
    } finally {
      busy = false;
      writePrompt();
    }
  }

  if (term) {
    term.onData((data) => {
      if (busy) return;
      if (!sessionToken) {
        window.CloudLab.toast("Launching container first — wait 1 second or click 'Launch Lab Container'.", "orange");
        return;
      }
      if (data === "\r") {
        const cmd = inputBuffer.trim();
        inputBuffer = "";
        if (cmd) {
          history.unshift(cmd);
          histIdx = -1;
          if (cmd === "clear") {
            term.clear();
            writePrompt();
            return;
          }
          executeCommand(cmd);
        } else {
          writePrompt();
        }
      } else if (data === "\u007F") {
        if (inputBuffer.length > 0) {
          inputBuffer = inputBuffer.slice(0, -1);
          term.write("\b \b");
        }
      } else if (data === "\u001b[A") {
        if (history.length > 0 && histIdx < history.length - 1) {
          histIdx += 1;
          while (inputBuffer.length > 0) {
            term.write("\b \b");
            inputBuffer = inputBuffer.slice(0, -1);
          }
          inputBuffer = history[histIdx];
          term.write(inputBuffer);
        }
      } else if (data === "\u001b[B") {
        while (inputBuffer.length > 0) {
          term.write("\b \b");
          inputBuffer = inputBuffer.slice(0, -1);
        }
        if (histIdx > 0) {
          histIdx -= 1;
          inputBuffer = history[histIdx];
          term.write(inputBuffer);
        } else {
          histIdx = -1;
        }
      } else {
        // Handle typed chars and pasted strings safely
        const clean = data.replace(/[\r\n]+/g, "");
        if (clean.length > 0) {
          inputBuffer += clean;
          term.write(clean);
        }
      }
    });
  }

  function runFromInputBar() {
    if (!cmdInput || busy) return;
    const cmd = cmdInput.value.trim();
    if (!cmd) return;
    cmdInput.value = "";
    if (cmd === "clear") {
      if (term) term.clear();
      writePrompt();
      return;
    }
    history.unshift(cmd);
    executeCommand(cmd, true);
  }

  if (cmdRunBtn) cmdRunBtn.addEventListener("click", runFromInputBar);
  if (cmdInput) {
    cmdInput.addEventListener("keydown", (e) => {
      if (e.key === "Enter") {
        e.preventDefault();
        runFromInputBar();
      }
    });
  }

  startBtn.addEventListener("click", () => launchLab("/api/lab/start"));
  resetBtn.addEventListener("click", () => launchLab("/api/lab/reset"));

  verifyBtn.addEventListener("click", async () => {
    if (!sessionToken) return;
    verifyBtn.disabled = true;
    try {
      const res = await window.CloudLab.postJSON("/api/lab/verify", {
        mission_id: missionId,
        session_token: sessionToken,
      });
      updateTaskUI(res.tasks);
      window.CloudLab.updateHud(res.player);
      if (res.all_passed) {
        if (window.CloudSound) window.CloudSound.success();
        window.CloudLab.toast("All lab objectives verified! +50 XP & +40 Coins!", "success");
        window.CloudLab.showAchievementToasts(res.unlocked_achievements);
        if (onLabVerified) onLabVerified(res);
      } else {
        if (window.CloudSound) window.CloudSound.error();
        window.CloudLab.toast("Some tasks are still pending. Check hints and try again!", "orange");
      }
    } catch (err) {
      window.CloudLab.toast(err.message, "error");
    } finally {
      verifyBtn.disabled = false;
    }
  });

  // Auto-launch isolated container as soon as Practical Lab tab opens
  launchLab("/api/lab/start");
};
