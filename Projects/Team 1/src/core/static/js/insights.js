(function () {
  const D = JSON.parse(document.getElementById('ins').textContent);
  const built = { results: true };
  const short = n => { const w = n.split(' '); return w[0].length <= 2 && w[1] ? w[1] : w[0]; };
  let rebuild;
  document.getElementById('tabs').addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    document.querySelectorAll('#tabs button').forEach(x => x.classList.toggle('active', x === b));
    document.querySelectorAll('[data-pane]').forEach(p => p.classList.toggle('d-none', p.dataset.pane !== b.dataset.t));
    built[b.dataset.t] = true; rebuild();            // charts of a pane are created only once it is visible (correct size)
  });
  rebuild = Q.page(function () {
    const c = Q.c, S = D.series;
    const bar = (id, labels, sets, opt) => Q.chart(id, { type: 'bar', data: { labels, datasets: sets }, options: Object.assign({ scales: { y: { beginAtZero: true, ticks: { precision: 0 } } } }, opt || {}) });
    const hbar = (id, rows, key, color, fmt) => Q.chart(id, { type: 'bar', data: { labels: rows.map(r => r.name), datasets: [{ data: rows.map(r => r[key]), backgroundColor: color }] },
      options: { indexAxis: 'y', plugins: { legend: { display: false } }, scales: { x: { beginAtZero: key !== 'rating', min: key === 'rating' ? 6 : undefined, ticks: { precision: key === 'rating' ? 1 : 0 } } } } });

    if (built.results) {
    bar('cGoals', S.map(s => s.date.slice(5) + ' ' + short(s.opponent)), [{ label: 'Scored', data: S.map(s => s.gf), backgroundColor: c(1) }, { label: 'Conceded', data: S.map(s => s.ga), backgroundColor: c(5) }],
      { interaction: { mode: 'index', intersect: false } });
    let pts = 0; const cum = S.map(s => (pts += s.result === 'W' ? 3 : s.result === 'D' ? 1 : 0));
    Q.chart('cPoints', { type: 'line', data: { labels: S.map(s => s.date.slice(5)), datasets: [{ label: 'Points', data: cum, borderColor: c(2), backgroundColor: Q.fade(c(2), .15), fill: true, stepped: true }] },
      options: { plugins: { legend: { display: false } }, scales: { y: { beginAtZero: true } } } });
    const H = D.home_away;
    bar('cVenue', H.map(h => h.venue), [{ label: 'Won', data: H.map(h => h.won), backgroundColor: c(1) }, { label: 'Drawn', data: H.map(h => h.drawn), backgroundColor: c(3) }, { label: 'Lost', data: H.map(h => h.lost), backgroundColor: c(5) }],
      { scales: { x: { stacked: true }, y: { stacked: true, beginAtZero: true, ticks: { precision: 0 } } } });
    const T = D.styles;
    Q.chart('cStyle', { type: 'bar', data: { labels: T.map(t => t.style + ' (' + t.played + ')'), datasets: [{ label: 'Win rate %', data: T.map(t => t.win_rate), backgroundColor: [c(5), c(3), c(1)] }] },
      options: { plugins: { legend: { display: false } }, scales: { y: { min: 0, max: 100 } } } });
    const M = D.monthly;
    Q.chart('cMonth', { type: 'line', data: { labels: M.map(m => m.month.slice(0, 3)), datasets: [{ label: 'Scored', data: M.map(m => m.gf), borderColor: c(1), tension: .3 }, { label: 'Conceded', data: M.map(m => m.ga), borderColor: c(5), tension: .3 }] },
      options: { scales: { y: { beginAtZero: true, ticks: { precision: 0 } } } } });

    }
    if (built.players) {
    hbar('cScorers', D.leaders.scorers, 'goals', c(1)); hbar('cAssists', D.leaders.assists, 'assists', c(2)); hbar('cRated', D.leaders.rated, 'rating', c(4));
    const P = D.positions;
    Q.chart('cPos', { type: 'radar', data: { labels: ['Rating x10', 'Pass accuracy', 'Distance (km x8)', 'Goals+assists per player'],
      datasets: P.map((p, i) => ({ label: p.pos, data: [p.rating * 10, p.pass, p.km * 8, Math.min(100, (p.goals + p.assists) / Math.max(1, p.apps) * 400)], borderColor: [c(6), c(2), c(4), c(5)][i], backgroundColor: Q.fade([c(6), c(2), c(4), c(5)][i], .12) })) },
      options: { scales: { r: { min: 40, max: 100, grid: { color: Q.css('--line') }, angleLines: { color: Q.css('--line') }, pointLabels: { color: Q.css('--muted') }, ticks: { display: false } } } } });
    const COL = { GK: c(3), DEF: c(2), MID: c(4), FWD: c(5) };
    Q.chart('cScatter', { type: 'scatter', data: { datasets: ['GK', 'DEF', 'MID', 'FWD'].map(pos => ({ label: pos, backgroundColor: COL[pos], pointRadius: 6, pointHoverRadius: 8, data: D.scatter.filter(p => p.pos === pos) })) },
      options: { parsing: { xAxisKey: 'x', yAxisKey: 'y' }, plugins: { tooltip: { callbacks: { label: i => `${i.raw.name}: readiness ${i.raw.x}, rating ${i.raw.y}` } } },
        scales: { x: { title: { display: true, text: 'Readiness (7-day average)' }, min: 70, max: 100 }, y: { title: { display: true, text: 'Average rating' }, min: 5.5 } } } });

    }
    if (built.fitness) {
    const W = D.wellness;
    Q.chart('cWell', { type: 'line', data: { labels: W.map(w => w.date), datasets: [
      { label: 'Readiness', data: W.map(w => w.readiness), borderColor: c(1), backgroundColor: Q.fade(c(1), .12), fill: true, tension: .3 },
      { label: 'Sleep (h)', data: W.map(w => w.sleep), borderColor: c(2), yAxisID: 'y1', tension: .3 },
      { label: 'Soreness (1-10)', data: W.map(w => w.soreness), borderColor: c(5), yAxisID: 'y1', tension: .3 }] },
      options: { interaction: { mode: 'index', intersect: false }, scales: { y: { min: 70, max: 100 }, y1: { position: 'right', min: 0, max: 10, grid: { drawOnChartArea: false } } } } });
    bar('cPain', W.map(w => w.date), [{ label: 'Players reporting pain', data: W.map(w => w.pain), backgroundColor: c(3) }], { plugins: { legend: { display: false } } });
    bar('cReady', D.dist.readiness.map(b => b.label), [{ label: 'Players', data: D.dist.readiness.map(b => b.n), backgroundColor: c(2) }], { plugins: { legend: { display: false } } });
    const A = D.dist.availability_by_position;
    bar('cAvail', A.map(a => a.pos), [{ label: 'Available', data: A.map(a => a.Available), backgroundColor: c(1) }, { label: 'Limited', data: A.map(a => a.Limited), backgroundColor: c(3) }, { label: 'Unavailable', data: A.map(a => a.Unavailable), backgroundColor: c(5) }],
      { scales: { x: { stacked: true }, y: { stacked: true, beginAtZero: true, ticks: { precision: 0 } } } });
    bar('cAge', D.dist.age.map(b => b.label), [{ label: 'Players', data: D.dist.age.map(b => b.n), backgroundColor: c(4) }], { plugins: { legend: { display: false } } });
    }
  });
})();
