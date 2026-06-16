/* ============================================================
   2048 PRO - Full Game Engine
   ============================================================ */

const GRID_SIZE = 4;
const REACTIONS = {
  64: 'Nice 😎', 128: 'Brooo 😹💥', 256: 'Madd 🥶🚀',
  512: 'Insane 🔥', 1024: 'Crazy 😳', 2048: 'LEGEND 👑',
  4096: 'Monster 😈', 8192: 'GOD MODE ⚡', 16384: 'IMPOSSIBLE 🤯'
};
const TILE_COLORS = {
  2: ['#eee4da','#776e65'], 4: ['#ede0c8','#776e65'], 8: ['#f2b179','#f9f6f2'],
  16: ['#f59563','#f9f6f2'], 32: ['#f67c5f','#f9f6f2'], 64: ['#f65e3b','#f9f6f2'],
  128: ['#edcf72','#f9f6f2'], 256: ['#edcc61','#f9f6f2'], 512: ['#edc850','#f9f6f2'],
  1024: ['#edc53f','#f9f6f2'], 2048: ['#edc22e','#f9f6f2'], 4096: ['#00cc33','#f9f6f2'],
  8192: ['#00aaff','#f9f6f2'], 16384: ['#ff44ff','#f9f6f2']
};

class Game2048 {
  constructor(opts = {}) {
    this.board = opts.board || this.emptyBoard();
    this.score = opts.score || 0;
    this.bestScore = opts.bestScore || 0;
    this.undoUsed = opts.undoUsed || false;
    this.prevBoard = null;
    this.prevScore = 0;
    this.moves = 0;
    this.merges = 0;
    this.comboCount = 0;
    this.longestCombo = 0;
    this.gameOver = false;
    this.won = false;
    this.winShown = false;
    this.muted = JSON.parse(localStorage.getItem('2048_muted') || 'false');
    this.volume = parseFloat(localStorage.getItem('2048_volume') || '0.6');
    this.theme = opts.theme || localStorage.getItem('2048_theme') || 'dark';
    this.startTime = Date.now();
    this.particles = [];
    this.animId = null;
    this.playTime = 0;
    this.sessionToken = opts.sessionToken || '';
    this.scoreMultiplier = parseInt(localStorage.getItem('2048_multiplier') || '1');
    this.scoreMultiplierExpiry = parseInt(localStorage.getItem('2048_multiplier_expiry') || '0');

    this.initDOM();
    this.initParticles();
    this.initInput();
    this.applyTheme(this.theme);
    if (this.isEmpty()) { this.addRandom(); this.addRandom(); }
    this.render();
    this.updateUI();
    this.startAutoSave();
    this.startTimer();
  }

  emptyBoard() {
    return Array(GRID_SIZE).fill(null).map(() => Array(GRID_SIZE).fill(0));
  }

  isEmpty() {
    return this.board.every(r => r.every(c => c === 0));
  }

  /* ---- DOM Setup ---- */
  initDOM() {
    this.gridEl = document.getElementById('grid-bg');
    this.tileLayer = document.getElementById('tile-layer');
    this.scoreEl = document.getElementById('score-disp');
    this.bestEl = document.getElementById('best-disp');
    this.reactionEl = document.getElementById('reaction');
    this.comboEl = document.getElementById('combo-disp');
    this.progressEl = document.getElementById('progress-fill');
    this.undoBtn = document.getElementById('undo-btn');
    this.muteBtn = document.getElementById('mute-btn');
    this.timerEl = document.getElementById('timer-disp');
    this.movesEl = document.getElementById('moves-disp');
    this.pCanvas = document.getElementById('particle-canvas');
    this.pCtx = this.pCanvas ? this.pCanvas.getContext('2d') : null;
    this._resizeCanvas();
    window.addEventListener('resize', () => { this._resizeCanvas(); this.render(); });
  }

  _resizeCanvas() {
    if (this.pCanvas) {
      this.pCanvas.width = window.innerWidth;
      this.pCanvas.height = window.innerHeight;
    }
  }

  /* ---- Particle System ---- */
  initParticles() {
    if (!this.pCtx) return;
    const animate = () => {
      this.pCtx.clearRect(0, 0, this.pCanvas.width, this.pCanvas.height);
      this.particles = this.particles.filter(p => {
        p.x += p.vx; p.y += p.vy; p.vy += 0.18; p.life -= p.decay;
        if (p.life <= 0) return false;
        this.pCtx.globalAlpha = p.life;
        this.pCtx.fillStyle = p.color;
        this.pCtx.beginPath();
        this.pCtx.arc(p.x, p.y, p.size * p.life, 0, Math.PI * 2);
        this.pCtx.fill();
        return true;
      });
      this.pCtx.globalAlpha = 1;
      this.animId = requestAnimationFrame(animate);
    };
    this.animId = requestAnimationFrame(animate);
  }

  spawnParticles(x, y, count, colors) {
    for (let i = 0; i < count; i++) {
      const angle = Math.random() * Math.PI * 2;
      const speed = 2.5 + Math.random() * 7;
      this.particles.push({
        x, y,
        vx: Math.cos(angle) * speed,
        vy: Math.sin(angle) * speed - 3,
        life: 1,
        decay: 0.018 + Math.random() * 0.022,
        size: 3 + Math.random() * 7,
        color: colors[Math.floor(Math.random() * colors.length)]
      });
    }
  }

  getTileCenter(row, col) {
    if (!this.gridEl) return { x: window.innerWidth / 2, y: window.innerHeight / 2 };
    const cells = this.gridEl.querySelectorAll('.cell-bg');
    const cell = cells[row * GRID_SIZE + col];
    if (!cell) return { x: window.innerWidth / 2, y: window.innerHeight / 2 };
    const r = cell.getBoundingClientRect();
    return { x: r.left + r.width / 2, y: r.top + r.height / 2 };
  }

  triggerEffect(val, row, col) {
    const pos = this.getTileCenter(row, col);
    if (val < 64) return;
    const effectMap = {
      64:   { count: 20, colors: ['#f5a623','#e94560','#fff'] },
      128:  { count: 30, colors: ['#f5a623','#fff','#ffcc00'] },
      256:  { count: 45, colors: ['#ff6600','#ff4400','#ffaa00','#fff'] },
      512:  { count: 60, colors: ['#4444ff','#8888ff','#ccccff','#fff'] },
      1024: { count: 80, colors: ['#f5a623','#fff','#ffdd44','#ff8800'] },
      2048: { count: 120, colors: ['#ffd700','#fff','#ffec8b','#f5a623','#ff0'] },
      4096: { count: 150, colors: ['#f0f','#0ff','#ff0','#f5a623','#fff','#0f0'] },
      8192: { count: 180, colors: ['#fff','#00ffff','#ff00ff','#ffff00','#f5a623'] },
      16384:{ count: 220, colors: ['#f0f','#0ff','#ff0','#0f0','#f00','#fff','#f5a623'] }
    };
    const key = Object.keys(effectMap).reverse().find(k => val >= parseInt(k));
    const eff = effectMap[key] || effectMap['64'];
    this.spawnParticles(pos.x, pos.y, eff.count, eff.colors);
    if (val >= 1024) this.shakeScreen();
    if (val >= 2048) setTimeout(() => this.triggerConfetti(), 200);
  }

  triggerConfetti() {
    const colors = ['#f5a623','#e94560','#2ecc71','#3498db','#9b59b6','#fff'];
    for (let i = 0; i < 8; i++) {
      setTimeout(() => {
        this.spawnParticles(
          Math.random() * window.innerWidth,
          window.innerHeight * 0.3,
          30,
          colors
        );
      }, i * 100);
    }
  }

  shakeScreen() {
    const body = document.body;
    body.style.transform = 'translateX(-8px)';
    setTimeout(() => body.style.transform = 'translateX(8px)', 60);
    setTimeout(() => body.style.transform = 'translateX(-5px)', 120);
    setTimeout(() => body.style.transform = 'translateX(3px)', 180);
    setTimeout(() => body.style.transform = '', 240);
    if (navigator.vibrate) navigator.vibrate([40, 20, 40]);
  }

  /* ---- Sound ---- */
  playSound(type) {
    if (this.muted) return;
    try {
      const ac = new (window.AudioContext || window.webkitAudioContext)();
      const g = ac.createGain();
      g.connect(ac.destination);
      g.gain.setValueAtTime(this.volume, ac.currentTime);
      const o = ac.createOscillator();
      o.connect(g);
      const sounds = {
        move:   () => { o.frequency.value = 180; o.type = 'sine'; g.gain.exponentialRampToValueAtTime(0.001, ac.currentTime + .08); },
        merge:  () => { o.frequency.value = 440; o.type = 'sine'; g.gain.exponentialRampToValueAtTime(0.001, ac.currentTime + .18); },
        big:    () => { o.type = 'sawtooth'; o.frequency.setValueAtTime(220, ac.currentTime); o.frequency.exponentialRampToValueAtTime(440, ac.currentTime + .2); g.gain.exponentialRampToValueAtTime(0.001, ac.currentTime + .35); },
        legend: () => { o.type = 'sine'; o.frequency.setValueAtTime(440, ac.currentTime); o.frequency.exponentialRampToValueAtTime(1760, ac.currentTime + .5); g.gain.exponentialRampToValueAtTime(0.001, ac.currentTime + .7); },
        gameover: () => { o.type = 'sawtooth'; o.frequency.setValueAtTime(440, ac.currentTime); o.frequency.exponentialRampToValueAtTime(110, ac.currentTime + .5); g.gain.exponentialRampToValueAtTime(0.001, ac.currentTime + .6); },
        win:    () => {
          [440,554,659,880].forEach((f, i) => {
            const o2 = ac.createOscillator(); const g2 = ac.createGain();
            o2.connect(g2); g2.connect(ac.destination);
            o2.frequency.value = f; g2.gain.setValueAtTime(0.2, ac.currentTime + i*.1);
            g2.gain.exponentialRampToValueAtTime(0.001, ac.currentTime + i*.1 + .3);
            o2.start(ac.currentTime + i*.1); o2.stop(ac.currentTime + i*.1 + .3);
          });
          return;
        }
      };
      if (sounds[type]) { sounds[type](); o.start(); o.stop(ac.currentTime + .8); }
    } catch(e) {}
  }

  /* ---- Input ---- */
  initInput() {
    document.addEventListener('keydown', e => {
      const dirMap = { ArrowLeft:'left', ArrowRight:'right', ArrowUp:'up', ArrowDown:'down',
                       a:'left', d:'right', w:'up', s:'down' };
      const dir = dirMap[e.key];
      if (dir) { e.preventDefault(); this.move(dir); }
    });

    let tx = 0, ty = 0;
    const area = document.getElementById('game-area');
    if (area) {
      area.addEventListener('touchstart', e => {
        tx = e.touches[0].clientX; ty = e.touches[0].clientY;
      }, { passive: true });
      area.addEventListener('touchend', e => {
        const dx = e.changedTouches[0].clientX - tx;
        const dy = e.changedTouches[0].clientY - ty;
        if (Math.abs(dx) < 10 && Math.abs(dy) < 10) return;
        if (Math.abs(dx) > Math.abs(dy)) this.move(dx > 0 ? 'right' : 'left');
        else this.move(dy > 0 ? 'down' : 'up');
      }, { passive: true });
    }
  }

  /* ---- Core Logic ---- */
  slideRow(row) {
    let arr = row.filter(x => x);
    let gained = 0, combos = 0, highMerge = 0;
    for (let i = 0; i < arr.length - 1; i++) {
      if (arr[i] === arr[i + 1]) {
        arr[i] *= 2;
        gained += arr[i];
        if (arr[i] > highMerge) highMerge = arr[i];
        arr.splice(i + 1, 1);
        combos++;
        this.merges++;
      }
    }
    while (arr.length < GRID_SIZE) arr.push(0);
    return { arr, gained, combos, highMerge };
  }

  move(dir) {
    if (this.gameOver) return;
    let moved = false, totalGained = 0, totalCombos = 0, highMerge = 0;
    const newBoard = this.board.map(r => [...r]);

    const process = (row) => {
      const { arr, gained, combos, highMerge: hm } = this.slideRow(row);
      totalGained += gained; totalCombos += combos;
      if (hm > highMerge) highMerge = hm;
      return arr;
    };

    for (let r = 0; r < GRID_SIZE; r++) {
      if (dir === 'left') {
        const res = process(newBoard[r]);
        if (JSON.stringify(res) !== JSON.stringify(newBoard[r])) moved = true;
        newBoard[r] = res;
      } else if (dir === 'right') {
        const res = process([...newBoard[r]].reverse()).reverse();
        if (JSON.stringify(res) !== JSON.stringify(newBoard[r])) moved = true;
        newBoard[r] = res;
      } else if (dir === 'up') {
        const col = newBoard.map(rr => rr[r]);
        const res = process(col);
        for (let i = 0; i < GRID_SIZE; i++) { if (newBoard[i][r] !== res[i]) moved = true; newBoard[i][r] = res[i]; }
      } else {
        const col = newBoard.map(rr => rr[r]).reverse();
        const res = process(col).reverse();
        for (let i = 0; i < GRID_SIZE; i++) { if (newBoard[i][r] !== res[i]) moved = true; newBoard[i][r] = res[i]; }
      }
    }

    if (!moved) { if (navigator.vibrate) navigator.vibrate(30); return; }

    this.prevBoard = this.board.map(r => [...r]);
    this.prevScore = this.score;
    this.board = newBoard;
    this.moves++;

    // Score with combo + multiplier
    const comboMult = totalCombos >= 8 ? 5 : totalCombos >= 5 ? 3 : totalCombos >= 3 ? 2 : 1;
    const activeMult = (Date.now() < this.scoreMultiplierExpiry) ? this.scoreMultiplier : 1;
    this.score += totalGained * comboMult * activeMult;

    if (this.score > this.bestScore) {
      this.bestScore = this.score;
      localStorage.setItem('2048_best', this.bestScore);
    }

    if (totalCombos > 0) {
      this.comboCount += totalCombos;
      if (this.comboCount > this.longestCombo) this.longestCombo = this.comboCount;
      this.showReaction(highMerge);
      this.showCombo(this.comboCount, comboMult);
      this.playSound(highMerge >= 2048 ? 'legend' : highMerge >= 64 ? 'big' : 'merge');
      // Find merge position for particles
      const flatIdx = newBoard.flat().indexOf(highMerge);
      if (flatIdx >= 0) this.triggerEffect(highMerge, Math.floor(flatIdx/GRID_SIZE), flatIdx%GRID_SIZE);
      if (!this.won && highMerge >= 2048) { this.won = true; this.showWin(); }
    } else {
      this.comboCount = 0;
      this.playSound('move');
    }

    const newCell = this.addRandom();
    this.render(newCell);
    this.updateUI();

    if (!this.canMove()) {
      this.gameOver = true;
      this.playSound('gameover');
      setTimeout(() => this.showGameOver(), 400);
    }
  }

  addRandom() {
    const empty = [];
    for (let r = 0; r < GRID_SIZE; r++)
      for (let c = 0; c < GRID_SIZE; c++)
        if (!this.board[r][c]) empty.push([r, c]);
    if (!empty.length) return null;
    const [r, c] = empty[Math.floor(Math.random() * empty.length)];
    this.board[r][c] = Math.random() < 0.9 ? 2 : 4;
    return [r, c];
  }

  canMove() {
    for (let r = 0; r < GRID_SIZE; r++)
      for (let c = 0; c < GRID_SIZE; c++) {
        if (!this.board[r][c]) return true;
        if (c < GRID_SIZE - 1 && this.board[r][c] === this.board[r][c+1]) return true;
        if (r < GRID_SIZE - 1 && this.board[r][c] === this.board[r+1][c]) return true;
      }
    return false;
  }

  maxTile() {
    return Math.max(...this.board.flat());
  }

  /* ---- Render ---- */
  render(newCell) {
    if (!this.tileLayer || !this.gridEl) return;
    this.tileLayer.innerHTML = '';
    const gameArea = document.getElementById('game-area');
    const cells = this.gridEl.querySelectorAll('.cell-bg');
    const gaRect = gameArea ? gameArea.getBoundingClientRect() : { left: 0, top: 0 };

    for (let r = 0; r < GRID_SIZE; r++) {
      for (let c = 0; c < GRID_SIZE; c++) {
        const v = this.board[r][c];
        if (!v) continue;
        const cell = cells[r * GRID_SIZE + c];
        if (!cell) continue;
        const cr = cell.getBoundingClientRect();
        const left = cr.left - gaRect.left;
        const top = cr.top - gaRect.top;
        const w = cr.width, h = cr.height;
        const colors = TILE_COLORS[v] || ['#3d3d8a', '#f9f6f2'];
        const fontSize = v >= 16384 ? w*.16 : v >= 1024 ? w*.20 : v >= 100 ? w*.24 : w*.30;
        const tile = document.createElement('div');
        tile.className = 'tile' + (newCell && newCell[0]===r && newCell[1]===c ? ' tile-new' : '');
        tile.style.cssText = `left:${left}px;top:${top}px;width:${w}px;height:${h}px;background:${colors[0]};color:${colors[1]};font-size:${fontSize}px;`;
        tile.textContent = v >= 1000 ? (v >= 10000 ? v.toString() : v.toString()) : v;
        // Glow on rare tiles
        if (v >= 2048) tile.style.boxShadow = `0 0 20px ${colors[0]}88, 0 0 40px ${colors[0]}44`;
        this.tileLayer.appendChild(tile);
      }
    }
  }

  /* ---- UI Updates ---- */
  updateUI() {
    if (this.scoreEl) { this.scoreEl.textContent = this.score.toLocaleString(); this.scoreEl.classList.add('score-bump'); setTimeout(() => this.scoreEl.classList.remove('score-bump'), 200); }
    if (this.bestEl) this.bestEl.textContent = this.bestScore.toLocaleString();
    if (this.progressEl) {
      const max = this.maxTile();
      const pct = Math.min(100, (Math.log2(Math.max(max, 2)) / Math.log2(2048)) * 100);
      this.progressEl.style.width = pct + '%';
    }
    if (this.movesEl) this.movesEl.textContent = this.moves;
    if (this.undoBtn) {
      const canUndo = !this.undoUsed && this.prevBoard;
      this.undoBtn.disabled = !canUndo;
      this.undoBtn.style.opacity = canUndo ? '1' : '.4';
    }
    if (this.muteBtn) this.muteBtn.textContent = this.muted ? '🔇' : '🔊';
  }

  showReaction(val) {
    const text = REACTIONS[val] || (val > 16384 ? '🌌 GODLIKE' : null);
    if (!text || !this.reactionEl) return;
    this.reactionEl.textContent = text;
    this.reactionEl.style.animation = 'none';
    this.reactionEl.offsetHeight;
    this.reactionEl.style.animation = 'floatUp 1.1s ease forwards';
  }

  showCombo(count, mult) {
    if (!this.comboEl || count < 3) return;
    this.comboEl.textContent = `COMBO ×${mult}! 🔥`;
    this.comboEl.style.animation = 'none';
    this.comboEl.offsetHeight;
    this.comboEl.style.animation = 'comboAnim .9s ease forwards';
  }

  /* ---- Overlays ---- */
  showWin() {
    if (this.winShown) return;
    this.winShown = true;
    this.playSound('win');
    this.triggerConfetti();
    this.showOverlay('🏆 YOU WIN!', 'You reached 2048! Keep going for a higher score!', true);
  }

  showGameOver() {
    this.submitScore();
    this.showOverlay('💀 Game Over', `Final Score: ${this.score.toLocaleString()} | Best Tile: ${this.maxTile()}`, false);
  }

  showOverlay(title, subtitle, canContinue) {
    const overlay = document.getElementById('msg-overlay');
    if (!overlay) return;
    document.getElementById('msg-title').textContent = title;
    document.getElementById('msg-sub').textContent = subtitle;
    const contBtn = document.getElementById('continue-btn');
    if (contBtn) contBtn.style.display = canContinue ? 'block' : 'none';
    overlay.style.display = 'flex';
  }

  /* ---- Undo ---- */
  undo() {
    if (this.undoUsed || !this.prevBoard) return;
    this.board = this.prevBoard.map(r => [...r]);
    this.score = this.prevScore;
    this.undoUsed = true;
    this.moves++;
    this.render();
    this.updateUI();
    this.playSound('move');
  }

  /* ---- New Game ---- */
  newGame() {
    this.submitScore();
    this.board = this.emptyBoard();
    this.score = 0; this.moves = 0; this.merges = 0;
    this.comboCount = 0; this.longestCombo = 0;
    this.undoUsed = false; this.prevBoard = null; this.gameOver = false;
    this.won = false; this.winShown = false;
    this.startTime = Date.now(); this.playTime = 0;
    this.addRandom(); this.addRandom();
    this.render(); this.updateUI();
    const overlay = document.getElementById('msg-overlay');
    if (overlay) overlay.style.display = 'none';
  }

  /* ---- Timer ---- */
  startTimer() {
    setInterval(() => {
      if (!this.gameOver) {
        this.playTime = Math.floor((Date.now() - this.startTime) / 1000);
        if (this.timerEl) {
          const m = Math.floor(this.playTime / 60);
          const s = this.playTime % 60;
          this.timerEl.textContent = `${m}:${s.toString().padStart(2,'0')}`;
        }
      }
    }, 1000);
  }

  /* ---- Auto Save ---- */
  startAutoSave() {
    setInterval(() => this.saveGame(), 15000);
    window.addEventListener('beforeunload', () => this.saveGame());
  }

  saveGame() {
    if (!window.GAME_CSRF) return;
    fetch('/game/save/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-CSRFToken': window.GAME_CSRF },
      body: JSON.stringify({
        board: this.board, score: this.score,
        undo_used: this.undoUsed, session_token: this.sessionToken
      })
    }).catch(() => {});
    // Local backup
    localStorage.setItem('2048_backup', JSON.stringify({ board: this.board, score: this.score }));
  }

  submitScore() {
    if (!window.GAME_CSRF || this.score === 0) return;
    fetch('/game/submit/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-CSRFToken': window.GAME_CSRF },
      body: JSON.stringify({
        score: this.score, board: this.board,
        moves: this.moves, merges: this.merges,
        highest_tile: this.maxTile(),
        longest_combo: this.longestCombo,
        play_time: this.playTime,
        session_token: this.sessionToken
      })
    }).then(r => r.json()).then(data => {
      if (data.coins_earned > 0) {
        this.showNotification(`🪙 +${data.coins_earned} coins earned!`);
        const coinEl = document.getElementById('header-coins');
        if (coinEl) coinEl.textContent = data.total_coins;
      }
      if (data.new_achievements?.length) {
        data.new_achievements.forEach(a => {
          setTimeout(() => this.showNotification(`🏅 Achievement: ${a}!`), 500);
        });
      }
    }).catch(() => {});
  }

  /* ---- Theme ---- */
  applyTheme(theme) {
    this.theme = theme;
    document.documentElement.setAttribute('data-theme', theme);
    localStorage.setItem('2048_theme', theme);
    fetch('/api/settings/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-CSRFToken': window.GAME_CSRF },
      body: JSON.stringify({ theme })
    }).catch(() => {});
  }

  /* ---- Mute ---- */
  toggleMute() {
    this.muted = !this.muted;
    localStorage.setItem('2048_muted', this.muted);
    this.updateUI();
  }

  /* ---- Notifications ---- */
  showNotification(text, duration = 2500) {
    const n = document.createElement('div');
    n.className = 'game-notif';
    n.textContent = text;
    document.body.appendChild(n);
    setTimeout(() => n.classList.add('show'), 10);
    setTimeout(() => { n.classList.remove('show'); setTimeout(() => n.remove(), 400); }, duration);
  }

  /* ---- Share ---- */
  share() {
    const text = `I scored ${this.score.toLocaleString()} in 2048 PRO! 🎮 My best tile: ${this.maxTile()} 🏆\nPlay & Earn at ${window.SITE_URL}`;
    if (navigator.share) {
      navigator.share({ title: '2048 Pro', text, url: window.SITE_URL }).catch(() => {});
    } else {
      navigator.clipboard.writeText(text).then(() => this.showNotification('📋 Score copied! Share it!'));
    }
  }
}

// Global instance
let game;
document.addEventListener('DOMContentLoaded', () => {
  const initData = window.GAME_INIT_DATA || {};
  game = new Game2048({
    board: initData.board || null,
    score: initData.score || 0,
    bestScore: parseInt(localStorage.getItem('2048_best') || initData.bestScore || '0'),
    undoUsed: initData.undoUsed || false,
    theme: initData.theme || 'dark',
    sessionToken: initData.sessionToken || ''
  });
  window.game = game;
});
