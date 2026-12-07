// CloudLab Global UI & API Helpers

window.CloudLab = {
  async postJSON(url, payload = {}) {
    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json().catch(() => ({ ok: false, error: "Invalid server response" }));
    if (!res.ok) {
      throw new Error(data.error || `Request failed (${res.status})`);
    }
    return data;
  },

  toast(message, type = "info") {
    let container = document.getElementById("toast-container");
    if (!container) {
      container = document.createElement("div");
      container.id = "toast-container";
      document.body.appendChild(container);
    }
    const el = document.createElement("div");
    el.className = `toast ${type}`;
    el.textContent = message;
    container.appendChild(el);
    if (window.gsap) {
      gsap.fromTo(el, { y: 20, opacity: 0 }, { y: 0, opacity: 1, duration: 0.3 });
    }
    setTimeout(() => {
      if (window.gsap) {
        gsap.to(el, { y: 12, opacity: 0, duration: 0.25, onComplete: () => el.remove() });
      } else {
        el.remove();
      }
    }, 4000);
  },

  updateHud(player) {
    if (!player) return;
    const xpEl = document.getElementById("hud-xp");
    const coinsEl = document.getElementById("hud-coins");
    const lvlEl = document.getElementById("hud-level");
    if (xpEl) xpEl.textContent = `${player.xp} XP`;
    if (coinsEl) coinsEl.textContent = `${player.coins}`;
    if (lvlEl) lvlEl.textContent = `LVL ${player.level} · ${player.rank_title}`;
  },

  showAchievementToasts(achievements) {
    if (!Array.isArray(achievements)) return;
    achievements.forEach((a) => {
      this.toast(`Achievement Unlocked: ${a.name} (+${a.xp_bonus} XP, +${a.coin_bonus} Coins)`, "orange");
    });
  },
};

document.addEventListener("DOMContentLoaded", () => {
  if (window.gsap) {
    gsap.from(".holo-card", {
      y: 16,
      opacity: 0,
      duration: 0.45,
      stagger: 0.06,
      ease: "power2.out",
      clearProps: "transform",
    });
  }
});
