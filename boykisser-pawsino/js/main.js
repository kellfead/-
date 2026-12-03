/* ==========================================================================
   Boykisser: Neon Pawsino - Main State & Controller
   Manages Balance, Upgrades, Mascot Animation, Ambient Canvas, & Tabs
   ========================================================================== */

class GameState {
  constructor() {
    this.balance = 1000;
    this.basePassiveRate = 2;
    this.petBonus = 150;
    this.upgrades = {
      milkBowl: { level: 0, cost: 200, name: 'Мисочка тёплого молока', desc: '+2 🐾/сек к пассивному доходу', icon: '🥛' },
      softPaws: { level: 0, cost: 350, name: 'Мягкие пушистые лапки', desc: '+50 🐾 к каждому поглаживанию', icon: '🐾' },
      neonClover: { level: 0, cost: 600, name: 'Неоновый клевер удачи', desc: '+5% ко всем выигрышам', icon: '🍀' },
      magnetPegs: { level: 0, cost: 1000, name: 'Магнитные штырьки', desc: '+10% к отскокам в щедрые лунки', icon: '🧲' },
      superFever: { level: 0, cost: 1800, name: 'Сверх-лихорадка', desc: '+2 бесплатных спина в Fever', icon: '🔥' }
    };

    this.currentMood = 'happy';
    this.currentSkin = 'classic';
    this.moodTimeout = null;

    // Subsystems
    this.gacha = null;
    this.slots = null;
    this.plinko = null;
    this.scratch = null;

    this.init();
  }

  init() {
    this.loadGame();

    // Instantiate Subsystems
    this.gacha = new GachaSystem();
    this.gacha.loadState(this.savedGachaCards);
    this.slots = new SlotsGame();
    this.plinko = new PlinkoGame();
    this.scratch = new ScratchGame();

    this.initDOM();
    this.initAmbientCanvas();
    this.initMascotAnimation();
    this.startPassiveIncome();
    this.updateUI();
  }

  initDOM() {
    // Sound Toggle & first audio unlock
    const btnSound = document.getElementById('btnSoundToggle');
    if (btnSound) {
      btnSound.addEventListener('click', () => {
        if (window.soundEngine) {
          if (!window.soundEngine.ctx) window.soundEngine.init();
          const isEnabled = window.soundEngine.toggle();
          btnSound.textContent = isEnabled ? '🔊' : '🔇';
          btnSound.classList.toggle('muted', !isEnabled);
        }
      });
    }

    // Audio context resume on first user interaction
    const unlockAudio = () => {
      if (window.soundEngine && !window.soundEngine.ctx) {
        window.soundEngine.init();
      }
      window.removeEventListener('click', unlockAudio);
      window.removeEventListener('keydown', unlockAudio);
    };
    window.addEventListener('click', unlockAudio);
    window.addEventListener('keydown', unlockAudio);

    // Free Coins "Погладить котика"
    const btnFree = document.getElementById('btnFreeCoins');
    if (btnFree) {
      btnFree.addEventListener('click', (e) => {
        const bonus = this.petBonus + (this.upgrades.softPaws.level * 50);
        this.modifyBalance(bonus);
        this.setMascotMood('love', 2500);
        this.showMascotMessage('Мурррр~ Спасибо за ласку, хозяин! Держи монетки! :3 🐾💖', 'love');
        if (window.soundEngine) window.soundEngine.playBoop();

        // Button wiggle
        btnFree.style.transform = 'scale(0.92)';
        setTimeout(() => btnFree.style.transform = '', 150);

        this.spawnFloatingCoin(e.clientX, e.clientY, `+${bonus} 🐾`);
      });
    }

    // Tab Navigation
    const tabBtns = document.querySelectorAll('.tab-btn');
    const tabPanes = document.querySelectorAll('.tab-pane');
    tabBtns.forEach(btn => {
      btn.addEventListener('click', () => {
        const targetTab = btn.dataset.tab;
        tabBtns.forEach(b => b.classList.remove('active'));
        tabPanes.forEach(p => p.classList.remove('active'));

        btn.classList.add('active');
        const targetPane = document.getElementById(`tab-${targetTab}`);
        if (targetPane) targetPane.classList.add('active');

        if (window.soundEngine) window.soundEngine.playBoop();
      });
    });

    // Jackpot Modal Claim
    const btnClaim = document.getElementById('btnClaimJackpot');
    if (btnClaim) {
      btnClaim.addEventListener('click', () => {
        const modal = document.getElementById('jackpotModal');
        if (modal) modal.classList.add('hidden');
        if (window.soundEngine) window.soundEngine.playWin();
      });
    }

    // Render Shop Upgrades
    this.renderShop();
  }

  modifyBalance(amount) {
    this.balance = Math.max(0, this.balance + amount);
    this.updateUI();
    this.saveGame();
  }

  getPerkMultiplier(type) {
    let bonus = 0;
    if (this.gacha) {
      bonus += this.gacha.getPerkValue(type);
    }
    if (this.upgrades.neonClover && this.upgrades.neonClover.level > 0) {
      bonus += this.upgrades.neonClover.level * 0.05;
    }
    return bonus;
  }

  getPassiveRate() {
    let rate = this.basePassiveRate + (this.upgrades.milkBowl.level * 2);
    if (this.gacha) {
      rate += this.gacha.getPerkValue('passiveRate');
    }
    return rate;
  }

  startPassiveIncome() {
    setInterval(() => {
      const rate = this.getPassiveRate();
      if (rate > 0) {
        this.modifyBalance(rate);
      }
    }, 1000);
  }

  updateUI() {
    const balEl = document.getElementById('playerBalance');
    const rateEl = document.getElementById('passiveIncomeRate');

    if (balEl) balEl.textContent = this.balance.toLocaleString();
    if (rateEl) rateEl.textContent = this.getPassiveRate();

    this.renderShop();
  }

  renderShop() {
    const gridEl = document.getElementById('shopGrid');
    if (!gridEl) return;
    gridEl.innerHTML = '';

    Object.entries(this.upgrades).forEach(([id, up]) => {
      const canAfford = this.balance >= up.cost;
      const card = document.createElement('div');
      card.className = 'shop-item-card';
      card.innerHTML = `
        <div class="shop-item-header">
          <span class="shop-item-icon">${up.icon}</span>
          <div>
            <div class="shop-item-title">${up.name}</div>
            <div class="shop-item-level">Уровень ${up.level}</div>
          </div>
        </div>
        <div class="shop-item-desc">${up.desc}</div>
        <button class="btn-buy-upgrade" ${canAfford ? '' : 'disabled'}>
          <span>УЛУЧШИТЬ</span>
          <span>${up.cost.toLocaleString()} 🐾</span>
        </button>
      `;

      card.querySelector('.btn-buy-upgrade').addEventListener('click', () => {
        if (this.balance >= up.cost) {
          this.modifyBalance(-up.cost);
          up.level++;
          up.cost = Math.round(up.cost * 1.6);
          if (window.soundEngine) window.soundEngine.playWin();
          this.showMascotMessage(`Улучшение «${up.name}» прокачано! Мурр, ты становишься сильнее! ✨`, 'happy');
          this.updateUI();
          this.saveGame();
        }
      });

      gridEl.appendChild(card);
    });
  }

  // Mascot Emotion & Speech
  setMascotMood(mood, duration = 3000) {
    this.currentMood = mood;
    if (this.moodTimeout) clearTimeout(this.moodTimeout);
    if (duration > 0) {
      this.moodTimeout = setTimeout(() => {
        this.currentMood = 'happy';
      }, duration);
    }
  }

  showMascotMessage(text, mood = null) {
    const bubble = document.getElementById('mascotBubble');
    if (bubble) {
      bubble.textContent = `«${text}»`;
      bubble.style.animation = 'none';
      bubble.offsetHeight; // trigger reflow
      bubble.style.animation = 'popIn 0.3s cubic-bezier(0.175, 0.885, 0.32, 1.275)';
    }
    if (mood) this.setMascotMood(mood);
  }

  triggerJackpotModal(title, sub, amount) {
    const modal = document.getElementById('jackpotModal');
    const titleEl = document.getElementById('jackpotTitle');
    const subEl = document.getElementById('jackpotSub');
    const amountEl = document.getElementById('jackpotAmount');

    if (titleEl) titleEl.textContent = title;
    if (subEl) subEl.textContent = sub;
    if (amountEl) amountEl.textContent = `+${amount.toLocaleString()} 🐾`;
    if (modal) modal.classList.remove('hidden');
  }

  spawnFloatingCoin(x, y, text) {
    const span = document.createElement('span');
    span.className = 'floating-text';
    span.textContent = text;
    span.style.left = `${x - 20}px`;
    span.style.top = `${y - 20}px`;
    document.body.appendChild(span);
    setTimeout(() => span.remove(), 800);
  }

  // Mascot Canvas Live Loop
  initMascotAnimation() {
    const canvas = document.getElementById('mascotCanvas');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');

    const animateMascot = (time) => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      BoykisserRenderer.draw(ctx, canvas.width / 2, canvas.height / 2, 78, {
        mood: this.currentMood,
        skin: this.currentSkin,
        time
      });
      requestAnimationFrame(animateMascot);
    };
    requestAnimationFrame(animateMascot);
  }

  // Ambient Particles Background Canvas
  initAmbientCanvas() {
    const canvas = document.getElementById('ambientCanvas');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');

    const resize = () => {
      canvas.width = window.innerWidth;
      canvas.height = window.innerHeight;
    };
    window.addEventListener('resize', resize);
    resize();

    const particles = [];
    for (let i = 0; i < 35; i++) {
      particles.push({
        x: Math.random() * canvas.width,
        y: Math.random() * canvas.height,
        size: Math.random() * 12 + 6,
        speedY: Math.random() * 0.4 + 0.2,
        speedX: (Math.random() - 0.5) * 0.3,
        alpha: Math.random() * 0.3 + 0.1,
        isHeart: Math.random() < 0.6
      });
    }

    const animateAmbient = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);

      for (const p of particles) {
        p.y -= p.speedY;
        p.x += p.speedX;

        if (p.y < -20) {
          p.y = canvas.height + 20;
          p.x = Math.random() * canvas.width;
        }

        ctx.fillStyle = `rgba(255, 42, 133, ${p.alpha})`;
        ctx.font = `${p.size}px Arial`;
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(p.isHeart ? '♥' : '✦', p.x, p.y);
      }

      requestAnimationFrame(animateAmbient);
    };
    requestAnimationFrame(animateAmbient);
  }

  // LocalStorage Save & Load
  saveGame() {
    const data = {
      balance: this.balance,
      upgrades: this.upgrades,
      unlockedCards: Array.from(this.gacha ? this.gacha.unlockedCardIds : ['classic'])
    };
    try {
      localStorage.setItem('boykisser_pawsino_save', JSON.stringify(data));
    } catch (e) {
      console.warn('Could not save game state to localStorage:', e);
    }
  }

  loadGame() {
    try {
      const raw = localStorage.getItem('boykisser_pawsino_save');
      if (raw) {
        const data = JSON.parse(raw);
        if (typeof data.balance === 'number') this.balance = data.balance;
        if (data.upgrades) {
          Object.keys(data.upgrades).forEach(k => {
            if (this.upgrades[k]) {
              this.upgrades[k].level = data.upgrades[k].level || 0;
              this.upgrades[k].cost = data.upgrades[k].cost || this.upgrades[k].cost;
            }
          });
        }
        if (Array.isArray(data.unlockedCards)) {
          this.savedGachaCards = data.unlockedCards;
        }
      }
    } catch (e) {
      console.warn('Could not load game state from localStorage:', e);
    }
  }
}

// Bootstrap once DOM ready
window.addEventListener('DOMContentLoaded', () => {
  window.gameState = new GameState();
});
