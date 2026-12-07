// CloudLab Sci-Fi Web Audio Synthesizer (zero external asset files required)

window.CloudSound = {
  muted: localStorage.getItem("cloudlab_muted") === "1",
  ctx: null,

  _getCtx() {
    if (this.muted) return null;
    if (!this.ctx) {
      const AC = window.AudioContext || window.webkitAudioContext;
      if (AC) this.ctx = new AC();
    }
    if (this.ctx && this.ctx.state === "suspended") {
      this.ctx.resume().catch(() => {});
    }
    return this.ctx;
  },

  tone(freq, duration = 0.09, type = "sine", gainVal = 0.06) {
    const ctx = this._getCtx();
    if (!ctx) return;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(freq, ctx.currentTime);
    gain.gain.setValueAtTime(gainVal, ctx.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + duration);
    osc.connect(gain);
    gain.connect(ctx.destination);
    osc.start();
    osc.stop(ctx.currentTime + duration);
  },

  click() { this.tone(520, 0.05, "triangle", 0.04); },
  success() {
    this.tone(523, 0.09, "sine", 0.06);
    setTimeout(() => this.tone(659, 0.1, "sine", 0.06), 70);
    setTimeout(() => this.tone(784, 0.14, "sine", 0.06), 140);
  },
  error() {
    this.tone(210, 0.12, "sawtooth", 0.05);
    setTimeout(() => this.tone(160, 0.16, "sawtooth", 0.05), 110);
  },
  toggleMute() {
    this.muted = !this.muted;
    localStorage.setItem("cloudlab_muted", this.muted ? "1" : "0");
    const btn = document.getElementById("btn-sound-toggle");
    if (btn) btn.textContent = this.muted ? "🔇" : "🔊";
  },
};

document.addEventListener("DOMContentLoaded", () => {
  const btn = document.getElementById("btn-sound-toggle");
  if (btn) btn.textContent = window.CloudSound.muted ? "🔇" : "🔊";
});
