/* ==========================================================================
   Boykisser: Neon Pawsino - Neon Slots Controller
   3-Reel, 5-Payline interactive slot machine with Fever Mode
   ========================================================================== */

class SlotsGame {
  constructor() {
    this.symbols = [
      { id: 'boykisser', icon: '🐱', name: 'Boykisser Wild', mult: 50, weight: 6 },
      { id: 'diamond', icon: '💎', name: 'Неоновый Алмаз', mult: 25, weight: 10 },
      { id: 'heart', icon: '💖', name: 'Сладкое Сердечко', mult: 15, weight: 16 },
      { id: 'paw', icon: '🐾', name: 'Золотая Лапка', mult: 10, weight: 22 },
      { id: 'milk', icon: '🥛', name: 'Клубничное Молоко', mult: 5, weight: 28 },
      { id: 'clover', icon: '🍀', name: 'Клевер Удачи', mult: 3, weight: 32 },
      { id: 'catnip', icon: '🌿', name: 'Кошачья Мята', mult: 2, weight: 36, feverCharge: 25 }
    ];

    this.currentBet = 50;
    this.spinning = false;
    this.autoSpin = false;
    this.feverProgress = 0; // 0 to 100
    this.feverSpinsLeft = 0;

    // Reel DOM elements and states
    this.reelEls = [
      document.getElementById('reel0'),
      document.getElementById('reel1'),
      document.getElementById('reel2')
    ];

    // 3 rows visible per reel: [row0, row1, row2]
    this.grid = [
      ['paw', 'heart', 'milk'],
      ['boykisser', 'paw', 'clover'],
      ['diamond', 'milk', 'heart']
    ];

    this.initDOM();
  }

  initDOM() {
    // Populate initial symbols in reels
    this.reelEls.forEach((reelEl, reelIdx) => {
      this.populateReel(reelEl, this.grid[reelIdx]);
    });

    // Bet buttons
    const betButtons = document.querySelectorAll('.btn-bet');
    betButtons.forEach(btn => {
      btn.addEventListener('click', () => {
        if (this.spinning) return;
        if (btn.id === 'btnBetMax') {
          this.setBet(Math.min(window.gameState.balance, 1000));
        } else {
          const betVal = parseInt(btn.dataset.bet, 10);
          this.setBet(betVal);
        }
        betButtons.forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        if (window.soundEngine) window.soundEngine.playBoop();
      });
    });

    // Spin button
    const btnSpin = document.getElementById('btnSpin');
    if (btnSpin) {
      btnSpin.addEventListener('click', () => {
        if (!this.spinning) this.spin();
      });
    }

    // Auto-spin button
    const btnAutoSpin = document.getElementById('btnAutoSpin');
    if (btnAutoSpin) {
      btnAutoSpin.addEventListener('click', () => {
        this.autoSpin = !this.autoSpin;
        btnAutoSpin.classList.toggle('active', this.autoSpin);
        btnAutoSpin.textContent = this.autoSpin ? 'АВТО: ВКЛ ✨' : 'АВТО: ВЫКЛ';
        if (window.soundEngine) window.soundEngine.playBoop();
        if (this.autoSpin && !this.spinning) {
          this.spin();
        }
      });
    }
  }

  setBet(amount) {
    this.currentBet = Math.max(10, amount);
    const payoutBanner = document.getElementById('payoutBanner');
    if (payoutBanner) {
      payoutBanner.innerHTML = `<span>Ставка изменена на <b>${this.currentBet} 🐾</b></span>`;
    }
  }

  populateReel(reelEl, initialSymbols = null) {
    reelEl.innerHTML = '';
    const pool = initialSymbols || [this.getRandomSymbol().id, this.getRandomSymbol().id, this.getRandomSymbol().id];
    pool.forEach(symId => {
      const symObj = this.symbols.find(s => s.id === symId) || this.symbols[0];
      const div = document.createElement('div');
      div.className = 'reel-symbol';
      div.dataset.symbol = symObj.id;
      div.textContent = symObj.icon;
      reelEl.appendChild(div);
    });
  }

  getRandomSymbol() {
    // Weighted selection
    const totalWeight = this.symbols.reduce((sum, s) => sum + s.weight, 0);
    let rand = Math.random() * totalWeight;
    for (const sym of this.symbols) {
      if (rand < sym.weight) return sym;
      rand -= sym.weight;
    }
    return this.symbols[this.symbols.length - 1];
  }

  spin() {
    if (this.spinning) return;
    const isFreeSpin = this.feverSpinsLeft > 0;

    // Check balance
    if (!isFreeSpin && window.gameState.balance < this.currentBet) {
      window.gameState.showMascotMessage('Ой-ой! Не хватает лапко-коинов... Погладь меня сверху, я дам еще! :3', 'pout');
      this.autoSpin = false;
      const btnAutoSpin = document.getElementById('btnAutoSpin');
      if (btnAutoSpin) {
        btnAutoSpin.classList.remove('active');
        btnAutoSpin.textContent = 'АВТО: ВЫКЛ';
      }
      return;
    }

    if (!isFreeSpin) {
      window.gameState.modifyBalance(-this.currentBet);
    } else {
      this.feverSpinsLeft--;
      this.updateFeverDisplay();
    }

    this.spinning = true;
    const btnSpin = document.getElementById('btnSpin');
    if (btnSpin) btnSpin.disabled = true;

    // Reset highlights & text
    document.querySelectorAll('.reel-symbol').forEach(el => el.classList.remove('highlight'));
    const payoutBanner = document.getElementById('payoutBanner');
    if (payoutBanner) payoutBanner.innerHTML = '<span>Барабаны крутятся... Удачи, семпай! 🐾</span>';

    window.gameState.setMascotMood('wink');

    // Pick 3 final symbols for each reel
    const finalGrid = [
      [this.getRandomSymbol().id, this.getRandomSymbol().id, this.getRandomSymbol().id],
      [this.getRandomSymbol().id, this.getRandomSymbol().id, this.getRandomSymbol().id],
      [this.getRandomSymbol().id, this.getRandomSymbol().id, this.getRandomSymbol().id]
    ];

    // Animate reels spinning with rolling strip
    const reelPromises = this.reelEls.map((reelEl, idx) => {
      return this.animateReelRoll(reelEl, finalGrid[idx], idx);
    });

    Promise.all(reelPromises).then(() => {
      this.grid = finalGrid;
      this.spinning = false;
      if (btnSpin) btnSpin.disabled = false;
      this.checkResults();

      // Check auto-spin
      if (this.autoSpin) {
        setTimeout(() => {
          if (this.autoSpin) this.spin();
        }, 850);
      }
    });
  }

  animateReelRoll(reelEl, finalSymbols, reelIndex) {
    return new Promise(resolve => {
      const extraItems = 16 + reelIndex * 8; // staggered stopping
      const symbolHeight = 80; // matches CSS

      // Build rolling strip
      const stripFrag = document.createDocumentFragment();
      for (let i = 0; i < extraItems; i++) {
        const sym = this.getRandomSymbol();
        const div = document.createElement('div');
        div.className = 'reel-symbol';
        div.dataset.symbol = sym.id;
        div.textContent = sym.icon;
        stripFrag.appendChild(div);
      }
      finalSymbols.forEach(symId => {
        const symObj = this.symbols.find(s => s.id === symId);
        const div = document.createElement('div');
        div.className = 'reel-symbol';
        div.dataset.symbol = symObj.id;
        div.textContent = symObj.icon;
        stripFrag.appendChild(div);
      });

      reelEl.appendChild(stripFrag);

      const totalDistance = (extraItems) * symbolHeight;
      const duration = 1200 + reelIndex * 500;
      const startTime = performance.now();

      let lastTick = 0;
      const step = (now) => {
        const elapsed = now - startTime;
        const progress = Math.min(elapsed / duration, 1);

        // Ease-out cubic with small bounce
        const ease = 1 - Math.pow(1 - progress, 3);
        const currentY = -ease * totalDistance;

        reelEl.style.transform = `translateY(${currentY}px)`;

        // Sound tick periodically
        if (elapsed - lastTick > 70 && progress < 0.9) {
          if (window.soundEngine) window.soundEngine.playTick();
          lastTick = elapsed;
        }

        if (progress < 1) {
          requestAnimationFrame(step);
        } else {
          // Finished rolling this reel
          reelEl.style.transform = 'translateY(0px)';
          this.populateReel(reelEl, finalSymbols);
          if (window.soundEngine) window.soundEngine.playReelStop(reelIndex);
          resolve();
        }
      };

      requestAnimationFrame(step);
    });
  }

  checkResults() {
    // 5 Paylines across 3x3 grid:
    // Line 0: Middle row [0,1], [1,1], [2,1]
    // Line 1: Top row [0,0], [1,0], [2,0]
    // Line 2: Bottom row [0,2], [1,2], [2,2]
    // Line 3: Diagonal top-left to bottom-right [0,0], [1,1], [2,2]
    // Line 4: Diagonal bottom-left to top-right [0,2], [1,1], [2,0]

    const paylines = [
      { name: 'Средняя линия', coords: [[0, 1], [1, 1], [2, 1]] },
      { name: 'Верхняя линия', coords: [[0, 0], [1, 0], [2, 0]] },
      { name: 'Нижняя линия', coords: [[0, 2], [1, 2], [2, 2]] },
      { name: 'Диагональ ↘', coords: [[0, 0], [1, 1], [2, 2]] },
      { name: 'Диагональ ↗', coords: [[0, 2], [1, 1], [2, 0]] }
    ];

    let totalWin = 0;
    let winningLines = [];
    let catnipCount = 0;

    // Check count of catnip across all visible symbols for fever
    for (let col = 0; col < 3; col++) {
      for (let row = 0; row < 3; row++) {
        if (this.grid[col][row] === 'catnip') catnipCount++;
      }
    }

    if (catnipCount > 0) {
      this.addFever(catnipCount * 12);
    }

    paylines.forEach(line => {
      const s0 = this.grid[line.coords[0][0]][line.coords[0][1]];
      const s1 = this.grid[line.coords[1][0]][line.coords[1][1]];
      const s2 = this.grid[line.coords[2][0]][line.coords[2][1]];

      // Check match: s0, s1, s2 all match or are 'boykisser' (Wild)
      const baseSym = (s0 !== 'boykisser') ? s0 : ((s1 !== 'boykisser') ? s1 : s2);
      const isMatch = [s0, s1, s2].every(s => s === baseSym || s === 'boykisser');

      if (isMatch) {
        const symObj = this.symbols.find(s => s.id === baseSym) || this.symbols[0];
        let payout = this.currentBet * symObj.mult;

        // Fever multiplier
        if (this.feverSpinsLeft > 0) {
          payout *= 3;
        }

        // Apply passive perks (e.g. from Gacha album)
        const perkBonus = 1 + (window.gameState.getPerkMultiplier('slotWin') || 0);
        payout = Math.round(payout * perkBonus);

        totalWin += payout;
        winningLines.push({ line, symObj, payout });

        // Highlight matching elements
        line.coords.forEach(([c, r]) => {
          const reelEl = this.reelEls[c];
          if (reelEl && reelEl.children[r]) {
            reelEl.children[r].classList.add('highlight');
          }
        });
      }
    });

    const payoutBanner = document.getElementById('payoutBanner');

    if (totalWin > 0) {
      window.gameState.modifyBalance(totalWin);
      this.addFever(Math.min(totalWin / 10, 25));

      const isJackpot = winningLines.some(w => w.symObj.id === 'boykisser') || totalWin >= this.currentBet * 25;

      if (isJackpot) {
        if (window.soundEngine) window.soundEngine.playJackpot();
        window.gameState.triggerJackpotModal('МЕГА ДЖЕКПОТ БОЙКИССЕРА!', `Ты выиграл невероятные +${totalWin.toLocaleString()} 🐾!`, totalWin);
        window.gameState.setMascotMood('jackpot');
        window.gameState.showMascotMessage('АААААА! МЕГА ДЖЕКПОТ! ТЫ САМЫЙ ЛУЧШИЙ В МИРЕ МАЛЬЧИК! 💖✨ฅ^•ﻌ•^ฅ', 'jackpot');
      } else {
        if (window.soundEngine) window.soundEngine.playWin();
        window.gameState.setMascotMood('love');
        window.gameState.showMascotMessage(`Урааа! Победили! +${totalWin} 🐾! Муррр~ :3`, 'happy');
      }

      if (payoutBanner) {
        payoutBanner.innerHTML = `<span style="color:var(--neon-gold)">ВЫИГРЫШ: <b>+${totalWin.toLocaleString()} 🐾</b>! Поздравляем! 🎉</span>`;
      }
    } else {
      window.gameState.setMascotMood('shy');
      if (payoutBanner) {
        payoutBanner.innerHTML = `<span>Эх, почти получилось! Давай еще разок~ 🐾</span>`;
      }
    }
  }

  addFever(amount) {
    if (this.feverSpinsLeft > 0) return; // already in fever
    this.feverProgress = Math.min(100, this.feverProgress + amount);
    this.updateFeverDisplay();

    if (this.feverProgress >= 100) {
      this.feverProgress = 0;
      this.feverSpinsLeft = 5;
      this.updateFeverDisplay();
      window.gameState.showMascotMessage('✨ РЕЖИМ ЛИХОРАДКИ АКТИВИРОВАН! 5 БЕСПЛАТНЫХ СПИНОВ С x3 МНОЖИТЕЛЕМ! ✨', 'love');
      if (window.soundEngine) window.soundEngine.playJackpot();
    }
  }

  updateFeverDisplay() {
    const fill = document.getElementById('feverFill');
    const badge = document.getElementById('feverBadge');

    if (fill) fill.style.width = `${this.feverProgress}%`;
    if (badge) {
      if (this.feverSpinsLeft > 0) {
        badge.classList.remove('hidden');
        badge.textContent = `✨ ЛИХОРАДКА: ОСТАЛОСЬ ${this.feverSpinsLeft} СПИНОВ (x3) ✨`;
      } else {
        badge.classList.add('hidden');
      }
    }
  }
}

window.SlotsGame = SlotsGame;
