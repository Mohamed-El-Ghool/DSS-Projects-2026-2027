(function () {
  const D = JSON.parse(document.getElementById('dash').textContent);
  Q.page(function () {
    const c = Q.c, S = D.series, tip = i => S[i[0].dataIndex].label + ' (' + S[i[0].dataIndex].result + ' ' + S[i[0].dataIndex].gf + '-' + S[i[0].dataIndex].ga + ')';
    Q.spark(document.getElementById('spGf'), D.sparks.gf, c(1));
    Q.spark(document.getElementById('spRating'), D.sparks.rating, c(2));
    Q.chart('goalsChart', { type: 'bar', data: { labels: S.map(s => s.date.slice(5)), datasets: [
      { label: 'Goals for', data: S.map(s => s.gf), backgroundColor: c(1), order: 2 },
      { label: 'Goals against', data: S.map(s => s.ga), backgroundColor: c(5), order: 2 },
      { type: 'line', label: 'Avg rating', data: S.map(s => s.rating), borderColor: c(3), backgroundColor: c(3), yAxisID: 'y1', tension: .3, order: 1 }] },
      options: { interaction: { mode: 'index', intersect: false }, plugins: { tooltip: { callbacks: { title: tip } } },
        scales: { y: { beginAtZero: true, ticks: { precision: 0 }, title: { display: true, text: 'Goals' } }, y1: { position: 'right', min: 5, max: 9, grid: { drawOnChartArea: false }, title: { display: true, text: 'Rating' } } } } });
    const W = D.wellness;
    Q.chart('trendChart', { type: 'line', data: { labels: W.map(w => w.date), datasets: [
      { label: 'Readiness', data: W.map(w => w.readiness), borderColor: c(1), backgroundColor: Q.fade(c(1), .12), fill: true, tension: .3 },
      { label: 'Fatigue (1-10)', data: W.map(w => w.fatigue), borderColor: c(3), yAxisID: 'y1', tension: .3 }] },
      options: { interaction: { mode: 'index', intersect: false }, scales: { y: { min: 70, max: 100 }, y1: { position: 'right', min: 0, max: 10, grid: { drawOnChartArea: false } } } } });
    Q.chart('availChart', { type: 'doughnut', data: { labels: ['Available', 'Limited', 'Unavailable'], datasets: [{ data: [D.avail.available, D.avail.limited, D.avail.unavailable], backgroundColor: [c(1), c(3), c(5)], borderWidth: 0 }] },
      options: { cutout: '68%', plugins: { legend: { position: 'bottom' } } } });
    const P = D.positions;
    Q.chart('posChart', { type: 'bar', data: { labels: P.map(p => p.pos), datasets: [{ label: 'Avg rating', data: P.map(p => p.rating), backgroundColor: [c(6), c(2), c(4), c(5)] }] },
      options: { indexAxis: 'y', plugins: { legend: { display: false } }, scales: { x: { min: 5.5, max: 8 } } } });
    Q.chart('distChart', { type: 'bar', data: { labels: D.ready_bins.map(b => b.label), datasets: [{ label: 'Players', data: D.ready_bins.map(b => b.n), backgroundColor: c(2) }] },
      options: { plugins: { legend: { display: false } }, scales: { y: { beginAtZero: true, ticks: { precision: 0 } } } } });
  });
})();
