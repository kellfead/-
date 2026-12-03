/* ==========================================================================
   Boykisser: Neon Pawsino - Scratch Cards Controller
   Interactive touch/mouse scratch lottery tickets with canvas eraser
   ========================================================================== */

class ScratchGame {
  constructor() {
    this.canvas = document.getElementById('scratchCanvas');
    if (!this.canvas) return;
    this.ctx = this.canvas.getContext('2d');

    this.width = this.canvas.width;
    this.height = this.canvas.height;

    this.isScratching = false;
    this.ticketActive = false;
    this.ticketCost = 100;
    this.ticketTier = 'silver';
    this.scratchedPercent = 0;
    this.gridData = [];
    this.reward = 0;

    this.initDOM();
    this.generateNewTicket('silver', false);
  }

  initDOM() {
    const btnSilver = document.getElementById('btnBuySilverTicket');
    const btnGold = document.getElementById('btnBuyGoldTicket');

    if (btnSilver) {
      btnSilver.addEventListener('click', () => {
        this.buyTicket('silver', 100);
      });
    }

    if (btnGold) {
      btnGold.addEventListener('click', () => {
        this.buyTicket('gold', 300);
      });
    }

    // Pointer events on canvas
    this.canvas.addEventListener('mousedown', (e) => this.startScratch(e));
    this.canvas.addEventListener('mousemove', (e) => this.scratchMove(e));
    window.addEventListener('mouseup', () => this.endScratch());

    this.canvas.addEventListener('touchstart', (e) => {
      e.preventDefault();
      this.startScratch(e.touches[0]);
    }, { passive: false });

    this.canvas.addEventListener('touchmove', (e) => {
      e.preventDefault();
      this.scratchMove(e.touches[0]);
    }, { passive: false });

    window.addEventListener('touchend', () => this.endScratch());
  }

  buyTicket(tier, cost) {
    if (window.gameState.balance < cost) {
      window.gameState.showMascotMessage('Не хватает лапко-коинов на этот билетик, семпай! Погладь меня сверху! :3', 'pout');
      return;
    }

    window.gameState.modifyBalance(-cost);
    if (window.soundEngine) window.soundEngine.playBoop();

    this.generateNewTicket(tier, true);
    window.gameState.showMascotMessage(`Удачи в стирании защитного слоя! Держу за тебя лапки! 🐾✨`, 'happy');
  }

  generateNewTicket(tier = 'silver', setActive = true) {
    this.ticketTier = tier;
    this.ticketCost = tier === 'gold' ? 300 : 100;
    this.ticketActive = setActive;
    this.scratchedPercent = 0;

    // Symbol options & win tables
    const symbols = [
      { id: 'boykisser', icon: '🐱', name: 'Boykisser', prize: tier === 'gold' ? 5000 : 1500, weight: 10 },
      { id: 'diamond', icon: '💎', name: 'Алмаз', prize: tier === 'gold' ? 1800 : 600, weight: 15 },
      { id: 'crown', icon: '👑', name: 'Корона', prize: tier === 'gold' ? 1000 : 350, weight: 20 },
      { id: 'heart', icon: '💖', name: 'Сердечко', prize: tier === 'gold' ? 600 : 200, weight: 25 },
      { id: 'paw', icon: '🐾', name: 'Лапка', prize: tier === 'gold' ? 350 : 120, weight: 35 },
      { id: 'fish', icon: '🐟', name: 'Рыбка', prize: tier === 'gold' ? 150 : 50, weight: 45 }
    ];

    // Determine if this ticket is a winner (approx 45% win chance)
    const isWinner = Math.random() < 0.45;
    let winningSym = null;

    if (isWinner) {
      // Pick winning symbol based on weights
      const totalWeight = symbols.reduce((sum, s) => sum + s.weight, 0);
      let rand = Math.random() * totalWeight;
      for (const s of symbols) {
        if (rand < s.weight) {
          winningSym = s;
          break;
        }
        rand -= s.weight;
      }
      if (!winningSym) winningSym = symbols[symbols.length - 1];
      this.reward = winningSym.prize;
    } else {
      this.reward = 0;
    }

    // Generate 3x3 cells (9 cells)
    this.gridData = [];
    if (isWinner && winningSym) {
      // 3 matching winning symbols + 6 random others
      const matchingIndices = [0, 1, 2, 3, 4, 5, 6, 7, 8].sort(() => Math.random() - 0.5).slice(0, 3);
      for (let i = 0; i < 9; i++) {
        if (matchingIndices.includes(i)) {
          this.gridData.push({ ...winningSym });
        } else {
          // ensure no 3-of-a-kind of another symbol
          const others = symbols.filter(s => s.id !== winningSym.id);
          const randSym = others[Math.floor(Math.random() * others.length)];
          this.gridData.push({ ...randSym });
        }
      }
    } else {
      // Loser: no 3 identical symbols
      const pool = [];
      symbols.forEach(s => {
        pool.push({ ...s }, { ...s }); // at most 2 of each
      });
      pool.sort(() => Math.random() - 0.5);
      this.gridData = pool.slice(0, 9);
    }

    // Render underlayer grid in DOM
    const gridEl = document.getElementById('scratchGrid');
    if (gridEl) {
      gridEl.innerHTML = '';
      this.gridData.forEach(cell => {
        const div = document.createElement('div');
        div.className = 'scratch-cell';
        div.innerHTML = `
          <span class="scratch-cell-icon">${cell.icon}</span>
          <span class="scratch-cell-val">+${cell.prize}🐾</span>
        `;
        gridEl.appendChild(div);
      });
    }

    // Draw protective scratch layer onto canvas
    this.drawCoating();

    const statusEl = document.getElementById('scratchStatus');
    if (statusEl) {
      statusEl.textContent = setActive ? 'Сотри минимум 60% защитного слоя! 🐾' : 'Купи билетик выше, чтобы начать!';
    }
  }

  drawCoating() {
    const ctx = this.ctx;
    ctx.globalCompositeOperation = 'source-over';

    // Base coating gradient
    const grad = ctx.createLinearGradient(0, 0, this.width, this.height);
    if (this.ticketTier === 'gold') {
      grad.addColorStop(0, '#ffd700');
      grad.addColorStop(0.5, '#d4af37');
      grad.addColorStop(1, '#ffaa00');
    } else {
      grad.addColorStop(0, '#bd93f9');
      grad.addColorStop(0.5, '#ff2a85');
      grad.addColorStop(1, '#8a2be2');
    }

    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, this.width, this.height);

    // Cute decorative pattern: hearts & paws
    ctx.fillStyle = 'rgba(255, 255, 255, 0.2)';
    ctx.font = '22px Arial';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';

    for (let x = 30; x < this.width; x += 55) {
      for (let y = 30; y < this.height; y += 55) {
        ctx.fillText('♥', x, y);
      }
    }

    // Center badge
    ctx.fillStyle = 'rgba(18, 7, 31, 0.85)';
    ctx.beginPath();
    ctx.ellipse(this.width / 2, this.height / 2, 110, 50, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = '#ffffff';
    ctx.lineWidth = 2;
    ctx.stroke();

    ctx.fillStyle = '#ffffff';
    ctx.font = 'bold 15px var(--font-family)';
    ctx.fillText('СОТРИ МЕНЯ! 🐾', this.width / 2, this.height / 2 - 5);
    ctx.font = '11px var(--font-family)';
    ctx.fillStyle = '#ffb6c1';
    ctx.fillText(this.ticketTier === 'gold' ? 'Золотой VIP Билет' : 'Серебряный Билет', this.width / 2, this.height / 2 + 14);
  }

  startScratch(e) {
    if (!this.ticketActive) return;
    this.isScratching = true;
    this.scratchAt(e);
  }

  scratchMove(e) {
    if (!this.isScratching || !this.ticketActive) return;
    this.scratchAt(e);
  }

  endScratch() {
    if (this.isScratching) {
      this.isScratching = false;
      this.checkProgress();
    }
  }

  scratchAt(e) {
    const rect = this.canvas.getBoundingClientRect();
    const x = (e.clientX - rect.left) * (this.width / rect.width);
    const y = (e.clientY - rect.top) * (this.height / rect.height);

    this.ctx.globalCompositeOperation = 'destination-out';
    this.ctx.beginPath();
    this.ctx.arc(x, y, 22, 0, Math.PI * 2);
    this.ctx.fill();

    if (window.soundEngine && Math.random() < 0.2) {
      window.soundEngine.playScratch();
    }
  }

  checkProgress() {
    if (!this.ticketActive) return;

    // Sample pixels across canvas
    const imgData = this.ctx.getImageData(0, 0, this.width, this.height);
    const pixels = imgData.data;
    let transparentCount = 0;
    const totalSampled = pixels.length / 16; // sample every 4th pixel

    for (let i = 3; i < pixels.length; i += 16) {
      if (pixels[i] < 128) {
        transparentCount++;
      }
    }

    this.scratchedPercent = transparentCount / totalSampled;

    const statusEl = document.getElementById('scratchStatus');
    if (statusEl) {
      const pct = Math.min(100, Math.round(this.scratchedPercent * 100));
      statusEl.textContent = `Стерто: ${pct}% / 60% 🐾`;
    }

    if (this.scratchedPercent > 0.55) {
      this.revealComplete();
    }
  }

  revealComplete() {
    this.ticketActive = false;
    this.ctx.clearRect(0, 0, this.width, this.height);

    const statusEl = document.getElementById('scratchStatus');

    if (this.reward > 0) {
      // Apply perk bonus
      const perkBonus = 1 + (window.gameState.getPerkMultiplier('scratchWin') || 0);
      const finalPayout = Math.round(this.reward * perkBonus);

      window.gameState.modifyBalance(finalPayout);

      if (finalPayout >= this.ticketCost * 5) {
        if (window.soundEngine) window.soundEngine.playJackpot();
        window.gameState.triggerJackpotModal('ЛОТЕРЕЙНЫЙ ДЖЕКПОТ!', `У тебя совпало 3 одинаковых символа! +${finalPayout.toLocaleString()} 🐾!`, finalPayout);
        window.gameState.showMascotMessage(`УРААА! 3 СОВПАДЕНИЯ В БИЛЕТЕ! ТЫ САМЫЙ УДАЧЛИВЫЙ МАЛЬЧИК! 💖✨`, 'jackpot');
      } else {
        if (window.soundEngine) window.soundEngine.playWin();
        window.gameState.showMascotMessage(`Поздравляю! Выигрыш по билетику: +${finalPayout} 🐾! :3`, 'happy');
      }

      if (statusEl) {
        statusEl.innerHTML = `<b style="color:var(--neon-gold)">ВЫИГРЫШ: +${finalPayout.toLocaleString()} 🐾! Ура! 🎉</b>`;
      }
    } else {
      window.gameState.setMascotMood('shy');
      window.gameState.showMascotMessage('В этот раз не совпало, но в следующем билетике точно повезет! 🐾', 'pout');
      if (statusEl) {
        statusEl.textContent = 'Увы, без совпадений... Попробуй ещё билетик! 🐾';
      }
    }
  }
}

window.ScratchGame = ScratchGame;
