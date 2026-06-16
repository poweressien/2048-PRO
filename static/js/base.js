/* 2048 PRO - Base site JS */

// Auto-dismiss alerts
document.querySelectorAll('.alert-2048').forEach(el => {
  setTimeout(() => { el.style.opacity = '0'; setTimeout(() => el.remove(), 400); }, 4000);
});

// Active nav highlighting
const path = window.location.pathname;
document.querySelectorAll('.bnav-item').forEach(el => {
  if (el.getAttribute('href') && path.startsWith(el.getAttribute('href'))) el.classList.add('active');
});

// Coin counter animation
function animateNumber(el, target) {
  const start = parseInt(el.textContent.replace(/,/g, '')) || 0;
  const diff = target - start;
  const dur = 600;
  const startTime = performance.now();
  const update = (now) => {
    const prog = Math.min((now - startTime) / dur, 1);
    const ease = 1 - Math.pow(1 - prog, 3);
    el.textContent = Math.floor(start + diff * ease).toLocaleString();
    if (prog < 1) requestAnimationFrame(update);
  };
  requestAnimationFrame(update);
}

// Daily reward countdown global timer
function updateDailyCountdowns() {
  document.querySelectorAll('[data-countdown]').forEach(el => {
    let secs = parseInt(el.dataset.countdown);
    if (secs <= 0) { el.textContent = 'Claim Now!'; return; }
    const h = Math.floor(secs / 3600);
    const m = Math.floor((secs % 3600) / 60);
    const s = secs % 60;
    el.textContent = `${h}h ${m}m ${s}s`;
    el.dataset.countdown = secs - 1;
  });
}
setInterval(updateDailyCountdowns, 1000);
updateDailyCountdowns();
