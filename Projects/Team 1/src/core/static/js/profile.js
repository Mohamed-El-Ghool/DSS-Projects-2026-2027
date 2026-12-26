(function () {
  const D = JSON.parse(document.getElementById('prof').textContent);
  Q.page(function () {
    const c = Q.c, M = D.matches, W = D.well;
    Q.chart('pRating', { type: 'line', data: { labels: M.map(m => m.date + ' ' + (m.opponent.split(' ')[0].length <= 2 && m.opponent.split(' ')[1] ? m.opponent.split(' ')[1] : m.opponent.split(' ')[0])), datasets: [
      { label: 'Player', data: M.map(m => m.rating), borderColor: c(1), backgroundColor: Q.fade(c(1), .14), fill: true, tension: .3, pointRadius: 4 },
      { label: 'Team average', data: M.map(m => m.team_rating), borderColor: c(3), borderDash: [6, 4], tension: .3, pointRadius: 0 }] },
      options: { interaction: { mode: 'index', intersect: false }, scales: { y: { min: 4, max: 10 } } } });
    if (D.radar.player.length) Q.chart('pRadar', { type: 'radar', data: { labels: D.radar.labels, datasets: [
      { label: 'Player', data: D.radar.player, borderColor: c(1), backgroundColor: Q.fade(c(1), .2) },
      { label: 'Position average', data: D.radar.peers, borderColor: c(2), backgroundColor: Q.fade(c(2), .08), borderDash: [5, 4] }] },
      options: { scales: { r: { min: 0, max: 100, ticks: { display: false }, grid: { color: Q.css('--line') }, angleLines: { color: Q.css('--line') }, pointLabels: { color: Q.css('--muted') } } } } });
    Q.chart('pGA', { type: 'bar', data: { labels: M.map(m => m.date), datasets: [{ label: 'Goals', data: M.map(m => m.goals), backgroundColor: c(1) }, { label: 'Assists', data: M.map(m => m.assists), backgroundColor: c(2) }] },
      options: { scales: { x: { stacked: true }, y: { stacked: true, beginAtZero: true, ticks: { precision: 0 } } } } });
    Q.chart('pWell', { type: 'line', data: { labels: W.map(w => w.date), datasets: [
      { label: 'Readiness', data: W.map(w => w.readiness), borderColor: c(1), backgroundColor: Q.fade(c(1), .1), fill: true, tension: .3 },
      { label: 'Fatigue', data: W.map(w => w.fatigue), borderColor: c(3), yAxisID: 'y1', tension: .3 },
      { label: 'Soreness', data: W.map(w => w.soreness), borderColor: c(5), yAxisID: 'y1', tension: .3 }] },
      options: { interaction: { mode: 'index', intersect: false }, scales: { y: { min: 40, max: 100 }, y1: { position: 'right', min: 0, max: 10, grid: { drawOnChartArea: false } } } } });
  });
})();
