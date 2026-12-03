/* ==========================================================================
  Boykisser: Neon Pawsino - Neon Plinko / Pachinko Controller
  2D physics canvas simulation with peg bouncing and multipliers
   ========================================================================== */

class PlinkoGame {
  constructor() {
    this.canvas = document.getElementById("plinkoCanvas");
    if (!this.canvas) return;
    this.ctx = this.canvas.getContext("2d");

    this.width = this.canvas.width;
    this.height = this.canvas.height;

    this.ballCost = 20;
    this.balls = [];
    this.pegs = [];
    this.buckets = [];
    this.particles = [];
    this.history = [];

    this.gravity = 0.22;
    this.friction = 0.99;
    this.ballRadius = 9;

    this.initBoard();
    this.initControls();
    this.animate = this.animate.bind(this);
    requestAnimationFrame(this.animate);
  }

  initBoard() {
    this.pegs = [];
    const rows = 9;
    const startY = 70;
    const rowSpacing = 44;
    const pegRadius = 4.5;

    // Triangular peg layout
    for (let r = 0; r < rows; r++) {
      const count = r + 3;
      const y = startY + r * rowSpacing;
      const totalWidth = (count - 1) * 38;
      const startX = (this.width - totalWidth) / 2;

      for (let c = 0; c < count; c++) {
        const x = startX + c * 38;
        this.pegs.push({
          x,
          y,
          r: pegRadius,
          hitTime: 0,
        });
      }
    }

    // Bottom Buckets (Multipliers)
    // Layout: [x10, x3, x1.5, x0.5, x0.2, x0.5, x1.5, x3, x10]
    const multipliers = [10, 3, 1.5, 0.5, 0.2, 0.5, 1.5, 3, 10];
    const bucketY = this.height - 45;
    const bucketH = 40;
    const bucketCount = multipliers.length;
    const bucketW = (this.width - 20) / bucketCount;

    this.buckets = multipliers.map((mult, i) => {
      return {
        x: 10 + i * bucketW,
        y: bucketY,
        w: bucketW,
        h: bucketH,
        mult,
        pulse: 0,
        color:
          mult >= 10
            ? "#ff2a85"
            : mult >= 3
              ? "#bd93f9"
              : mult >= 1
                ? "#00f0ff"
                : "#4a2139",
      };
    });
  }

  initControls() {
    // Bet selector buttons
    const betBtns = document.querySelectorAll(".plinko-bet-btn");
    betBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        this.ballCost = parseInt(btn.dataset.cost, 10);
        betBtns.forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        if (window.soundEngine) window.soundEngine.playBoop();
      });
    });

    // Drop single ball
    const btnDrop = document.getElementById("btnDropBall");
    if (btnDrop) {
      btnDrop.addEventListener("click", () => {
        this.dropBall();
      });
    }

    // Multi drop (x5)
    const btnMulti = document.getElementById("btnMultiDrop");
    if (btnMulti) {
      btnMulti.addEventListener("click", () => {
        this.multiDrop(5);
      });
    }

    // Click canvas to drop at specific horizontal spot
    this.canvas.addEventListener("click", (e) => {
      const rect = this.canvas.getBoundingClientRect();
      const clickX = (e.clientX - rect.left) * (this.width / rect.width);
      this.dropBall(clickX);
    });
  }

  dropBall(customX = null) {
    if (window.gameState.balance < this.ballCost) {
      window.gameState.showMascotMessage(
        "Не хватает лапко-коинов для броска шарика, семпай! Погладь меня сверху! :3",
        "pout",
      );
      return;
    }

    window.gameState.modifyBalance(-this.ballCost);
    if (window.soundEngine) window.soundEngine.playBoop();

    const spawnX =
      customX !== null
        ? Math.max(80, Math.min(this.width - 80, customX))
        : this.width / 2 + (Math.random() - 0.5) * 40;

    this.balls.push({
      x: spawnX,
      y: 25,
      vx: (Math.random() - 0.5) * 1.5,
      vy: Math.random() * 0.5 + 1,
      r: this.ballRadius,
      cost: this.ballCost,
      color: "#ff2a85",
      trail: [],
    });

    window.gameState.setMascotMood("wink");
  }

  multiDrop(count = 5) {
    const totalCost = this.ballCost * count;
    if (window.gameState.balance < totalCost) {
      window.gameState.showMascotMessage(
        "Нужно больше лапко-коинов для мяу-залпа! 🐾",
        "pout",
      );
      return;
    }

    for (let i = 0; i < count; i++) {
      setTimeout(() => {
        this.dropBall();
      }, i * 160);
    }
  }

  animate() {
    this.update();
    this.draw();
    requestAnimationFrame(this.animate);
  }

  update() {
    const now = performance.now();

    // Update Balls
    for (let i = this.balls.length - 1; i >= 0; i--) {
      const b = this.balls[i];

      // Trail
      b.trail.push({ x: b.x, y: b.y, alpha: 0.7 });
      if (b.trail.length > 8) b.trail.shift();

      // Physics
      b.vy += this.gravity;
      b.vx *= this.friction;
      b.x += b.vx;
      b.y += b.vy;

      // Side Wall collision
      if (b.x - b.r < 8) {
        b.x = 8 + b.r;
        b.vx = -b.vx * 0.6;
      } else if (b.x + b.r > this.width - 8) {
        b.x = this.width - 8 - b.r;
        b.vx = -b.vx * 0.6;
      }

      // Peg collision
      for (const peg of this.pegs) {
        const dx = b.x - peg.x;
        const dy = b.y - peg.y;
        const dist = Math.hypot(dx, dy);
        const minDist = b.r + peg.r;

        if (dist < minDist) {
          // Resolve overlap
          const angle = Math.atan2(dy, dx);
          const overlap = minDist - dist;
          b.x += Math.cos(angle) * overlap;
          b.y += Math.sin(angle) * overlap;

          // Bounce velocity with elastic restitution & jitter
          const speed = Math.hypot(b.vx, b.vy);
          const bounceAngle = angle + (Math.random() - 0.5) * 0.2;
          b.vx = Math.cos(bounceAngle) * speed * 0.75;
          b.vy = Math.sin(bounceAngle) * speed * 0.75 + 0.2;

          peg.hitTime = now;

          // Sound & particles
          if (window.soundEngine) window.soundEngine.playPegBounce(peg.y);
          this.emitParticles(peg.x, peg.y, 4, "#ff2a85");
        }
      }

      // Bucket Landing
      if (b.y + b.r >= this.height - 45) {
        // Find which bucket
        const landedBucket = this.buckets.find(
          (bucket) => b.x >= bucket.x && b.x <= bucket.x + bucket.w,
        );
        if (landedBucket) {
          this.handleBucketLanding(b, landedBucket);
        }
        this.balls.splice(i, 1);
      }
    }

    // Update Buckets pulse
    for (const bucket of this.buckets) {
      if (bucket.pulse > 0) bucket.pulse -= 0.04;
    }

    // Update Particles
    for (let pIdx = this.particles.length - 1; pIdx >= 0; pIdx--) {
      const p = this.particles[pIdx];
      p.x += p.vx;
      p.y += p.vy;
      p.alpha -= 0.03;
      if (p.alpha <= 0) this.particles.splice(pIdx, 1);
    }
  }

  handleBucketLanding(ball, bucket) {
    bucket.pulse = 1.0;
    let payout = Math.round(ball.cost * bucket.mult);

    // Perk multiplier
    const perkBonus =
      1 + (window.gameState.getPerkMultiplier("plinkoWin") || 0);
    payout = Math.round(payout * perkBonus);

    window.gameState.modifyBalance(payout);

    // History pill
    this.addHistory(bucket.mult);

    if (bucket.mult >= 10) {
      if (window.soundEngine) window.soundEngine.playJackpot();
      window.gameState.triggerJackpotModal(
        "ПЛИНКО ДЖЕКПОТ x10!",
        `Твой шарик влетел прямо в самую редкую лунку! +${payout.toLocaleString()} 🐾!`,
        payout,
      );
      window.gameState.showMascotMessage(
        `ВАУУУ! МНОЖИТЕЛЬ x10 В ПЛИНКО! ТЫ СУПЕР ВЕЗУНЧИК! 💖✨`,
        "jackpot",
      );
    } else if (bucket.mult >= 1.5) {
      if (window.soundEngine) window.soundEngine.playWin();
      window.gameState.showMascotMessage(
        `Хороший бросок! Лунка x${bucket.mult} (+${payout} 🐾)! :3`,
        "happy",
      );
    }

    this.emitParticles(bucket.x + bucket.w / 2, bucket.y, 14, bucket.color);
  }

  addHistory(mult) {
    this.history.unshift(mult);
    if (this.history.length > 7) this.history.pop();

    const historyEl = document.getElementById("dropHistory");
    if (historyEl) {
      historyEl.innerHTML = this.history
        .map((m) => {
          const isJack = m >= 10;
          return `<span class="history-pill ${isJack ? "jackpot" : ""}">x${m}</span>`;
        })
        .join("");
    }
  }

  emitParticles(x, y, count, color) {
    for (let i = 0; i < count; i++) {
      const angle = Math.random() * Math.PI * 2;
      const speed = Math.random() * 3 + 1;
      this.particles.push({
        x,
        y,
        vx: Math.cos(angle) * speed,
        vy: Math.sin(angle) * speed - 1,
        r: Math.random() * 3 + 1.5,
        alpha: 1,
        color,
      });
    }
  }

  draw() {
    const ctx = this.ctx;
    const now = performance.now();

    ctx.clearRect(0, 0, this.width, this.height);

    // Subtle neon grid background
    ctx.strokeStyle = "rgba(255, 42, 133, 0.06)";
    ctx.lineWidth = 1;
    for (let x = 0; x < this.width; x += 30) {
      ctx.beginPath();
      ctx.moveTo(x, 0);
      ctx.lineTo(x, this.height);
      ctx.stroke();
    }

    // Draw Pegs
    for (const peg of this.pegs) {
      const timeSinceHit = now - peg.hitTime;
      const isLit = timeSinceHit < 250;

      ctx.beginPath();
      ctx.arc(peg.x, peg.y, peg.r, 0, Math.PI * 2);
      ctx.fillStyle = isLit ? "#ffffff" : "#bd93f9";
      ctx.shadowColor = isLit ? "#ff2a85" : "#bd93f9";
      ctx.shadowBlur = isLit ? 16 : 4;
      ctx.fill();
      ctx.shadowBlur = 0;
    }

    // Draw Buckets
    for (const bucket of this.buckets) {
      const pulseScale = 1 + bucket.pulse * 0.15;
      ctx.save();
      ctx.translate(bucket.x + bucket.w / 2, bucket.y + bucket.h / 2);
      ctx.scale(pulseScale, pulseScale);

      // Bucket Box
      ctx.fillStyle = bucket.pulse > 0 ? bucket.color : "rgba(28, 12, 40, 0.9)";
      ctx.strokeStyle = bucket.color;
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.roundRect(
        -bucket.w / 2 + 2,
        -bucket.h / 2,
        bucket.w - 4,
        bucket.h,
        8,
      );
      ctx.fill();
      ctx.stroke();

      // Multiplier Text
      ctx.fillStyle = "#ffffff";
      ctx.font = "bold 12px var(--font-family)";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(`x${bucket.mult}`, 0, 0);
      ctx.restore();
    }

    // Draw Balls & Trails
    for (const b of this.balls) {
      // Trail
      for (const t of b.trail) {
        ctx.beginPath();
        ctx.arc(t.x, t.y, b.r * 0.7, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(255, 42, 133, ${t.alpha * 0.3})`;
        ctx.fill();
        t.alpha -= 0.08;
      }

      // Ball
      ctx.beginPath();
      ctx.arc(b.x, b.y, b.r, 0, Math.PI * 2);
      ctx.fillStyle = "#ffffff";
      ctx.shadowColor = "#ff2a85";
      ctx.shadowBlur = 15;
      ctx.fill();

      // Inner pink circle
      ctx.beginPath();
      ctx.arc(b.x, b.y, b.r * 0.55, 0, Math.PI * 2);
      ctx.fillStyle = "#ff2a85";
      ctx.fill();
      ctx.shadowBlur = 0;
    }

    // Draw Particles
    for (const p of this.particles) {
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
      ctx.fillStyle = p.color;
      ctx.globalAlpha = Math.max(0, p.alpha);
      ctx.fill();
      ctx.globalAlpha = 1;
    }
  }
}

window.PlinkoGame = PlinkoGame;
