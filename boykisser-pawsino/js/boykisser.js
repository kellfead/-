/* ==========================================================================
   Boykisser: Neon Pawsino - Vector Boykisser Character Renderer
   Draws crisp, expressive, animated Boykisser sprites onto Canvas
   ========================================================================== */

class BoykisserRenderer {
  /**
   * Draw Boykisser onto a 2D canvas context
   * @param {CanvasRenderingContext2D} ctx 
   * @param {number} x - Center X
   * @param {number} y - Center Y
   * @param {number} size - Base bounding size (e.g. 100)
   * @param {Object} options - { mood: 'happy'|'wink'|'shock'|'love'|'pout'|'smug', skin: 'classic'|'gamer'|'maid'|'angel'|..., time: number }
   */
  static draw(ctx, x, y, size = 100, options = {}) {
    const {
      mood = 'happy',
      skin = 'classic',
      time = 0,
      scale = 1
    } = options;

    ctx.save();
    ctx.translate(x, y);
    ctx.scale(scale, scale);

    const r = size * 0.42; // head radius

    // Subtle breathing / bobbing
    const breathY = Math.sin(time * 0.004) * (size * 0.02);
    ctx.translate(0, breathY);

    // --- Aura / Glow for special skins ---
    if (skin === 'angel' || skin === 'rainbow') {
      ctx.save();
      const grad = ctx.createRadialGradient(0, 0, r * 0.8, 0, 0, r * 1.6);
      if (skin === 'angel') {
        grad.addColorStop(0, 'rgba(255, 215, 0, 0.4)');
        grad.addColorStop(1, 'transparent');
      } else {
        const hue = (time * 0.1) % 360;
        grad.addColorStop(0, `hsla(${hue}, 100%, 75%, 0.45)`);
        grad.addColorStop(1, 'transparent');
      }
      ctx.fillStyle = grad;
      ctx.beginPath();
      ctx.arc(0, 0, r * 1.6, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    }

    // --- Wings (Angel / Devil) ---
    if (skin === 'angel') {
      this.drawAngelWings(ctx, r, time);
    } else if (skin === 'devil') {
      this.drawDevilWings(ctx, r, time);
    }

    // --- Cat Ears ---
    this.drawEars(ctx, r, skin, time);

    // --- Fluffy Head Base ---
    this.drawHead(ctx, r, skin);

    // --- Cheeks Fluff (Iconic Boykisser cheek tufts) ---
    this.drawCheekFluff(ctx, r);

    // --- Blush Circles ---
    this.drawBlush(ctx, r, mood);

    // --- Eyes & Brows ---
    this.drawEyes(ctx, r, mood, skin, time);

    // --- Iconic Cat Mouth & Nose (:3) ---
    this.drawMouthAndNose(ctx, r, mood);

    // --- Accessories based on skin ---
    this.drawAccessories(ctx, r, skin, time);

    ctx.restore();
  }

  // Draw Cat Ears with pink inner fill
  static drawEars(ctx, r, skin, time) {
    const earTwitch = Math.sin(time * 0.006) * 0.04;

    // Left Ear
    ctx.save();
    ctx.translate(-r * 0.65, -r * 0.55);
    ctx.rotate(-0.25 + earTwitch);
    
    // Outer white ear
    ctx.beginPath();
    ctx.moveTo(-r * 0.35, r * 0.4);
    ctx.quadraticCurveTo(-r * 0.45, -r * 0.7, 0, -r * 0.85);
    ctx.quadraticCurveTo(r * 0.4, -r * 0.5, r * 0.35, r * 0.4);
    ctx.closePath();
    ctx.fillStyle = '#ffffff';
    ctx.fill();
    ctx.strokeStyle = '#e0d5eb';
    ctx.lineWidth = r * 0.04;
    ctx.stroke();

    // Inner pink ear
    ctx.beginPath();
    ctx.moveTo(-r * 0.22, r * 0.3);
    ctx.quadraticCurveTo(-r * 0.28, -r * 0.45, 0, -r * 0.65);
    ctx.quadraticCurveTo(r * 0.25, -r * 0.35, r * 0.22, r * 0.3);
    ctx.closePath();
    ctx.fillStyle = '#ff9ebb';
    ctx.fill();

    // Ear fur tufts
    ctx.beginPath();
    ctx.moveTo(-r * 0.25, r * 0.2);
    ctx.lineTo(-r * 0.05, r * 0.05);
    ctx.lineTo(-r * 0.15, r * 0.3);
    ctx.fillStyle = '#ffffff';
    ctx.fill();
    ctx.restore();

    // Right Ear
    ctx.save();
    ctx.translate(r * 0.65, -r * 0.55);
    ctx.rotate(0.25 - earTwitch);

    // Outer white ear
    ctx.beginPath();
    ctx.moveTo(r * 0.35, r * 0.4);
    ctx.quadraticCurveTo(r * 0.45, -r * 0.7, 0, -r * 0.85);
    ctx.quadraticCurveTo(-r * 0.4, -r * 0.5, -r * 0.35, r * 0.4);
    ctx.closePath();
    ctx.fillStyle = '#ffffff';
    ctx.fill();
    ctx.strokeStyle = '#e0d5eb';
    ctx.lineWidth = r * 0.04;
    ctx.stroke();

    // Inner pink ear
    ctx.beginPath();
    ctx.moveTo(r * 0.22, r * 0.3);
    ctx.quadraticCurveTo(r * 0.28, -r * 0.45, 0, -r * 0.65);
    ctx.quadraticCurveTo(-r * 0.25, -r * 0.35, -r * 0.22, r * 0.3);
    ctx.closePath();
    ctx.fillStyle = '#ff9ebb';
    ctx.fill();

    // Ear fur tufts
    ctx.beginPath();
    ctx.moveTo(r * 0.25, r * 0.2);
    ctx.lineTo(r * 0.05, r * 0.05);
    ctx.lineTo(r * 0.15, r * 0.3);
    ctx.fillStyle = '#ffffff';
    ctx.fill();
    ctx.restore();
  }

  // Draw Head
  static drawHead(ctx, r, skin) {
    ctx.save();
    ctx.beginPath();
    // Slightly flattened cute cat circle
    ctx.ellipse(0, 0, r, r * 0.92, 0, 0, Math.PI * 2);
    ctx.fillStyle = '#ffffff';
    ctx.fill();

    // Subtle ambient shadow
    ctx.strokeStyle = '#ebdcf7';
    ctx.lineWidth = r * 0.05;
    ctx.stroke();
    ctx.restore();
  }

  // Draw Cheek Fluff
  static drawCheekFluff(ctx, r) {
    ctx.save();
    ctx.fillStyle = '#ffffff';
    ctx.strokeStyle = '#ebdcf7';
    ctx.lineWidth = r * 0.04;

    // Left fluff
    ctx.beginPath();
    ctx.moveTo(-r * 0.85, 0);
    ctx.quadraticCurveTo(-r * 1.25, r * 0.1, -r * 1.15, r * 0.25);
    ctx.quadraticCurveTo(-r * 0.95, r * 0.22, -r * 1.18, r * 0.42);
    ctx.quadraticCurveTo(-r * 0.9, r * 0.35, -r * 0.7, r * 0.6);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();

    // Right fluff
    ctx.beginPath();
    ctx.moveTo(r * 0.85, 0);
    ctx.quadraticCurveTo(r * 1.25, r * 0.1, r * 1.15, r * 0.25);
    ctx.quadraticCurveTo(r * 0.95, r * 0.22, r * 1.18, r * 0.42);
    ctx.quadraticCurveTo(r * 0.9, r * 0.35, r * 0.7, r * 0.6);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();
    ctx.restore();
  }

  // Draw Blush
  static drawBlush(ctx, r, mood) {
    ctx.save();
    const blushColor = mood === 'love' ? 'rgba(255, 42, 133, 0.75)' : 'rgba(255, 120, 168, 0.6)';
    ctx.fillStyle = blushColor;

    // Left blush
    ctx.beginPath();
    ctx.ellipse(-r * 0.52, r * 0.22, r * 0.24, r * 0.14, -0.1, 0, Math.PI * 2);
    ctx.fill();

    // Right blush
    ctx.beginPath();
    ctx.ellipse(r * 0.52, r * 0.22, r * 0.24, r * 0.14, 0.1, 0, Math.PI * 2);
    ctx.fill();

    // Cute blush marks (///)
    ctx.strokeStyle = '#ff2a85';
    ctx.lineWidth = r * 0.035;
    ctx.lineCap = 'round';

    [-r * 0.58, -r * 0.52, -r * 0.46].forEach(bx => {
      ctx.beginPath();
      ctx.moveTo(bx - r * 0.04, r * 0.16);
      ctx.lineTo(bx + r * 0.04, r * 0.28);
      ctx.stroke();
    });

    [r * 0.46, r * 0.52, r * 0.58].forEach(bx => {
      ctx.beginPath();
      ctx.moveTo(bx - r * 0.04, r * 0.16);
      ctx.lineTo(bx + r * 0.04, r * 0.28);
      ctx.stroke();
    });
    ctx.restore();
  }

  // Draw Eyes based on Mood
  static drawEyes(ctx, r, mood, skin, time) {
    ctx.save();
    ctx.strokeStyle = '#2b103b';
    ctx.fillStyle = '#2b103b';
    ctx.lineWidth = r * 0.08;
    ctx.lineCap = 'round';

    const eyeY = -r * 0.02;
    const eyeDist = r * 0.44;

    if (mood === 'happy' || mood === 'idle') {
      // Classic cute happy closed curved eyes (^ ^)
      [-eyeDist, eyeDist].forEach(ex => {
        ctx.beginPath();
        ctx.arc(ex, eyeY, r * 0.18, Math.PI * 1.15, Math.PI * 1.85, false);
        ctx.stroke();
      });
    } else if (mood === 'wink') {
      // Left eye winking (>), Right eye closed happy (^)
      ctx.beginPath();
      ctx.moveTo(-eyeDist - r * 0.15, eyeY - r * 0.12);
      ctx.lineTo(-eyeDist + r * 0.08, eyeY);
      ctx.lineTo(-eyeDist - r * 0.15, eyeY + r * 0.12);
      ctx.stroke();

      ctx.beginPath();
      ctx.arc(eyeDist, eyeY, r * 0.18, Math.PI * 1.15, Math.PI * 1.85, false);
      ctx.stroke();
    } else if (mood === 'love' || mood === 'jackpot') {
      // Heart eyes! ♥ ♥
      [-eyeDist, eyeDist].forEach(ex => {
        ctx.save();
        ctx.translate(ex, eyeY);
        ctx.fillStyle = '#ff1493';
        ctx.beginPath();
        const hr = r * 0.18;
        ctx.moveTo(0, hr * 0.3);
        ctx.bezierCurveTo(-hr, -hr * 0.5, -hr * 0.5, -hr * 1.2, 0, -hr * 0.4);
        ctx.bezierCurveTo(hr * 0.5, -hr * 1.2, hr, -hr * 0.5, 0, hr * 0.3);
        ctx.fill();
        ctx.restore();
      });
    } else if (mood === 'shock') {
      // Big round open eyes (O O)
      [-eyeDist, eyeDist].forEach(ex => {
        ctx.beginPath();
        ctx.arc(ex, eyeY, r * 0.22, 0, Math.PI * 2);
        ctx.fillStyle = '#2b103b';
        ctx.fill();

        // White highlights
        ctx.beginPath();
        ctx.arc(ex - r * 0.06, eyeY - r * 0.06, r * 0.08, 0, Math.PI * 2);
        ctx.arc(ex + r * 0.08, eyeY + r * 0.06, r * 0.04, 0, Math.PI * 2);
        ctx.fillStyle = '#ffffff';
        ctx.fill();
      });
    } else if (mood === 'smug') {
      // Mischievous smug eyes
      [-eyeDist, eyeDist].forEach((ex, idx) => {
        ctx.beginPath();
        ctx.arc(ex, eyeY, r * 0.18, Math.PI * 1.2, Math.PI * 1.8, false);
        ctx.stroke();

        ctx.beginPath();
        ctx.arc(ex + (idx === 0 ? r * 0.06 : -r * 0.06), eyeY + r * 0.04, r * 0.06, 0, Math.PI * 2);
        ctx.fill();
      });
    }
    ctx.restore();
  }

  // Draw Iconic Cat Mouth (:3) & Nose
  static drawMouthAndNose(ctx, r, mood) {
    ctx.save();
    // Little pink nose
    ctx.fillStyle = '#ff69b4';
    ctx.beginPath();
    ctx.moveTo(0, r * 0.16);
    ctx.lineTo(-r * 0.07, r * 0.11);
    ctx.lineTo(r * 0.07, r * 0.11);
    ctx.closePath();
    ctx.fill();

    // Mouth (:3)
    ctx.strokeStyle = '#2b103b';
    ctx.lineWidth = r * 0.075;
    ctx.lineCap = 'round';

    const mouthY = r * 0.22;
    const mouthW = r * 0.15;

    ctx.beginPath();
    // Left curve of :3
    ctx.arc(-mouthW * 0.75, mouthY, mouthW, Math.PI * 0.1, Math.PI * 0.85, false);
    // Right curve of :3
    ctx.arc(mouthW * 0.75, mouthY, mouthW, Math.PI * 0.15, Math.PI * 0.9, false);
    ctx.stroke();

    // If super happy or shock, open mouth tongue
    if (mood === 'love' || mood === 'jackpot') {
      ctx.beginPath();
      ctx.arc(0, mouthY + r * 0.08, r * 0.12, 0, Math.PI, false);
      ctx.fillStyle = '#ff69b4';
      ctx.fill();
    }
    ctx.restore();
  }

  // Draw Accessories per skin
  static drawAccessories(ctx, r, skin, time) {
    if (skin === 'gamer') {
      // Neon Gamer Headset
      ctx.save();
      // Band
      ctx.beginPath();
      ctx.arc(0, -r * 0.35, r * 1.05, Math.PI * 1.1, Math.PI * 1.9, false);
      ctx.strokeStyle = '#ff2a85';
      ctx.lineWidth = r * 0.14;
      ctx.stroke();

      // Ear Cups
      [-r * 1.02, r * 1.02].forEach(ex => {
        ctx.beginPath();
        ctx.ellipse(ex, -r * 0.1, r * 0.22, r * 0.34, 0, 0, Math.PI * 2);
        ctx.fillStyle = '#180b24';
        ctx.fill();
        ctx.strokeStyle = '#00f0ff';
        ctx.lineWidth = r * 0.08;
        ctx.stroke();
      });

      // Mic
      ctx.beginPath();
      ctx.arc(-r * 0.8, r * 0.25, r * 0.4, Math.PI * 0.6, Math.PI * 1.1, false);
      ctx.strokeStyle = '#00f0ff';
      ctx.lineWidth = r * 0.05;
      ctx.stroke();

      ctx.beginPath();
      ctx.arc(-r * 0.55, r * 0.45, r * 0.1, 0, Math.PI * 2);
      ctx.fillStyle = '#ff2a85';
      ctx.fill();
      ctx.restore();
    } else if (skin === 'maid') {
      // Maid frilly lace headband + pink bow
      ctx.save();
      ctx.beginPath();
      ctx.arc(0, -r * 0.4, r * 0.88, Math.PI * 1.18, Math.PI * 1.82, false);
      ctx.strokeStyle = '#ffffff';
      ctx.lineWidth = r * 0.18;
      ctx.stroke();

      // Frills
      for (let a = Math.PI * 1.2; a <= Math.PI * 1.8; a += 0.14) {
        const fx = Math.cos(a) * (r * 0.96);
        const fy = Math.sin(a) * (r * 0.96) - r * 0.4;
        ctx.beginPath();
        ctx.arc(fx, fy, r * 0.07, 0, Math.PI * 2);
        ctx.fillStyle = '#ffffff';
        ctx.fill();
      }

      // Pink center bow
      ctx.translate(0, -r * 1.2);
      ctx.fillStyle = '#ff2a85';
      ctx.beginPath();
      ctx.ellipse(-r * 0.14, 0, r * 0.14, r * 0.09, -0.3, 0, Math.PI * 2);
      ctx.ellipse(r * 0.14, 0, r * 0.14, r * 0.09, 0.3, 0, Math.PI * 2);
      ctx.fill();
      ctx.beginPath();
      ctx.arc(0, 0, r * 0.07, 0, Math.PI * 2);
      ctx.fillStyle = '#ffd700';
      ctx.fill();
      ctx.restore();
    } else if (skin === 'angel') {
      // Golden Halo floating above
      ctx.save();
      const haloFloat = Math.sin(time * 0.005) * (r * 0.08);
      ctx.translate(0, -r * 1.4 + haloFloat);
      ctx.beginPath();
      ctx.ellipse(0, 0, r * 0.65, r * 0.22, 0, 0, Math.PI * 2);
      ctx.strokeStyle = '#ffd700';
      ctx.lineWidth = r * 0.12;
      ctx.shadowColor = '#ffd700';
      ctx.shadowBlur = 15;
      ctx.stroke();
      ctx.restore();
    } else if (skin === 'devil') {
      // Cute neon magenta horns
      ctx.save();
      [-r * 0.4, r * 0.4].forEach((hx, idx) => {
        ctx.save();
        ctx.translate(hx, -r * 0.85);
        ctx.rotate(idx === 0 ? -0.3 : 0.3);
        ctx.beginPath();
        ctx.moveTo(-r * 0.1, r * 0.1);
        ctx.quadraticCurveTo(-r * 0.15, -r * 0.4, 0, -r * 0.5);
        ctx.quadraticCurveTo(r * 0.25, -r * 0.2, r * 0.1, r * 0.1);
        ctx.closePath();
        ctx.fillStyle = '#ff1493';
        ctx.shadowColor = '#ff1493';
        ctx.shadowBlur = 12;
        ctx.fill();
        ctx.restore();
      });
      ctx.restore();
    } else if (skin === 'king') {
      // Golden Jeweled Crown
      ctx.save();
      ctx.translate(0, -r * 1.1);
      ctx.beginPath();
      ctx.moveTo(-r * 0.45, r * 0.2);
      ctx.lineTo(-r * 0.45, -r * 0.2);
      ctx.lineTo(-r * 0.2, -r * 0.05);
      ctx.lineTo(0, -r * 0.35);
      ctx.lineTo(r * 0.2, -r * 0.05);
      ctx.lineTo(r * 0.45, -r * 0.2);
      ctx.lineTo(r * 0.45, r * 0.2);
      ctx.closePath();
      ctx.fillStyle = '#ffd700';
      ctx.fill();
      ctx.strokeStyle = '#d4af37';
      ctx.lineWidth = r * 0.04;
      ctx.stroke();

      // Gem in center
      ctx.beginPath();
      ctx.arc(0, -r * 0.05, r * 0.08, 0, Math.PI * 2);
      ctx.fillStyle = '#ff2a85';
      ctx.fill();
      ctx.restore();
    } else if (skin === 'strawberry') {
      // Strawberry Hairclip
      ctx.save();
      ctx.translate(r * 0.6, -r * 0.6);
      ctx.fillStyle = '#ff2a85';
      ctx.beginPath();
      ctx.arc(0, 0, r * 0.2, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = '#00ff88';
      ctx.beginPath();
      ctx.moveTo(-r * 0.1, -r * 0.15);
      ctx.lineTo(0, -r * 0.28);
      ctx.lineTo(r * 0.1, -r * 0.15);
      ctx.closePath();
      ctx.fill();
      ctx.restore();
    }
  }

  // Draw Angel Wings
  static drawAngelWings(ctx, r, time) {
    const flap = Math.sin(time * 0.008) * 0.15;
    ctx.save();
    ctx.fillStyle = 'rgba(255, 255, 255, 0.9)';
    ctx.strokeStyle = '#ffd700';
    ctx.lineWidth = r * 0.03;

    // Left Wing
    ctx.save();
    ctx.translate(-r * 0.7, -r * 0.1);
    ctx.rotate(-0.3 + flap);
    ctx.beginPath();
    ctx.moveTo(0, 0);
    ctx.quadraticCurveTo(-r * 0.9, -r * 0.6, -r * 1.1, -r * 0.2);
    ctx.quadraticCurveTo(-r * 0.9, r * 0.4, 0, r * 0.3);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();
    ctx.restore();

    // Right Wing
    ctx.save();
    ctx.translate(r * 0.7, -r * 0.1);
    ctx.rotate(0.3 - flap);
    ctx.beginPath();
    ctx.moveTo(0, 0);
    ctx.quadraticCurveTo(r * 0.9, -r * 0.6, r * 1.1, -r * 0.2);
    ctx.quadraticCurveTo(r * 0.9, r * 0.4, 0, r * 0.3);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();
    ctx.restore();
    ctx.restore();
  }

  // Draw Devil Wings
  static drawDevilWings(ctx, r, time) {
    const flap = Math.sin(time * 0.008) * 0.15;
    ctx.save();
    ctx.fillStyle = '#ff1493';

    // Left Wing
    ctx.save();
    ctx.translate(-r * 0.7, 0);
    ctx.rotate(-0.3 + flap);
    ctx.beginPath();
    ctx.moveTo(0, 0);
    ctx.lineTo(-r * 0.9, -r * 0.5);
    ctx.lineTo(-r * 0.7, -r * 0.1);
    ctx.lineTo(-r * 1.1, 0);
    ctx.lineTo(-r * 0.6, r * 0.2);
    ctx.closePath();
    ctx.fill();
    ctx.restore();

    // Right Wing
    ctx.save();
    ctx.translate(r * 0.7, 0);
    ctx.rotate(0.3 - flap);
    ctx.beginPath();
    ctx.moveTo(0, 0);
    ctx.lineTo(r * 0.9, -r * 0.5);
    ctx.lineTo(r * 0.7, -r * 0.1);
    ctx.lineTo(r * 1.1, 0);
    ctx.lineTo(r * 0.6, r * 0.2);
    ctx.closePath();
    ctx.fill();
    ctx.restore();
    ctx.restore();
  }
}

// Global helper for rendering Boykisser easily on any canvas
window.BoykisserRenderer = BoykisserRenderer;
