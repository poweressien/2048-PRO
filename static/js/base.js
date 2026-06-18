/* 2048 Pro — Base JS */
'use strict';

// Auto-dismiss Django messages
document.querySelectorAll('.alert-bar').forEach(el => {
  setTimeout(() => { el.style.opacity = '0'; el.style.transition = 'opacity .4s'; }, 3800);
  setTimeout(() => el.remove(), 4200);
});

// Countdown timers
function tickCountdowns() {
  document.querySelectorAll('[data-countdown]').forEach(el => {
    let s = parseInt(el.dataset.countdown) - 1;
    if (s <= 0) { el.textContent = 'Ready'; el.dataset.countdown = 0; return; }
    el.dataset.countdown = s;
    const h = Math.floor(s/3600), m = Math.floor((s%3600)/60), sec = s%60;
    el.textContent = h > 0
      ? `${h}h ${m}m`
      : `${m}m ${String(sec).padStart(2,'0')}s`;
  });
}
setInterval(tickCountdowns, 1000);
tickCountdowns();

// Global toast utility
window.showToast = function(msg, type='info', dur=3000) {
  const c = document.getElementById('toast-container');
  if (!c) return;
  const t = document.createElement('div');
  t.className = `toast ${type}`;
  t.textContent = msg;
  c.appendChild(t);
  requestAnimationFrame(() => {
    requestAnimationFrame(() => t.classList.add('show'));
  });
  setTimeout(() => {
    t.classList.remove('show');
    setTimeout(() => t.remove(), 400);
  }, dur);
};
