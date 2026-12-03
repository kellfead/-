/* ==========================================================================
   Boykisser: Neon Pawsino - Procedural Web Audio Engine
   Zero external assets, 100% synthwave & kawaii arcade audio
   ========================================================================== */

class SoundEngine {
  constructor() {
    this.ctx = null;
    this.enabled = true;
    this.bgmGain = null;
    this.sfxGain = null;
    this.bgmPlaying = false;
    this.bgmInterval = null;
    this.step = 0;
  }

  init() {
    if (this.ctx) return;
    const AudioCtx = window.AudioContext || window.webkitAudioContext;
    if (!AudioCtx) return;
    this.ctx = new AudioCtx();

    // Master SFX Gain
    this.sfxGain = this.ctx.createGain();
    this.sfxGain.gain.setValueAtTime(0.35, this.ctx.currentTime);
    this.sfxGain.connect(this.ctx.destination);

    // Master BGM Gain
    this.bgmGain = this.ctx.createGain();
    this.bgmGain.gain.setValueAtTime(0.18, this.ctx.currentTime);
    this.bgmGain.connect(this.ctx.destination);

    this.startBGM();
  }

  toggle() {
    this.enabled = !this.enabled;
    if (this.ctx) {
      if (this.enabled) {
        this.ctx.resume();
        this.sfxGain.gain.setValueAtTime(0.35, this.ctx.currentTime);
        this.bgmGain.gain.setValueAtTime(0.18, this.ctx.currentTime);
      } else {
        this.sfxGain.gain.setValueAtTime(0, this.ctx.currentTime);
        this.bgmGain.gain.setValueAtTime(0, this.ctx.currentTime);
      }
    }
    return this.enabled;
  }

  // --- Procedural Kawaii Synthwave BGM ---
  startBGM() {
    if (this.bgmPlaying || !this.ctx) return;
    this.bgmPlaying = true;

    // Chords progression: Am - F - C - G
    const bassline = [
      220, 220, 220, 220,  // A3
      174.6, 174.6, 174.6, 174.6, // F3
      130.8, 130.8, 130.8, 130.8, // C3
      196.0, 196.0, 196.0, 196.0  // G3
    ];

    const arps = [
      440, 523.25, 659.25, 880,
      349.23, 440, 523.25, 698.46,
      261.63, 329.63, 392.0, 523.25,
      392.0, 493.88, 587.33, 783.99
    ];

    this.bgmInterval = setInterval(() => {
      if (!this.enabled || !this.ctx || this.ctx.state !== 'running') return;
      
      const now = this.ctx.currentTime;
      const bIdx = Math.floor(this.step / 4) % bassline.length;
      const aIdx = this.step % arps.length;

      // Bass synth (warm saw)
      if (this.step % 2 === 0) {
        const bassOsc = this.ctx.createOscillator();
        const bassFilter = this.ctx.createBiquadFilter();
        const bassEnv = this.ctx.createGain();

        bassOsc.type = 'sawtooth';
        bassOsc.frequency.setValueAtTime(bassline[bIdx] / 2, now);

        bassFilter.type = 'lowpass';
        bassFilter.frequency.setValueAtTime(380, now);

        bassEnv.gain.setValueAtTime(0.12, now);
        bassEnv.gain.exponentialRampToValueAtTime(0.001, now + 0.35);

        bassOsc.connect(bassFilter);
        bassFilter.connect(bassEnv);
        bassEnv.connect(this.bgmGain);

        bassOsc.start(now);
        bassOsc.stop(now + 0.35);
      }

      // Arpeggio synth (bright cute square)
      const arpOsc = this.ctx.createOscillator();
      const arpEnv = this.ctx.createGain();

      arpOsc.type = 'sine';
      arpOsc.frequency.setValueAtTime(arps[aIdx], now);

      arpEnv.gain.setValueAtTime(0.045, now);
      arpEnv.gain.exponentialRampToValueAtTime(0.001, now + 0.22);

      arpOsc.connect(arpEnv);
      arpEnv.connect(this.bgmGain);

      arpOsc.start(now);
      arpOsc.stop(now + 0.22);

      this.step = (this.step + 1) % 64;
    }, 220); // 136 BPM feel
  }

  // --- Sound Effects ---

  // Button click / pet boop
  playBoop() {
    if (!this.enabled || !this.ctx) return;
    const now = this.ctx.currentTime;
    const osc = this.ctx.createOscillator();
    const gain = this.ctx.createGain();

    osc.type = 'sine';
    osc.frequency.setValueAtTime(587.33, now); // D5
    osc.frequency.exponentialRampToValueAtTime(880, now + 0.08); // A5

    gain.gain.setValueAtTime(0.3, now);
    gain.gain.exponentialRampToValueAtTime(0.01, now + 0.12);

    osc.connect(gain);
    gain.connect(this.sfxGain);

    osc.start(now);
    osc.stop(now + 0.12);
  }

  // Reel spinning click
  playTick() {
    if (!this.enabled || !this.ctx) return;
    const now = this.ctx.currentTime;
    const osc = this.ctx.createOscillator();
    const gain = this.ctx.createGain();

    osc.type = 'triangle';
    osc.frequency.setValueAtTime(350 + Math.random() * 80, now);

    gain.gain.setValueAtTime(0.12, now);
    gain.gain.exponentialRampToValueAtTime(0.001, now + 0.04);

    osc.connect(gain);
    gain.connect(this.sfxGain);

    osc.start(now);
    osc.stop(now + 0.04);
  }

  // Reel stop thud/ding
  playReelStop(idx = 0) {
    if (!this.enabled || !this.ctx) return;
    const now = this.ctx.currentTime;
    const notes = [440, 554.37, 659.25]; // A4, C#5, E5
    const osc = this.ctx.createOscillator();
    const gain = this.ctx.createGain();

    osc.type = 'sine';
    osc.frequency.setValueAtTime(notes[idx % notes.length], now);

    gain.gain.setValueAtTime(0.35, now);
    gain.gain.exponentialRampToValueAtTime(0.001, now + 0.18);

    osc.connect(gain);
    gain.connect(this.sfxGain);

    osc.start(now);
    osc.stop(now + 0.18);
  }

  // Plinko peg bounce
  playPegBounce(yPos = 0) {
    if (!this.enabled || !this.ctx) return;
    const now = this.ctx.currentTime;
    const osc = this.ctx.createOscillator();
    const gain = this.ctx.createGain();

    // Pitch rises as ball goes down
    const freq = 400 + (yPos * 1.2) + Math.random() * 40;
    osc.type = 'sine';
    osc.frequency.setValueAtTime(freq, now);

    gain.gain.setValueAtTime(0.2, now);
    gain.gain.exponentialRampToValueAtTime(0.001, now + 0.08);

    osc.connect(gain);
    gain.connect(this.sfxGain);

    osc.start(now);
    osc.stop(now + 0.08);
  }

  // Win Chime
  playWin() {
    if (!this.enabled || !this.ctx) return;
    const notes = [523.25, 659.25, 783.99, 1046.5]; // C5, E5, G5, C6
    notes.forEach((freq, i) => {
      setTimeout(() => {
        if (!this.ctx) return;
        const now = this.ctx.currentTime;
        const osc = this.ctx.createOscillator();
        const gain = this.ctx.createGain();

        osc.type = 'triangle';
        osc.frequency.setValueAtTime(freq, now);

        gain.gain.setValueAtTime(0.28, now);
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.35);

        osc.connect(gain);
        gain.connect(this.sfxGain);

        osc.start(now);
        osc.stop(now + 0.35);
      }, i * 90);
    });
  }

  // Mega Jackpot Fanfare
  playJackpot() {
    if (!this.enabled || !this.ctx) return;
    const melody = [
      { f: 523.25, d: 120 },
      { f: 659.25, d: 120 },
      { f: 783.99, d: 120 },
      { f: 1046.5, d: 250 },
      { f: 880.0, d: 120 },
      { f: 1046.5, d: 450 }
    ];

    let offset = 0;
    melody.forEach((note) => {
      setTimeout(() => {
        if (!this.ctx) return;
        const now = this.ctx.currentTime;
        const osc = this.ctx.createOscillator();
        const osc2 = this.ctx.createOscillator();
        const gain = this.ctx.createGain();

        osc.type = 'sawtooth';
        osc2.type = 'square';
        osc.frequency.setValueAtTime(note.f, now);
        osc2.frequency.setValueAtTime(note.f * 1.005, now);

        gain.gain.setValueAtTime(0.25, now);
        gain.gain.exponentialRampToValueAtTime(0.001, now + (note.d / 1000));

        osc.connect(gain);
        osc2.connect(gain);
        gain.connect(this.sfxGain);

        osc.start(now);
        osc2.start(now);
        osc.stop(now + (note.d / 1000));
        osc2.stop(now + (note.d / 1000));
      }, offset);
      offset += note.d;
    });
  }

  // Scratch sound effect (light noise burst)
  playScratch() {
    if (!this.enabled || !this.ctx) return;
    const now = this.ctx.currentTime;
    const bufferSize = this.ctx.sampleRate * 0.05;
    const buffer = this.ctx.createBuffer(1, bufferSize, this.ctx.sampleRate);
    const data = buffer.getChannelData(0);
    for (let i = 0; i < bufferSize; i++) {
      data[i] = Math.random() * 2 - 1;
    }

    const noise = this.ctx.createBufferSource();
    noise.buffer = buffer;

    const filter = this.ctx.createBiquadFilter();
    filter.type = 'bandpass';
    filter.frequency.setValueAtTime(2500, now);
    filter.Q.setValueAtTime(1.5, now);

    const gain = this.ctx.createGain();
    gain.gain.setValueAtTime(0.12, now);
    gain.gain.linearRampToValueAtTime(0.001, now + 0.05);

    noise.connect(filter);
    filter.connect(gain);
    gain.connect(this.sfxGain);

    noise.start(now);
  }

  // Gacha capsule pop
  playCapsulePop() {
    if (!this.enabled || !this.ctx) return;
    const now = this.ctx.currentTime;
    const osc = this.ctx.createOscillator();
    const gain = this.ctx.createGain();

    osc.type = 'sine';
    osc.frequency.setValueAtTime(220, now);
    osc.frequency.exponentialRampToValueAtTime(880, now + 0.15);

    gain.gain.setValueAtTime(0.4, now);
    gain.gain.exponentialRampToValueAtTime(0.001, now + 0.2);

    osc.connect(gain);
    gain.connect(this.sfxGain);

    osc.start(now);
    osc.stop(now + 0.2);
  }
}

window.soundEngine = new SoundEngine();
