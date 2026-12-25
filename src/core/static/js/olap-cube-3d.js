// OLAP Explorer: 3D cube (Plotly) + Slice / Dice / Roll-up / Drill-down (Chart.js) backed by real SQL via /Analytics/OlapOp
(function () {
  const POS = ['GK', 'DEF', 'MID', 'FWD'];
  const STY = ['High Press', 'Balanced', 'Low Block'];
  const ORDER = ['September', 'October', 'November', 'December', 'January', 'February', 'March', 'April', 'May', 'June', 'July', 'August'];
  let MON = ORDER;
  const $ = id => document.getElementById(id);
  const fmt = v => (v == null ? '' : typeof v === 'string' && /^\d{4}-\d{2}-\d{2}T/.test(v) ? v.slice(0, 10) : v);
  let cells = [], chart = null;

  // ---------- 3D cube ----------
  function aggregate(pred) {
    const m = {};
    cells.filter(pred).forEach(c => {
      const k = c.Position + '|' + c.OpponentStyle + '|' + c.Month;
      const a = m[k] || (m[k] = { Position: c.Position, OpponentStyle: c.OpponentStyle, Month: c.Month, n: 0, g: 0, s: 0 });
      a.n += c.Appearances; a.g += c.Goals; a.s += c.SumRating;
    });
    return Object.values(m);
  }
  function trace(pts, name, color, opacity) {
    const marker = { size: pts.map(p => 8 + Math.min(p.g, 12) * 2.2), opacity: opacity, line: { width: 1, color: Q.css('--line') } };
    if (Array.isArray(color)) Object.assign(marker, { color: color, colorscale: 'Viridis', cmin: 5, cmax: 9, showscale: true, colorbar: { title: 'Avg rating', len: .5 } });
    else marker.color = color;
    return {
      type: 'scatter3d', mode: 'markers', name: name,
      x: pts.map(p => p.Position), y: pts.map(p => p.OpponentStyle), z: pts.map(p => p.Month),
      text: pts.map(p => `${p.Position} | ${p.OpponentStyle} | ${p.Month}<br>Avg rating: ${(p.s / p.n).toFixed(2)}<br>Goals: ${p.g}<br>Appearances: ${p.n}`),
      hoverinfo: 'text', marker: marker
    };
  }
  let curMode = 'full';
  function drawCube(mode) {
    curMode = mode;
    const all = aggregate(() => true);
    let traces;
    if (mode === 'slice') {
      const st = $('sliceStyle').value;
      traces = [trace(all, 'Other cells', '#adb5bd', .12), trace(aggregate(c => c.OpponentStyle === st), 'Slice: ' + st, '#198754', 1)];
    } else if (mode === 'dice') {
      traces = [trace(all, 'Other cells', '#adb5bd', .12),
        trace(aggregate(c => c.Stage === 'Round 2' && c.Venue === 'Home' && (c.Position === 'MID' || c.Position === 'FWD')), 'Dice sub-cube', '#fd7e14', 1)];
    } else traces = [trace(all, 'All cells', all.map(p => p.s / p.n), .9)];
    const ink = Q.css('--muted'), grid = Q.css('--line');
    const ax = (t, arr) => ({ title: t, type: 'category', categoryorder: 'array', categoryarray: arr, color: ink, gridcolor: grid, zerolinecolor: grid, backgroundcolor: 'rgba(0,0,0,0)' });
    Plotly.react('cube', traces, {
      margin: { l: 0, r: 0, t: 0, b: 0 }, legend: { orientation: 'h', font: { color: ink } }, paper_bgcolor: 'rgba(0,0,0,0)',
      font: { color: ink, family: 'Hanken Grotesk, sans-serif' },
      scene: { xaxis: ax('Position', POS), yaxis: ax('Opponent style', STY), zaxis: ax('Month', MON) }
    }, { responsive: true, displaylogo: false });
  }
  window.addEventListener('themechange', () => { if (cells.length) drawCube(curMode); });

  // ---------- generic helpers ----------
  function renderTable(res) {
    const host = $('tableHost'); host.innerHTML = '';
    const t = document.createElement('table'); t.className = 'table table-sm table-striped mt-2';
    const h = t.createTHead().insertRow(); res.columns.forEach(c => { const th = document.createElement('th'); th.textContent = c; h.appendChild(th); });
    const b = t.createTBody();
    res.rows.forEach(r => {
      const tr = b.insertRow();
      if (r.Stage === 'Grand Total' || r.Month === 'Stage Total') tr.className = 'table-secondary fw-bold';
      res.columns.forEach(c => { tr.insertCell().textContent = fmt(r[c]); });
    });
    host.appendChild(t);
  }
  async function run(op, extra) {
    const q = new URLSearchParams(Object.assign({ op: op }, extra || {}));
    const res = await (await fetch(window.OLAP_URLS.op + '?' + q)).json();
    $('opTitle').textContent = res.title; $('sqlText').textContent = res.sql; renderTable(res);
    return res;
  }
  function setChart(cfg) { if (chart) chart.destroy(); chart = new Chart($('opChart'), cfg); }
  const COLORS = ['#0d6efd', '#fd7e14', '#198754', '#6f42c1', '#dc3545'];

  // ---------- operations ----------
  async function doSlice() {
    const st = $('sliceStyle').value; drawCube('slice');
    const res = await run('slice', { style: st });
    $('crumb').textContent = ''; $('hint').textContent = 'Slice fixes one dimension value (opponent style) and aggregates over the others.';
    setChart({ type: 'bar', data: { labels: res.rows.map(r => r.Position), datasets: [
      { label: 'Avg rating', data: res.rows.map(r => r.AvgRating), backgroundColor: '#198754', yAxisID: 'y' },
      { label: 'Goals', data: res.rows.map(r => r.Goals), backgroundColor: '#ffc107', yAxisID: 'y1' }] },
      options: { scales: { y: { min: 0, max: 10, title: { display: true, text: 'Avg rating' } }, y1: { position: 'right', grid: { drawOnChartArea: false }, title: { display: true, text: 'Goals' } } } } });
  }
  async function doDice() {
    drawCube('dice');
    const res = await run('dice');
    $('crumb').textContent = ''; $('hint').textContent = 'Dice restricts several dimensions at once (sub-cube): Round 2, Home, MID & FWD.';
    const styles = [...new Set(res.rows.map(r => r.OpponentStyle))], poss = [...new Set(res.rows.map(r => r.Position))];
    setChart({ type: 'bar', data: { labels: styles, datasets: poss.map((p, i) => ({ label: p + ' avg rating', backgroundColor: COLORS[i],
      data: styles.map(s => { const r = res.rows.find(x => x.Position === p && x.OpponentStyle === s); return r ? r.AvgRating : null; }) })) },
      options: { scales: { y: { min: 0, max: 10 } } } });
  }
  async function doRollup() {
    drawCube('full');
    const res = await run('rollup');
    $('crumb').textContent = ''; $('hint').textContent = 'Roll-up climbs the hierarchy: Month -> Stage total -> Grand total (SQL GROUP BY ROLLUP). Chart shows the base level (goals per month, coloured by stage).';
    const base = res.rows.filter(r => r.Month !== '' && r.Month !== 'Stage Total');
    const stages = [...new Set(base.map(r => r.Stage))], months = [...new Set(base.map(r => r.Month))];
    setChart({ type: 'bar', data: { labels: months, datasets: stages.map((s, i) => ({ label: s, backgroundColor: COLORS[i],
      data: months.map(m => { const r = base.find(x => x.Stage === s && x.Month === m); return r ? r.Goals : 0; }) })) },
      options: { scales: { x: { stacked: true }, y: { stacked: true, title: { display: true, text: 'Goals' } } } } });
  }
  // Drill-down: Position -> Players -> Matches
  async function doDrill(level, ctx) {
    drawCube('full'); level = level || 1; ctx = ctx || {};
    const crumb = $('crumb'); crumb.innerHTML = '';
    const link = (txt, fn) => { const a = document.createElement('a'); a.textContent = txt; a.className = 'link-primary'; a.onclick = fn; crumb.appendChild(a); };
    link('Positions', () => doDrill(1));
    if (level >= 2) { crumb.append(' > '); link(ctx.position, () => doDrill(2, ctx)); }
    if (level === 3) { crumb.append(' > ' + ctx.name); }
    if (level === 1) {
      const res = await run('drill1'); $('hint').textContent = 'Click a bar to drill down to the players of that position.';
      setChart({ type: 'bar', data: { labels: res.rows.map(r => r.Position), datasets: [{ label: 'Avg rating', data: res.rows.map(r => r.AvgRating), backgroundColor: '#dc3545' }] },
        options: { scales: { y: { min: 0, max: 10 } }, onClick: (e, els) => { if (els.length) doDrill(2, { position: res.rows[els[0].index].Position }); } } });
    } else if (level === 2) {
      const res = await run('drill2', { position: ctx.position }); $('hint').textContent = 'Click a bar to see that player match by match.';
      setChart({ type: 'bar', data: { labels: res.rows.map(r => r.FullName), datasets: [{ label: 'Avg rating', data: res.rows.map(r => r.AvgRating), backgroundColor: '#fd7e14' }] },
        options: { indexAxis: 'y', scales: { x: { min: 0, max: 10 } }, onClick: (e, els) => { if (els.length) { const r = res.rows[els[0].index]; doDrill(3, { position: ctx.position, playerId: r.PlayerID, name: r.FullName }); } } } });
    } else {
      const res = await run('drill3', { playerId: ctx.playerId }); $('hint').textContent = 'Lowest level: individual match performances.';
      setChart({ type: 'line', data: { labels: res.rows.map(r => fmt(r.MatchDate).slice(5) + ' ' + r.OpponentName), datasets: [{ label: 'Rating', data: res.rows.map(r => r.PerformanceRating), borderColor: '#0d6efd', tension: .25 }] },
        options: { scales: { y: { min: 0, max: 10 } } } });
    }
  }

  // ---------- wiring ----------
  const ops = { full: () => { drawCube('full'); return doDrill(1); }, slice: doSlice, dice: doDice, rollup: doRollup, drill: () => doDrill(1) };
  document.querySelectorAll('#ops [data-op]').forEach(btn => btn.addEventListener('click', () => {
    document.querySelectorAll('#ops [data-op]').forEach(b => b.classList.remove('active')); btn.classList.add('active'); ops[btn.dataset.op]();
  }));
  $('sliceStyle').addEventListener('change', () => { document.querySelector('[data-op=slice]').click(); });
  (async function init() {
    cells = await (await fetch(window.OLAP_URLS.cube)).json();
    MON = ORDER.filter(m => cells.some(c => c.Month === m));
    document.querySelector('[data-op=slice]').click();
  })();
})();
