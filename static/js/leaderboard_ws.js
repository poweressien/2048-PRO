/* Live Leaderboard WebSocket Client */
(function () {
  const protocol = window.location.protocol === 'https:' ? 'wss' : 'ws';
  const wsUrl = `${protocol}://${window.location.host}/ws/leaderboard/`;
  let ws, reconnectTimer;

  function connect() {
    ws = new WebSocket(wsUrl);

    ws.onopen = () => {
      console.log('Leaderboard WS connected');
      clearTimeout(reconnectTimer);
    };

    ws.onmessage = (e) => {
      try {
        const data = JSON.parse(e.data);
        if (data.type === 'leaderboard') updateLiveLeaderboard(data.data);
      } catch (err) {}
    };

    ws.onclose = () => {
      reconnectTimer = setTimeout(connect, 5000);
    };

    ws.onerror = () => { ws.close(); };
  }

  function updateLiveLeaderboard(entries) {
    const el = document.getElementById('live-lb');
    if (!el) return;
    el.innerHTML = entries.map((e, i) => `
      <div class="lb-row">
        <div class="lb-rank ${i === 0 ? 'gold' : i === 1 ? 'silver' : i === 2 ? 'bronze' : ''}">
          ${i === 0 ? '🥇' : i === 1 ? '🥈' : i === 2 ? '🥉' : '#' + (i + 1)}
        </div>
        <div class="lb-avatar">${e.username[0].toUpperCase()}</div>
        <div style="flex:1"><div class="lb-name">${e.username}</div></div>
        <div style="text-align:right">
          <div class="lb-score">${e.score.toLocaleString()}</div>
          <div class="lb-tile">Tile ${e.tile}</div>
        </div>
      </div>`
    ).join('');
  }

  // Register service worker
  if ('serviceWorker' in navigator) {
    navigator.serviceWorker.register('/static/js/sw.js').catch(() => {});
  }

  // Connect WS only on leaderboard page
  if (document.getElementById('live-lb')) connect();
})();
