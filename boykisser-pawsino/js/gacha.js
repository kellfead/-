/* ==========================================================================
   Boykisser: Neon Pawsino - Gacha & Card Album Controller
   Collectible cards with distinct vector skins and passive perks
   ========================================================================== */

class GachaSystem {
  constructor() {
    this.cards = [
      {
        id: 'classic',
        name: 'Классический Пушистик',
        rarity: 'common',
        skin: 'classic',
        mood: 'happy',
        desc: '+5% к выигрышам в слотах',
        perkType: 'slotWin',
        perkVal: 0.05
      },
      {
        id: 'shy',
        name: 'Смущённый Котёнок',
        rarity: 'common',
        skin: 'classic',
        mood: 'shy',
        desc: '+1 🐾/сек к пассивному доходу',
        perkType: 'passiveRate',
        perkVal: 1
      },
      {
        id: 'strawberry',
        name: 'Клубничный Фембой',
        rarity: 'common',
        skin: 'strawberry',
        mood: 'wink',
        desc: '+5% к призам в скретч-билетах',
        perkType: 'scratchWin',
        perkVal: 0.05
      },
      {
        id: 'smug',
        name: 'Хитрый Мурлыка',
        rarity: 'common',
        skin: 'classic',
        mood: 'smug',
        desc: '+5% к множителям в Плинко',
        perkType: 'plinkoWin',
        perkVal: 0.05
      },
      {
        id: 'gamer',
        name: 'Кибер-Геймер 2077',
        rarity: 'rare',
        skin: 'gamer',
        mood: 'wink',
        desc: '+15% к скорости накопления Fever',
        perkType: 'feverSpeed',
        perkVal: 0.15
      },
      {
        id: 'wizard',
        name: 'Магический Чародей',
        rarity: 'rare',
        skin: 'wizard',
        mood: 'happy',
        desc: '+2 🐾/сек к пассивному доходу',
        perkType: 'passiveRate',
        perkVal: 2
      },
      {
        id: 'devil',
        name: 'Игривый Чертёнок',
        rarity: 'rare',
        skin: 'devil',
        mood: 'smug',
        desc: '+10% к выигрышам в слотах',
        perkType: 'slotWin',
        perkVal: 0.10
      },
      {
        id: 'love',
        name: 'Влюбчивый Целовака',
        rarity: 'rare',
        skin: 'classic',
        mood: 'love',
        desc: '+10% к отскокам в Плинко',
        perkType: 'plinkoWin',
        perkVal: 0.10
      },
      {
        id: 'maid',
        name: 'Бойкиссер-Горничная',
        rarity: 'epic',
        skin: 'maid',
        mood: 'love',
        desc: '+15% ко ВСЕМ выигрышам лаунжа!',
        perkType: 'allWins',
        perkVal: 0.15
      },
      {
        id: 'vampire',
        name: 'Ночной Вампирчик',
        rarity: 'epic',
        skin: 'vampire',
        mood: 'wink',
        desc: '+4 🐾/сек к пассивному доходу',
        perkType: 'passiveRate',
        perkVal: 4
      },
      {
        id: 'angel',
        name: 'Ангельские Лапки',
        rarity: 'legendary',
        skin: 'angel',
        mood: 'jackpot',
        desc: '+25% к шансу Джекпотов во всех играх!',
        perkType: 'jackpotChance',
        perkVal: 0.25
      },
      {
        id: 'king',
        name: 'Золотой Король Лапок',
        rarity: 'legendary',
        skin: 'king',
        mood: 'happy',
        desc: '+50% к пассивному доходу и +15% к балансу!',
        perkType: 'passiveRate',
        perkVal: 6
      }
    ];

    this.unlockedCardIds = new Set();
    this.initDOM();
  }

  initDOM() {
    const btnPull1 = document.getElementById('btnPull1');
    const btnPull5 = document.getElementById('btnPull5');
    const btnCloseGacha = document.getElementById('btnCloseGacha');

    if (btnPull1) {
      btnPull1.addEventListener('click', () => this.pullGacha(1, 250));
    }
    if (btnPull5) {
      btnPull5.addEventListener('click', () => this.pullGacha(5, 1150));
    }
    if (btnCloseGacha) {
      btnCloseGacha.addEventListener('click', () => {
        const modal = document.getElementById('gachaModal');
        if (modal) modal.classList.add('hidden');
        if (window.soundEngine) window.soundEngine.playBoop();
      });
    }
  }

  loadState(savedUnlockedIds) {
    if (Array.isArray(savedUnlockedIds)) {
      this.unlockedCardIds = new Set(savedUnlockedIds);
    } else {
      // Default give the classic card
      this.unlockedCardIds.add('classic');
    }
    this.renderGallery();
    this.updatePerkSummary();
  }

  pullGacha(count = 1, cost = 250) {
    if (window.gameState.balance < cost) {
      window.gameState.showMascotMessage('Не хватает лапко-коинов для крутки капсульного автомата! Погладь меня сверху! :3', 'pout');
      return;
    }

    window.gameState.modifyBalance(-cost);
    if (window.soundEngine) window.soundEngine.playCapsulePop();

    const results = [];
    for (let i = 0; i < count; i++) {
      results.push(this.drawCard());
    }

    this.showGachaReveal(results);
    this.renderGallery();
    this.updatePerkSummary();
    window.gameState.saveGame();
  }

  drawCard() {
    // Rarity rolls:
    // Common: 50%, Rare: 30%, Epic: 15%, Legendary: 5%
    const roll = Math.random() * 100;
    let targetRarity = 'common';
    if (roll < 5) targetRarity = 'legendary';
    else if (roll < 20) targetRarity = 'epic';
    else if (roll < 50) targetRarity = 'rare';
    else targetRarity = 'common';

    const pool = this.cards.filter(c => c.rarity === targetRarity);
    const chosen = pool[Math.floor(Math.random() * pool.length)];

    const isNew = !this.unlockedCardIds.has(chosen.id);
    this.unlockedCardIds.add(chosen.id);

    // Duplicate compensation
    let dupeCoins = 0;
    if (!isNew) {
      dupeCoins = chosen.rarity === 'legendary' ? 1200 : (chosen.rarity === 'epic' ? 500 : (chosen.rarity === 'rare' ? 200 : 80));
      window.gameState.modifyBalance(dupeCoins);
    }

    return { card: chosen, isNew, dupeCoins };
  }

  showGachaReveal(results) {
    const modal = document.getElementById('gachaModal');
    const container = document.getElementById('revealedCardsList');
    if (!modal || !container) return;

    container.innerHTML = '';

    results.forEach(({ card, isNew, dupeCoins }) => {
      const cardEl = document.createElement('div');
      cardEl.className = `gacha-card-item rarity-${card.rarity}`;
      cardEl.style.minWidth = '160px';

      const canvas = document.createElement('canvas');
      canvas.width = 90;
      canvas.height = 90;
      const ctx = canvas.getContext('2d');
      BoykisserRenderer.draw(ctx, 45, 45, 80, { mood: card.mood, skin: card.skin });

      cardEl.innerHTML = `
        <div class="card-avatar-wrap"></div>
        <div class="card-name">${card.name}</div>
        <span class="card-rarity rarity-${card.rarity}">${this.getRarityLabel(card.rarity)}</span>
        <div class="card-perk">${card.desc}</div>
        ${isNew ? '<div style="color:var(--neon-pink);font-weight:900;margin-top:6px;">✨ НОВАЯ КАРТА! ✨</div>' : `<div style="color:var(--neon-lavender);font-size:0.75rem;margin-top:6px;">Повтор (+${dupeCoins}🐾)</div>`}
      `;
      cardEl.querySelector('.card-avatar-wrap').appendChild(canvas);
      container.appendChild(cardEl);
    });

    modal.classList.remove('hidden');

    const hasLegendary = results.some(r => r.card.rarity === 'legendary');
    if (hasLegendary) {
      if (window.soundEngine) window.soundEngine.playJackpot();
      window.gameState.showMascotMessage('ОГОГОГО! ТЫ ВЫБИЛ ЛЕГЕНДАРНУЮ КАРТУ БОЙКИССЕРА! СУПЕР ВЕЗЕНИЕ! 💖✨ฅ^•ﻌ•^ฅ', 'jackpot');
    } else {
      if (window.soundEngine) window.soundEngine.playWin();
      window.gameState.showMascotMessage('Ура, новая карточка добавлена в твой альбом! Поздравляю~ :3', 'happy');
    }
  }

  renderGallery() {
    const galleryEl = document.getElementById('cardsGallery');
    const countEl = document.getElementById('collectedCount');
    const badgeEl = document.getElementById('gachaBadge');

    if (!galleryEl) return;
    galleryEl.innerHTML = '';

    let unlockedCount = 0;

    this.cards.forEach(card => {
      const isUnlocked = this.unlockedCardIds.has(card.id);
      if (isUnlocked) unlockedCount++;

      const div = document.createElement('div');
      div.className = `gacha-card-item ${isUnlocked ? '' : 'locked'}`;

      const canvas = document.createElement('canvas');
      canvas.width = 90;
      canvas.height = 90;
      const ctx = canvas.getContext('2d');

      BoykisserRenderer.draw(ctx, 45, 45, 80, {
        mood: isUnlocked ? card.mood : 'shy',
        skin: card.skin
      });

      div.innerHTML = `
        <div class="card-avatar-wrap"></div>
        <div class="card-name">${isUnlocked ? card.name : '???'}</div>
        <span class="card-rarity rarity-${card.rarity}">${this.getRarityLabel(card.rarity)}</span>
        <div class="card-perk">${isUnlocked ? card.desc : 'Открой в капсульном автомате!'}</div>
      `;

      div.querySelector('.card-avatar-wrap').appendChild(canvas);
      galleryEl.appendChild(div);
    });

    if (countEl) countEl.textContent = unlockedCount;
    if (badgeEl) badgeEl.textContent = `${unlockedCount}/${this.cards.length}`;
  }

  updatePerkSummary() {
    const summaryEl = document.getElementById('totalPerkSummary');
    if (!summaryEl) return;

    let totalBonus = 0;
    this.cards.forEach(card => {
      if (this.unlockedCardIds.has(card.id)) {
        if (card.perkType === 'allWins' || card.perkType === 'slotWin' || card.perkType === 'plinkoWin') {
          totalBonus += Math.round(card.perkVal * 100);
        }
      }
    });

    summaryEl.textContent = `Бонус удачи к играм: +${totalBonus}%`;
  }

  getRarityLabel(rarity) {
    switch (rarity) {
      case 'common': return 'Обычная';
      case 'rare': return 'Редкая ✨';
      case 'epic': return 'Эпическая 💖';
      case 'legendary': return 'ЛЕГЕНДАРНАЯ 👑';
      default: return rarity;
    }
  }

  getPerkValue(type) {
    let total = 0;
    this.cards.forEach(card => {
      if (this.unlockedCardIds.has(card.id)) {
        if (card.perkType === type || (card.perkType === 'allWins' && type.includes('Win'))) {
          total += card.perkVal;
        }
      }
    });
    return total;
  }
}

window.GachaSystem = GachaSystem;
