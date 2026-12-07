// Universal Phaser 3 Mission Mini-Game Engine (data-driven for all 42 missions)

window.initMissionMiniGame = function (missionId, config, alreadyDone, onCompleteCallback) {
  const mount = document.getElementById("phaser-minigame");
  if (!mount) return;
  if (mount.dataset.initialized === "1") return;
  mount.dataset.initialized = "1";

  if (typeof Phaser === "undefined") {
    mount.innerHTML = `<div class="holo-card">Phaser.js failed to load from CDN. Check internet connectivity and reload.</div>`;
    return;
  }

  const HEADER = config.header || "CLOUDLAB // COMMAND ROUTER";
  const TASKS = Array.isArray(config.tasks) && config.tasks.length === 4 ? config.tasks : [
    { node: "NODE-01", prompt: "Verify current directory.", answer: "pwd", clue: "Print Working Directory" },
    { node: "NODE-02", prompt: "List hidden files.", answer: "ls -la", clue: "List all" },
    { node: "NODE-03", prompt: "Enter sector7.", answer: "cd sector7", clue: "Change Directory" },
    { node: "NODE-04", prompt: "Read distress.log.", answer: "cat distress.log", clue: "Print file" },
  ];
  const COMMAND_POOL = Array.isArray(config.pool) && config.pool.length > 0
    ? config.pool
    : ["pwd", "ls -la", "cd sector7", "cat distress.log", "whoami"];

  let currentIdx = 0;
  let score = 0;
  let completed = alreadyDone;

  class RouterScene extends Phaser.Scene {
    constructor() {
      super("RouterScene");
    }

    create() {
      const w = 760;
      const h = 420;

      const g = this.add.graphics();
      g.lineStyle(1, 0x00d4ff, 0.12);
      for (let x = 0; x <= w; x += 38) g.lineBetween(x, 0, x, h);
      for (let y = 0; y <= h; y += 38) g.lineBetween(0, y, w, y);

      this.add.text(22, 16, HEADER, {
        fontFamily: "Orbitron, sans-serif",
        fontSize: "14px",
        color: "#00d4ff",
        fontStyle: "bold",
      });

      this.scoreText = this.add.text(625, 16, `SCORE: ${score}`, {
        fontFamily: "JetBrains Mono, monospace",
        fontSize: "14px",
        color: "#ff7a00",
        fontStyle: "bold",
      });

      this.nodes = [];
      const startX = 115;
      const gap = 175;
      for (let i = 0; i < 4; i++) {
        const nx = startX + i * gap;
        const ny = 115;

        if (i < 3) {
          g.lineStyle(2, 0x1e3a5f, 0.9);
          g.lineBetween(nx + 40, ny, nx + gap - 40, ny);
        }

        const circle = this.add.circle(nx, ny, 38, 0x0d1530).setStrokeStyle(3, i === 0 ? 0xff7a00 : 0xef4444);
        this.add.text(nx, ny - 6, `N-0${i + 1}`, {
          fontFamily: "Orbitron, sans-serif",
          fontSize: "13px",
          color: "#ffffff",
          fontStyle: "bold",
        }).setOrigin(0.5);
        const status = this.add.text(nx, ny + 14, alreadyDone ? "ONLINE" : "OFFLINE", {
          fontFamily: "JetBrains Mono, monospace",
          fontSize: "10px",
          color: alreadyDone ? "#10b981" : "#fca5a5",
        }).setOrigin(0.5);

        if (alreadyDone) circle.setStrokeStyle(3, 0x10b981);
        this.nodes.push({ circle, status, x: nx, y: ny });
      }

      this.add.rectangle(380, 215, 716, 78, 0x081024, 0.95).setStrokeStyle(1.5, 0x00d4ff);
      this.promptTitle = this.add.text(38, 188, "", {
        fontFamily: "Orbitron, sans-serif",
        fontSize: "12px",
        color: "#ffab5e",
      });
      this.promptBody = this.add.text(38, 208, "", {
        fontFamily: "Inter, sans-serif",
        fontSize: "14.5px",
        color: "#e6f1ff",
        wordWrap: { width: 684 },
      });
      this.feedbackText = this.add.text(38, 234, "", {
        fontFamily: "JetBrains Mono, monospace",
        fontSize: "11.5px",
        color: "#7ae9ff",
      });

      const count = COMMAND_POOL.length;
      const btnW = Math.min(138, Math.floor(700 / count) - 8);
      const totalSpan = count * (btnW + 10) - 10;
      const btnStartX = (w - totalSpan) / 2 + btnW / 2;

      COMMAND_POOL.forEach((cmd, idx) => {
        const bx = btnStartX + idx * (btnW + 10);
        const by = 335;
        const rect = this.add.rectangle(bx, by, btnW, 54, 0x0d1b3e)
          .setStrokeStyle(2, 0x00d4ff)
          .setInteractive({ useHandCursor: true });
        this.add.text(bx, by, cmd, {
          fontFamily: "JetBrains Mono, monospace",
          fontSize: "11px",
          color: "#ffffff",
          fontStyle: "bold",
          align: "center",
          wordWrap: { width: btnW - 10 },
        }).setOrigin(0.5);

        rect.on("pointerover", () => rect.setFillStyle(0x163068));
        rect.on("pointerout", () => rect.setFillStyle(0x0d1b3e));
        rect.on("pointerdown", () => this.handleChoice(cmd, bx, by));
      });

      this.pulse = this.add.circle(115, 115, 6, 0x00d4ff).setAlpha(0);

      if (alreadyDone) {
        this.promptTitle.setText("STATUS: ROUTER STABILIZED");
        this.promptBody.setText("All 4 nodes are online. Proceed to Learning Room or Practical Lab.");
        this.feedbackText.setText("Mini-game XP already awarded (+20 XP).");
      } else {
        this.renderTask();
      }
    }

    renderTask() {
      const task = TASKS[currentIdx];
      this.promptTitle.setText(`${task.node} (${currentIdx + 1}/4)`);
      this.promptBody.setText(task.prompt);
      this.feedbackText.setText("Select the matching command/concept below to stabilize this node...");
    }

    async handleChoice(cmd, bx, by) {
      if (completed) return;
      const task = TASKS[currentIdx];
      const node = this.nodes[currentIdx];

      if (cmd === task.answer) {
        if (window.CloudSound) window.CloudSound.success();
        score += 35;
        this.scoreText.setText(`SCORE: ${score}`);

        this.pulse.setPosition(bx, by).setAlpha(1).setFillStyle(0x10b981);
        this.tweens.add({
          targets: this.pulse,
          x: node.x,
          y: node.y,
          duration: 260,
          onComplete: () => this.pulse.setAlpha(0),
        });

        node.circle.setStrokeStyle(3, 0x10b981);
        node.status.setText("ONLINE").setColor("#10b981");
        this.feedbackText.setText(`SUCCESS: '${cmd}' restored ${task.node}!`).setColor("#6ee7b7");

        currentIdx += 1;
        if (currentIdx >= TASKS.length) {
          completed = true;
          this.promptTitle.setText("ALL 4 NODES RESTORED!");
          this.promptBody.setText("Sector stabilized. Recording telemetry to CloudLab HQ...");
          try {
            const data = await window.CloudLab.postJSON(`/api/mission/${missionId}/minigame/complete`, {
              score,
              nodes_repaired: 4,
            });
            window.CloudLab.updateHud(data.player);
            if (data.reward) {
              window.CloudLab.toast("Mini-Game Cleared! +20 XP & +15 Coins awarded.", "success");
            }
            window.CloudLab.showAchievementToasts(data.unlocked_achievements);
            if (onCompleteCallback) onCompleteCallback(data);
          } catch (err) {
            window.CloudLab.toast(err.message, "error");
          }
        } else {
          this.nodes[currentIdx].circle.setStrokeStyle(3, 0xff7a00);
          this.time.delayedCall(500, () => this.renderTask());
        }
      } else {
        if (window.CloudSound) window.CloudSound.error();
        score = Math.max(0, score - 5);
        this.scoreText.setText(`SCORE: ${score}`);
        this.tweens.add({
          targets: node.circle,
          x: node.x + 6,
          duration: 50,
          yoyo: true,
          repeat: 3,
        });
        this.feedbackText.setText(`MISMATCH ('${cmd}'). Clue: ${task.clue}`).setColor("#fca5a5");
      }
    }
  }

  new Phaser.Game({
    type: Phaser.AUTO,
    parent: "phaser-minigame",
    width: 760,
    height: 420,
    backgroundColor: "#040816",
    scale: {
      mode: Phaser.Scale.FIT,
      autoCenter: Phaser.Scale.CENTER_BOTH,
    },
    scene: [RouterScene],
  });
};
