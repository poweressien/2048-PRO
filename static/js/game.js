/* ============================================================
   2048 PRO — Game Engine v2
   ============================================================ */
'use strict';

const GRID = 4;

const REACTIONS = {
  64: 'Nice.', 128: 'Getting hot.', 256: 'Solid move.',
  512: 'Insane.', 1024: 'Cracked.', 2048: 'Legend.',
  4096: 'Monster.', 8192: 'God mode.', 16384: 'Impossible.'
};

const TILE_COLORS = {
  2:     ['#1e1e26','#9090a0'],
  4:     ['#252530','#a0a0b8'],
  8:     ['#2a1f12','#d4a843'],
  16:    ['#2a1510','#e07040'],
  32:    ['#2a1010','#e05252'],
  64:    ['#1a1030','#7c6af0'],
  128:   ['#101f30','#4a90d0'],
  256:   ['#0f2820','#3ecf8e'],
  512:   ['#20100f','#e05252'],
  1024:  ['#1a0f28','#a78bfa'],
  2048:  ['#201500','#d4a843'],
  4096:  ['#001a10','#3ecf8e'],
  8192:  ['#1a0020','#c084fc'],
  16384: ['#1a1000','#facc15'],
};

class Game2048 {
  constructor(opts = {}) {
    this.board     = opts.board || this._blank();
    this.score     = opts.score || 0;
    this.best      = opts.bestScore || parseInt(localStorage.getItem('2048_best') || '0');
    this.undoUsed  = opts.undoUsed || false;
    this.prevBoard = null;
    this.prevScore = 0;
    this.moves     = 0;
    this.merges    = 0;
    this.combo     = 0;
    this.bestCombo = 0;
    this.gameOver  = false;
    this.won       = false;
    this.winShown  = false;
    this.theme     = opts.theme || localStorage.getItem('2048_theme') || 'dark';
    this.muted     = JSON.parse(localStorage.getItem('2048_muted') || 'false');
    this.volume    = parseFloat(localStorage.getItem('2048_volume') || '0.6');
    this.token     = opts.token || '';
    this.startTime = Date.now();
    this.playTime  = 0;
    this.particles = [];

    this._initDOM();
    this._initCanvas();
    this._initInput();
    this.applyTheme(this.theme);

    if (this._isEmpty()) { this._spawn(); this._spawn(); }
    this.render();
    this._updateUI();
    this._startTimer();
    this._startAutoSave();
  }

  /* ---- Setup ---- */
  _blank() { return Array(GRID).fill(null).map(() => Array(GRID).fill(0)); }
  _isEmpty() { return this.board.every(r => r.every(c => c === 0)); }

  _initDOM() {
    this.gridEl   = document.getElementById('grid-bg');
    this.tileEl   = document.getElementById('tile-layer');
    this.scoreEl  = document.getElementById('score-disp');
    this.bestEl   = document.getElementById('best-disp');
    this.reactEl  = document.getElementById('reaction');
    this.comboEl  = document.getElementById('combo-disp');
    this.progEl   = document.getElementById('progress-fill');
    this.maxTileEl= document.getElementById('max-tile-disp');
    this.movesEl  = document.getElementById('moves-disp');
    this.timerEl  = document.getElementById('timer-disp');
    this.undoBtn  = document.getElementById('undo-btn');
    this.coinEl   = document.getElementById('coin-disp');
    this.toastEl  = document.getElementById('game-toast');
    this.pCanvas  = document.getElementById('particle-canvas');
    this.pCtx     = this.pCanvas ? this.pCanvas.getContext('2d') : null;
    this._resizePCanvas();
    window.addEventListener('resize', () => { this._resizePCanvas(); this.render(); });
  }

  _resizePCanvas() {
    if (!this.pCanvas) return;
    this.pCanvas.width  = window.innerWidth;
    this.pCanvas.height = window.innerHeight;
  }

  /* ---- Particles ---- */
  _initCanvas() {
    if (!this.pCtx) return;
    const loop = () => {
      this.pCtx.clearRect(0, 0, this.pCanvas.width, this.pCanvas.height);
      this.particles = this.particles.filter(p => {
        p.x += p.vx; p.y += p.vy; p.vy += .16; p.life -= p.decay;
        if (p.life <= 0) return false;
        this.pCtx.globalAlpha = p.life;
        this.pCtx.fillStyle   = p.col;
        this.pCtx.beginPath();
        this.pCtx.arc(p.x, p.y, p.r * p.life, 0, Math.PI * 2);
        this.pCtx.fill();
        return true;
      });
      this.pCtx.globalAlpha = 1;
      requestAnimationFrame(loop);
    };
    requestAnimationFrame(loop);
  }

  _burst(x, y, n, cols) {
    for (let i = 0; i < n; i++) {
      const a = Math.random() * Math.PI * 2, s = 2 + Math.random() * 6;
      this.particles.push({
        x, y, vx: Math.cos(a)*s, vy: Math.sin(a)*s - 2.5,
        life: 1, decay: .018 + Math.random()*.02,
        r: 3 + Math.random()*5,
        col: cols[Math.floor(Math.random()*cols.length)]
      });
    }
  }

  _tileCenter(r, c) {
    const cells = this.gridEl.querySelectorAll('.cell-bg');
    const cell  = cells[r * GRID + c];
    const ga    = document.getElementById('game-area');
    if (!cell || !ga) return { x: window.innerWidth/2, y: window.innerHeight/2 };
    const cr = cell.getBoundingClientRect();
    return { x: cr.left + cr.width/2, y: cr.top + cr.height/2 };
  }

  _fireEffect(val, r, c) {
    if (val < 64) return;
    const pos = this._tileCenter(r, c);
    const efx = {
      64:   [20, ['#d4a843','#d4a843aa','#fff8']],
      128:  [30, ['#7c6af0','#a78bfa','#fff8']],
      256:  [45, ['#3ecf8e','#3ecf8e88','#fff6']],
      512:  [60, ['#e05252','#e05252aa','#ffa07a']],
      1024: [80, ['#d4a843','#facc15','#fff','#d4a84388']],
      2048: [120,['#d4a843','#fff','#facc15','#ffd700']],
      4096: [160,['#a78bfa','#7c6af0','#c084fc','#fff','#d4a843']],
      8192: [200,['#3ecf8e','#7c6af0','#d4a843','#e05252','#fff']],
    };
    const key = Object.keys(efx).reverse().find(k => val >= +k);
    if (!key) return;
    const [n, cols] = efx[key];
    this._burst(pos.x, pos.y, n, cols);
    if (val >= 1024) this._shake();
    if (val >= 2048) this._confetti();
  }

  _shake() {
    const b = document.body;
    ['-6px','6px','-4px','2px',''].forEach((x, i) =>
      setTimeout(() => b.style.transform = x ? `translateX(${x})` : '', i*55)
    );
    if (navigator.vibrate) navigator.vibrate([40,20,40]);
  }

  _confetti() {
    const cols = ['#d4a843','#7c6af0','#3ecf8e','#e05252','#fff','#a78bfa'];
    for (let i = 0; i < 8; i++)
      setTimeout(() =>
        this._burst(Math.random()*window.innerWidth, window.innerHeight*.25, 25, cols), i*80
      );
  }

  /* ---- Sound ---- */
  _sound(type) {
    if (this.muted) return;
    try {
      const ac = new (window.AudioContext || window.webkitAudioContext)();
      const g  = ac.createGain();
      g.connect(ac.destination);
      g.gain.setValueAtTime(this.volume * .6, ac.currentTime);
      const o = ac.createOscillator();
      o.connect(g);
      ({
        move:    () => { o.frequency.value=160; g.gain.exponentialRampToValueAtTime(.001,ac.currentTime+.07); },
        merge:   () => { o.frequency.value=440; g.gain.exponentialRampToValueAtTime(.001,ac.currentTime+.18); },
        big:     () => { o.type='sawtooth'; o.frequency.setValueAtTime(220,ac.currentTime); o.frequency.exponentialRampToValueAtTime(440,ac.currentTime+.2); g.gain.exponentialRampToValueAtTime(.001,ac.currentTime+.32); },
        legend:  () => { o.frequency.setValueAtTime(440,ac.currentTime); o.frequency.exponentialRampToValueAtTime(1760,ac.currentTime+.5); g.gain.exponentialRampToValueAtTime(.001,ac.currentTime+.65); },
        over:    () => { o.type='sawtooth'; o.frequency.setValueAtTime(440,ac.currentTime); o.frequency.exponentialRampToValueAtTime(110,ac.currentTime+.5); g.gain.exponentialRampToValueAtTime(.001,ac.currentTime+.55); },
      })[type]?.();
      o.start(); o.stop(ac.currentTime + .8);
    } catch(e) {}
  }

  /* ---- Input ---- */
  _initInput() {
    document.addEventListener('keydown', e => {
      const m = {ArrowLeft:'left',ArrowRight:'right',ArrowUp:'up',ArrowDown:'down',
                 a:'left',d:'right',w:'up',s:'down'};
      if (m[e.key]) { e.preventDefault(); this.move(m[e.key]); }
    });

    let tx=0, ty=0;
    const area = document.getElementById('game-area');
    if (area) {
      area.addEventListener('touchstart', e=>{tx=e.touches[0].clientX;ty=e.touches[0].clientY;},{passive:true});
      area.addEventListener('touchend', e=>{
        const dx=e.changedTouches[0].clientX-tx, dy=e.changedTouches[0].clientY-ty;
        if(Math.abs(dx)<10&&Math.abs(dy)<10) return;
        this.move(Math.abs(dx)>Math.abs(dy) ? (dx>0?'right':'left') : (dy>0?'down':'up'));
      },{passive:true});
    }
  }

  /* ---- Core Logic ---- */
  _slideRow(row) {
    const arr  = row.filter(x=>x);
    let gained = 0, merges = 0, top = 0;
    for (let i=0; i<arr.length-1; i++) {
      if (arr[i]===arr[i+1]) {
        arr[i]*=2; gained+=arr[i];
        if(arr[i]>top) top=arr[i];
        arr.splice(i+1,1); merges++; this.merges++;
      }
    }
    while(arr.length<GRID) arr.push(0);
    return {arr, gained, merges, top};
  }

  move(dir) {
    if (this.gameOver) return;
    let moved=false, totalGained=0, totalMerges=0, topTile=0;
    const nb = this.board.map(r=>[...r]);

    const process = row => {
      const {arr,gained,merges,top} = this._slideRow(row);
      totalGained+=gained; totalMerges+=merges; if(top>topTile) topTile=top;
      return arr;
    };

    for (let r=0; r<GRID; r++) {
      if (dir==='left') {
        const res=process(nb[r]);
        if(res.join()!==nb[r].join()) moved=true; nb[r]=res;
      } else if (dir==='right') {
        const res=process([...nb[r]].reverse()).reverse();
        if(res.join()!==nb[r].join()) moved=true; nb[r]=res;
      } else if (dir==='up') {
        const col=nb.map(rr=>rr[r]), res=process(col);
        for(let i=0;i<GRID;i++){if(nb[i][r]!==res[i])moved=true; nb[i][r]=res[i];}
      } else {
        const col=nb.map(rr=>rr[r]).reverse(), res=process(col).reverse();
        for(let i=0;i<GRID;i++){if(nb[i][r]!==res[i])moved=true; nb[i][r]=res[i];}
      }
    }

    if (!moved) { if(navigator.vibrate) navigator.vibrate(20); return; }

    this.prevBoard = this.board.map(r=>[...r]);
    this.prevScore = this.score;
    this.board     = nb;
    this.moves++;

    const comboMult = totalMerges>=8?5 : totalMerges>=5?3 : totalMerges>=3?2 : 1;
    this.score += totalGained * comboMult;
    if (this.score > this.best) {
      this.best = this.score;
      localStorage.setItem('2048_best', this.best);
    }

    if (totalMerges > 0) {
      this.combo += totalMerges;
      if (this.combo > this.bestCombo) this.bestCombo = this.combo;
      this._showReaction(topTile);
      this._showCombo(this.combo, comboMult);
      this._sound(topTile >= 2048 ? 'legend' : topTile >= 64 ? 'big' : 'merge');
      const flat = nb.flat().indexOf(topTile);
      if (flat >= 0) this._fireEffect(topTile, Math.floor(flat/GRID), flat%GRID);
      if (!this.won && topTile >= 2048) { this.won = true; this._showWin(); }
    } else {
      this.combo = 0;
      this._sound('move');
    }

    const newCell = this._spawn();
    this.render(newCell);
    this._updateUI();

    if (!this._canMove()) {
      this.gameOver = true;
      this._sound('over');
      setTimeout(() => this._showGameOver(), 350);
    }
  }

  _spawn() {
    const empty=[];
    for(let r=0;r<GRID;r++) for(let c=0;c<GRID;c++) if(!this.board[r][c]) empty.push([r,c]);
    if(!empty.length) return null;
    const [r,c]=empty[Math.floor(Math.random()*empty.length)];
    this.board[r][c]=Math.random()<.9?2:4;
    return [r,c];
  }

  _canMove() {
    for(let r=0;r<GRID;r++) for(let c=0;c<GRID;c++){
      if(!this.board[r][c]) return true;
      if(c<GRID-1&&this.board[r][c]===this.board[r][c+1]) return true;
      if(r<GRID-1&&this.board[r][c]===this.board[r+1][c]) return true;
    }
    return false;
  }

  maxTile() { return Math.max(...this.board.flat()); }

  /* ---- Render ---- */
  render(newCell) {
    if (!this.tileEl || !this.gridEl) return;
    this.tileEl.innerHTML = '';
    const ga    = document.getElementById('game-area');
    const cells = this.gridEl.querySelectorAll('.cell-bg');
    const gaR   = ga ? ga.getBoundingClientRect() : {left:0,top:0};

    for (let r=0; r<GRID; r++) for (let c=0; c<GRID; c++) {
      const v = this.board[r][c]; if(!v) continue;
      const cell = cells[r*GRID+c]; if(!cell) continue;
      const cr = cell.getBoundingClientRect();
      const left=cr.left-gaR.left, top=cr.top-gaR.top, w=cr.width, h=cr.height;
      const [bg,fg] = TILE_COLORS[v] || ['#1a1a2e','#f0f0f2'];
      const fs = v>=16384?w*.14 : v>=1024?w*.18 : v>=100?w*.22 : w*.28;
      const tile = document.createElement('div');
      tile.className = 'tile' + (newCell&&newCell[0]===r&&newCell[1]===c?' tile-new':'');
      tile.style.cssText = `left:${left}px;top:${top}px;width:${w}px;height:${h}px;background:${bg};color:${fg};font-size:${fs}px;`;
      if (v >= 2048) tile.style.boxShadow = `0 0 16px ${bg}cc`;
      tile.textContent = v;
      this.tileEl.appendChild(tile);
    }
  }

  /* ---- UI ---- */
  _updateUI() {
    if (this.scoreEl) {
      this.scoreEl.textContent = this.score.toLocaleString();
      this.scoreEl.classList.remove('bump');
      void this.scoreEl.offsetWidth;
      this.scoreEl.classList.add('bump');
    }
    if (this.bestEl)   this.bestEl.textContent   = this.best.toLocaleString();
    if (this.movesEl)  this.movesEl.textContent  = this.moves;

    const max = this.maxTile();
    if (this.maxTileEl) this.maxTileEl.textContent = max > 0 ? `Tile ${max}` : '—';
    if (this.progEl) {
      const pct = Math.min(100, (Math.log2(Math.max(max,2))/11)*100);
      this.progEl.style.width = pct + '%';
    }
    if (this.undoBtn) {
      const can = !this.undoUsed && !!this.prevBoard;
      this.undoBtn.disabled = !can;
    }
  }

  _showReaction(val) {
    const t = REACTIONS[val]; if (!t || !this.reactEl) return;
    this.reactEl.textContent = t;
    this.reactEl.style.animation = 'none';
    void this.reactEl.offsetWidth;
    this.reactEl.style.animation = 'floatUp 1.1s ease forwards';
  }

  _showCombo(count, mult) {
    if (!this.comboEl || count < 3) return;
    this.comboEl.textContent = `×${mult} combo`;
    this.comboEl.style.animation = 'none';
    void this.comboEl.offsetWidth;
    this.comboEl.style.animation = 'comboAnim .9s ease forwards';
  }

  /* ---- Overlays ---- */
  _showWin() {
    this._confetti();
    this._openOverlay('🏆','You reached 2048!','Keep going for a higher score.', true);
  }

  _showGameOver() {
    this.submitScore();
    this._openOverlay('💀','Game over','No more moves left.', false);
  }

  _openOverlay(emoji, title, sub, canContinue) {
    const ol = document.getElementById('game-overlay'); if (!ol) return;
    document.getElementById('gm-emoji').textContent  = emoji;
    document.getElementById('gm-title').textContent  = title;
    document.getElementById('gm-sub').textContent    = sub;
    document.getElementById('gm-score').textContent  = this.score.toLocaleString();
    document.getElementById('gm-tile').textContent   = this.maxTile();
    document.getElementById('gm-coins').textContent  = Math.floor(this.score / 100);
    const cb = document.getElementById('continue-btn');
    if (cb) cb.style.display = canContinue ? 'flex' : 'none';
    ol.classList.add('open');
  }

  /* ---- Undo ---- */
  undo() {
    if (this.undoUsed || !this.prevBoard) return;
    this.board    = this.prevBoard.map(r=>[...r]);
    this.score    = this.prevScore;
    this.undoUsed = true;
    this.moves++;
    this.render(); this._updateUI(); this._sound('move');
  }

  /* ---- New Game ---- */
  newGame() {
    this.submitScore();
    this.board=this._blank(); this.score=0; this.moves=0; this.merges=0;
    this.combo=0; this.bestCombo=0; this.undoUsed=false; this.prevBoard=null;
    this.gameOver=false; this.won=false; this.winShown=false;
    this.startTime=Date.now(); this.playTime=0;
    this._spawn(); this._spawn();
    this.render(); this._updateUI();
    const ol=document.getElementById('game-overlay');
    if(ol) ol.classList.remove('open');
  }

  /* ---- Timer ---- */
  _startTimer() {
    setInterval(() => {
      if (!this.gameOver) {
        this.playTime = Math.floor((Date.now()-this.startTime)/1000);
        if (this.timerEl) {
          const m=Math.floor(this.playTime/60), s=this.playTime%60;
          this.timerEl.textContent=`${m}:${String(s).padStart(2,'0')}`;
        }
      }
    }, 1000);
  }

  /* ---- Auto Save ---- */
  _startAutoSave() {
    setInterval(() => this._save(), 20000);
    window.addEventListener('beforeunload', () => this._save());
  }
  _save() {
    if (!window.GAME_CSRF) return;
    fetch('/game/save/',{method:'POST',
      headers:{'Content-Type':'application/json','X-CSRFToken':window.GAME_CSRF},
      body:JSON.stringify({board:this.board,score:this.score,undo_used:this.undoUsed,session_token:this.token})
    }).catch(()=>{});
    localStorage.setItem('2048_backup',JSON.stringify({board:this.board,score:this.score}));
  }

  /* ---- Submit ---- */
  submitScore() {
    if (!window.GAME_CSRF || this.score === 0) return;
    fetch('/game/submit/',{method:'POST',
      headers:{'Content-Type':'application/json','X-CSRFToken':window.GAME_CSRF},
      body:JSON.stringify({
        score:this.score, board:this.board,
        moves:this.moves, merges:this.merges,
        highest_tile:this.maxTile(),
        longest_combo:this.bestCombo,
        play_time:this.playTime,
        session_token:this.token
      })
    }).then(r=>r.json()).then(d=>{
      if (d.coins_earned>0) {
        this.showToast(`+${d.coins_earned} coins earned`);
        const n=document.getElementById('nav-coins'); if(n) n.textContent=d.total_coins;
        const c=document.getElementById('coin-disp'); if(c) c.textContent=d.total_coins;
      }
      if (d.new_achievements?.length) {
        d.new_achievements.forEach((a,i)=>
          setTimeout(()=>this.showToast(`Achievement unlocked: ${a}`),600+i*800)
        );
      }
    }).catch(()=>{});
  }

  /* ---- Theme ---- */
  applyTheme(t) {
    this.theme = t;
    document.documentElement.setAttribute('data-theme', t);
    localStorage.setItem('2048_theme', t);
    fetch('/api/settings/',{method:'POST',
      headers:{'Content-Type':'application/json','X-CSRFToken':window.GAME_CSRF},
      body:JSON.stringify({theme:t})
    }).catch(()=>{});
  }

  /* ---- Mute ---- */
  toggleMute() {
    this.muted = !this.muted;
    localStorage.setItem('2048_muted', this.muted);
  }

  /* ---- Toast ---- */
  showToast(msg, dur=2800) {
    if (!this.toastEl) return;
    this.toastEl.textContent = msg;
    this.toastEl.classList.add('show');
    clearTimeout(this._toastTimer);
    this._toastTimer = setTimeout(() => this.toastEl.classList.remove('show'), dur);
  }

  /* ---- Share ---- */
  share() {
    const text=`I scored ${this.score.toLocaleString()} in 2048 Pro! Best tile: ${this.maxTile()} — ${window.SITE_URL}`;
    if (navigator.share) navigator.share({title:'2048 Pro',text,url:window.SITE_URL}).catch(()=>{});
    else navigator.clipboard?.writeText(text).then(()=>this.showToast('Score copied to clipboard'));
  }
}

/* Init */
let game;
document.addEventListener('DOMContentLoaded', () => {
  const d = window.GAME_INIT || {};
  game = new Game2048({
    board:     d.board || null,
    score:     d.score || 0,
    undoUsed:  d.undoUsed || false,
    bestScore: d.bestScore || 0,
    theme:     d.theme || 'dark',
    token:     d.token || '',
  });
  window.game = game;

  // Unlock achievement pills from server data
  const unlocked = window.UNLOCKED_ACH || [];
  unlocked.forEach(name => {
    document.querySelectorAll('.ach-pill').forEach(el => {
      if (el.textContent.includes(name)) el.classList.add('unlocked');
    });
  });
});
