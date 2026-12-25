// Lineup Lab: interactive pitch (drag / tap to swap or substitute) + live win-probability from /lineup/api/
(function () {
  const CFG = JSON.parse(document.getElementById('lineup-config').textContent);
  const $ = id => document.getElementById(id);
  const COLORS = { GK: '#f59e0b', DEF: '#3b82f6', MID: '#8b5cf6', FWD: '#ef4444' };
  const NS = 'http://www.w3.org/2000/svg';
  const state = { matchId: CFG.selected, formation: CFG.default_formation, playStyle: CFG.default_style, venue: 'Home',
                  opp: null, assign: null, reflow: false };
  let last = null, committed = null, reqId = 0, sel = null, charts = {}, log = [], timer = null, tokens;
  const sgn = v => (v >= 0 ? '+' : '') + v.toFixed(1);

  // ------------------------------------------------------------ small helpers
  function el(tag, attrs, parent, text) {
    const e = document.createElementNS(NS, tag);
    Object.entries(attrs || {}).forEach(([k, v]) => e.setAttribute(k, v));
    if (text != null) e.textContent = text;
    if (parent) parent.appendChild(e);
    return e;
  }
  const csrf = () => document.querySelector('[name=csrfmiddlewaretoken]').value;
  function fillSelect(sel, values, current, extra) {
    sel.innerHTML = '';
    values.forEach(v => { const o = document.createElement('option'); o.value = v; o.textContent = v; sel.appendChild(o); });
    if (extra) { const o = document.createElement('option'); o.value = '__custom__'; o.textContent = 'Custom...'; sel.appendChild(o); }
    if (current != null) {
      if (![...sel.options].some(o => o.value === current)) { const o = document.createElement('option'); o.value = current; o.textContent = current; sel.insertBefore(o, sel.firstChild); }
      sel.value = current;
    }
  }
  const validFormation = f => /^\d(-\d){2,4}$/.test(f) && f.split('-').reduce((a, b) => a + +b, 0) === 10;

  // ------------------------------------------------------------ API
  async function api(action, extra) {
    const body = Object.assign({ action: action, match_id: state.matchId, formation: state.formation, playing_style: state.playStyle,
      venue: state.venue, opponent: state.opp, assignments: state.assign, reflow: state.reflow }, extra || {});
    const r = await fetch(window.LINEUP_API, { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrf() }, body: JSON.stringify(body) });
    if (!r.ok) throw new Error('HTTP ' + r.status);
    return r.json();
  }
  async function refresh(opts) {
    opts = opts || {};
    const id = ++reqId;
    let data;
    try { data = await api(opts.action || 'evaluate'); } catch (e) { $('errors').innerHTML = '<div class="alert alert-danger">Request failed: ' + e.message + '</div>'; return; }
    if (id !== reqId) return;               // a newer request is already in flight
    state.reflow = false;
    apply(data);
    const note = $('autoNote');
    if (data.auto) {                                   // best setup chosen for THIS match's opponent
      renderAuto(data.auto); committed = data.mine.win; log = []; renderLog();
    } else {
      if (note.dataset.auto === '1' && !note.dataset.mod && opts.action !== 'best_setups') { note.dataset.mod = '1'; note.insertAdjacentHTML('beforeend', ' <em class="text-muted">(you have changed it)</em>'); }
      if (committed === null) committed = data.mine.win;
      else if (opts.reason && opts.commit !== false) pushLog(opts.reason, data.mine.win);
    }
    renderDelta(data.mine.win);
    if (opts.action === 'best_setups') renderSetups(data.setups);
  }
  function schedule(opts, delay) { clearTimeout(timer); timer = setTimeout(() => refresh(opts), delay == null ? 120 : delay); }

  function apply(d) {
    last = d;
    state.assign = d.assignments; state.formation = d.formation; state.playStyle = d.playing_style; state.venue = d.venue;
    if (d.opponent) { state.opp.formation = d.opponent.formation; state.opp.style = d.opponent.style; }
    $('errors').innerHTML = (d.errors || []).map(e => '<div class="alert alert-warning py-2">' + e + '</div>').join('');
    syncControls();
    renderPitch(d.slots); renderBench(d.bench); renderKpis(d); renderBreakdown(d); renderCharts(d); renderContrib(d.slots);
  }

  // ------------------------------------------------------------ controls
  function syncControls() {
    fillSelect($('formation'), CFG.presets, state.formation, true);
    fillSelect($('oppFormation'), CFG.presets, state.opp.formation, true);
    $('venue').value = state.venue;
    document.querySelectorAll('#playStyle button').forEach(b => b.classList.toggle('active', b.dataset.v === state.playStyle));
    $('oppName').value = state.opp.name; $('oppStyle').value = state.opp.style;
    [['Attack', 'attack'], ['Midfield', 'midfield'], ['Defense', 'defense']].forEach(([n, k]) => { $('opp' + n).value = state.opp[k]; $('v' + n).textContent = Math.round(state.opp[k]); });
    $('scouted').textContent = state.opp.scouted ? 'scouted profile' : 'placeholder ratings';
    $('scouted').className = 'badge ' + (state.opp.scouted ? 'bg-success' : 'bg-secondary');
    $('formLabel').textContent = '- ' + state.formation;
  }
  function loadMatch(id) {
    const m = CFG.matches.find(x => x.id === id);
    state.matchId = m ? m.id : null;
    state.opp = m ? Object.assign({}, m.opponent) : { name: 'Custom opponent', style: 'Unknown', formation: '4-4-2', attack: 72, midfield: 72, defense: 70, scouted: false };
    state.venue = m && CFG.venues.includes(m.venue) ? m.venue : 'Home';
  }
  function bindFormation(selId, rowId, inputId, btnId, get, set) {
    $(selId).addEventListener('change', e => {
      if (e.target.value === '__custom__') { $(rowId).classList.remove('d-none'); $(inputId).focus(); return; }
      $(rowId).classList.add('d-none'); set(e.target.value);
    });
    $(btnId).addEventListener('click', () => {
      const v = $(inputId).value.trim();
      if (!validFormation(v)) { alert('Use 10 outfield players, e.g. 4-1-2-3 or 3-5-2.'); return; }
      $(rowId).classList.add('d-none'); set(v);
    });
  }

  function initControls() {
    $('match').innerHTML = CFG.matches.length ? CFG.matches.map(m => `<option value="${m.id}">${m.date} - ${m.name} (${m.venue})</option>`).join('') : '<option value="">(no upcoming match)</option>';
    fillSelect($('venue'), CFG.venues, 'Home');
    fillSelect($('oppStyle'), CFG.styles, 'Unknown');
    $('playStyle').innerHTML = CFG.play_styles.map(s => `<button type="button" class="btn btn-outline-primary" data-v="${s}">${s}</button>`).join('');
    loadMatch(CFG.selected); if (CFG.selected) $('match').value = CFG.selected;

    $('match').addEventListener('change', e => { loadMatch(+e.target.value); state.assign = null; refresh({ action: 'auto_setup' }); });
    $('btnAuto').addEventListener('click', () => { state.assign = null; refresh({ action: 'auto_setup' }); });
    $('venue').addEventListener('change', e => { state.venue = e.target.value; refresh({ reason: 'Venue -> ' + state.venue }); });
    $('playStyle').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; state.playStyle = b.dataset.v; refresh({ reason: 'Playing style -> ' + b.dataset.v }); });
    bindFormation('formation', 'formationCustomRow', 'formationCustom', 'formationApply', () => state.formation,
      v => { const old = state.formation; state.formation = v; state.reflow = true; refresh({ reason: `Formation ${old} -> ${v}` }); });
    bindFormation('oppFormation', 'oppFormationCustomRow', 'oppFormationCustom', 'oppFormationApply', () => state.opp.formation,
      v => { const old = state.opp.formation; state.opp.formation = v; refresh({ reason: `Opponent formation ${old} -> ${v}` }); });
    $('oppStyle').addEventListener('change', e => { state.opp.style = e.target.value; refresh({ reason: 'Opponent style -> ' + e.target.value }); });
    $('oppName').addEventListener('change', e => { state.opp.name = e.target.value; });
    [['Attack', 'attack'], ['Midfield', 'midfield'], ['Defense', 'defense']].forEach(([n, k]) => {
      const inp = $('opp' + n);
      inp.addEventListener('input', () => { state.opp[k] = +inp.value; $('v' + n).textContent = inp.value; schedule({ commit: false }, 80); });
      inp.addEventListener('change', () => { state.opp[k] = +inp.value; refresh({ reason: `Opponent ${k} -> ${inp.value}` }); });
    });
    $('btnOptimize').addEventListener('click', () => refresh({ action: 'optimize', reason: 'Auto-optimized XI' }));
    $('btnReset').addEventListener('click', () => { state.assign = null; refresh({ reason: 'Reset to best XI' }); });
    $('btnApplyBest').addEventListener('click', () => { if (last) { state.assign = last.best.assignments; refresh({ reason: 'Applied best XI' }); } });
    $('btnSetups').addEventListener('click', () => { $('btnSetups').disabled = true; refresh({ action: 'best_setups', commit: false }).finally(() => { $('btnSetups').disabled = false; }); });
    $('btnSaveOpp').addEventListener('click', async () => {
      const r = await api('save_opponent');
      $('errors').innerHTML = r.ok ? '<div class="alert alert-success py-2">Opponent profile saved.</div>' : '<div class="alert alert-danger py-2">' + r.error + '</div>';
      if (r.ok) state.opp.scouted = true, syncControls();
    });
  }

  // ------------------------------------------------------------ pitch
  function drawPitch() {
    const svg = $('pitch'); svg.innerHTML = '';
    el('rect', { width: 100, height: 140, rx: 3, fill: '#1f6b3a' }, svg);
    for (let i = 0; i < 7; i++) el('rect', { x: 2, y: 2 + i * 136 / 7, width: 96, height: 136 / 7, fill: i % 2 ? '#2a8044' : '#2e8b4a' }, svg);
    const g = el('g', { fill: 'none', stroke: '#fff', 'stroke-width': .7, opacity: .9 }, svg);
    [['rect', { x: 2, y: 2, width: 96, height: 136 }], ['line', { x1: 2, y1: 70, x2: 98, y2: 70 }], ['circle', { cx: 50, cy: 70, r: 9 }],
     ['rect', { x: 22, y: 2, width: 56, height: 22 }], ['rect', { x: 36, y: 2, width: 28, height: 9 }],
     ['rect', { x: 22, y: 116, width: 56, height: 22 }], ['rect', { x: 36, y: 129, width: 28, height: 9 }],
     ['path', { d: 'M40 24 A10 10 0 0 0 60 24' }], ['path', { d: 'M40 116 A10 10 0 0 1 60 116' }]].forEach(([t, a]) => el(t, a, g));
    tokens = el('g', { id: 'tokens' }, svg);
  }
  function renderPitch(slots) {
    tokens.innerHTML = '';
    slots.forEach(s => {
      const g = el('g', { class: 'pl', 'data-i': s.i }, tokens);
      el('title', {}, g, `${s.name} - natural ${s.natural}, playing ${s.slot} (fit ${Math.round(s.fit * 100)}%) - score ${s.score} - ${s.status} - contribution ${sgn(s.contribution)} pts`);
      if (sel && sel.type === 'slot' && sel.i === s.i) el('circle', { cx: s.x, cy: s.y, r: 7.6, fill: 'none', stroke: '#0dcaf0', 'stroke-width': 1 }, g);
      const off = s.fit < 1, lim = s.gate === 'Review';
      const c = el('circle', { class: 'body', cx: s.x, cy: s.y, r: 5.6, fill: COLORS[s.natural], stroke: off ? '#ff4d4f' : lim ? '#ffc107' : '#fff', 'stroke-width': off || lim ? 1.4 : .8 }, g);
      if (off || lim) c.setAttribute('stroke-dasharray', '1.6 1');
      el('text', { x: s.x, y: s.y, dy: 1.3, 'text-anchor': 'middle', 'font-size': 4, 'font-weight': 700, fill: '#fff' }, g, Math.round(s.eff));
      el('text', { x: s.x, y: s.y - 7.8, 'text-anchor': 'middle', 'font-size': 2.6, fill: '#fff', opacity: .85 }, g, s.slot);
      const nm = { x: s.x, y: s.y, dy: 10.4, 'text-anchor': 'middle', 'font-size': 3.3, 'font-weight': 600 };
      el('text', Object.assign({}, nm, { fill: 'none', stroke: '#0b2f18', 'stroke-width': 1.1, 'stroke-linejoin': 'round' }), g, s.short);
      el('text', Object.assign({}, nm, { fill: '#fff' }), g, s.short);
      if (off) el('text', { x: s.x, y: s.y, dy: 14, 'text-anchor': 'middle', 'font-size': 2.8, 'font-weight': 700, fill: '#ffb3b3' }, g, Math.round(s.fit * 100) + '% fit');
    });
  }
  function renderBench(bench) {
    $('bench').innerHTML = bench.map(p => `<div class="bench-item${sel && sel.type === 'bench' && sel.id === p.player_id ? ' sel' : ''}" data-pid="${p.player_id}" title="${p.name} - ${p.status}">
      <span class="tag" style="background:${COLORS[p.position]}">${p.position}</span>${p.name} <strong>${Math.round(p.score)}</strong>${p.gate === 'Review' ? ' <span class="badge bg-warning text-dark">Ltd</span>' : ''}</div>`).join('') || '<span class="text-muted small">No one left on the bench.</span>';
  }

  // ------------------------------------------------------------ drag / tap interactions
  function nameOf(id) { const s = last.slots.find(x => x.player_id === id); if (s) return s.name; const b = last.bench.find(x => x.player_id === id); return b ? b.name : '#' + id; }
  function doSwap(i, j) {
    const a = state.assign.slice(), t = a[i]; a[i] = a[j]; a[j] = t; state.assign = a; sel = null;
    refresh({ reason: `Swap ${nameOf(a[j])} <-> ${nameOf(a[i])}` });
  }
  function doSub(i, pid) {
    const out = state.assign[i], a = state.assign.slice(); a[i] = pid; state.assign = a; sel = null;
    refresh({ reason: `${nameOf(pid)} in for ${nameOf(out)} (${last.slots[i].slot})` });
  }
  function clickSlot(i) {
    if (!sel) sel = { type: 'slot', i }; else if (sel.type === 'slot') { if (sel.i === i) sel = null; else return doSwap(sel.i, i); } else return doSub(i, sel.id);
    renderPitch(last.slots); renderBench(last.bench);
  }
  function clickBench(pid) {
    if (sel && sel.type === 'slot') return doSub(sel.i, pid);
    sel = sel && sel.type === 'bench' && sel.id === pid ? null : { type: 'bench', id: pid };
    renderPitch(last.slots); renderBench(last.bench);
  }
  function startDrag(e, kind, key, node) {
    if (e.button > 0) return;
    const x0 = e.clientX, y0 = e.clientY; let moved = false, ghost = null;
    const svg = $('pitch'), k = 100 / svg.getBoundingClientRect().width;
    const move = ev => {
      const dx = ev.clientX - x0, dy = ev.clientY - y0;
      if (!moved && Math.hypot(dx, dy) < 6) return;
      if (!moved) {
        moved = true;
        if (kind === 'slot') { node.classList.add('dragging'); node.style.pointerEvents = 'none'; }
        else { ghost = node.cloneNode(true); ghost.classList.add('bench-ghost'); document.body.appendChild(ghost); }
      }
      if (kind === 'slot') node.setAttribute('transform', `translate(${dx * k},${dy * k})`);
      else { ghost.style.left = ev.clientX + 8 + 'px'; ghost.style.top = ev.clientY + 8 + 'px'; }
      document.querySelectorAll('.pl.drop-target').forEach(n => n.classList.remove('drop-target'));
      const t = document.elementFromPoint(ev.clientX, ev.clientY), tg = t && t.closest && t.closest('g.pl');
      if (tg && tg !== node) tg.classList.add('drop-target');
    };
    const up = ev => {
      window.removeEventListener('pointermove', move); window.removeEventListener('pointerup', up); window.removeEventListener('pointercancel', up);
      document.querySelectorAll('.pl.drop-target').forEach(n => n.classList.remove('drop-target'));
      if (ghost) ghost.remove();
      if (kind === 'slot') { node.style.pointerEvents = ''; node.classList.remove('dragging'); node.removeAttribute('transform'); }
      if (!moved) return kind === 'slot' ? clickSlot(key) : clickBench(key);
      const t = document.elementFromPoint(ev.clientX, ev.clientY), tg = t && t.closest && t.closest('g.pl');
      if (!tg) return;
      const j = +tg.dataset.i;
      if (kind === 'slot') { if (j !== key) doSwap(key, j); } else doSub(j, key);
    };
    window.addEventListener('pointermove', move); window.addEventListener('pointerup', up); window.addEventListener('pointercancel', up);
    e.preventDefault();
  }
  function initDrag() {
    $('pitch').addEventListener('pointerdown', e => { const g = e.target.closest('g.pl'); if (g) startDrag(e, 'slot', +g.dataset.i, g); });
    $('bench').addEventListener('pointerdown', e => { const b = e.target.closest('.bench-item'); if (b) startDrag(e, 'bench', +b.dataset.pid, b); });
  }

  // ------------------------------------------------------------ panels
  function renderKpis(d) {
    $('winMine').textContent = d.mine.win.toFixed(1) + '%';
    $('winBest').textContent = d.best.win.toFixed(1) + '%';
    const gap = d.best.win - d.mine.win;
    $('bestNote').textContent = gap > 0.05 ? `Your XI is ${gap.toFixed(1)} pts below the best XI found.` : 'Your XI is at (or above) the best the system could find.';
    $('btnApplyBest').disabled = gap <= 0.05;
  }
  function renderDelta(win) {
    const d = win - committed;
    $('winDelta').innerHTML = log.length ? `Last change: <strong class="${log[0].delta >= 0 ? 'text-success' : 'text-danger'}">${sgn(log[0].delta)} pts</strong> (${log[0].reason})`
      : '&nbsp;';
    if (Math.abs(d) > 0.05 && !log.length) $('winDelta').textContent = sgn(d) + ' pts';
  }
  function renderAuto(a) {
    const n = $('autoNote'); n.dataset.auto = '1'; delete n.dataset.mod; n.classList.remove('d-none');
    n.innerHTML = `<strong>Best setup for ${a.opponent}</strong> (${a.opponent_style} style, ${a.opponent_formation}): <strong>${a.formation}, ${a.playing_style}</strong> - ${a.win.toFixed(1)}% win probability.`
      + (a.alternatives.length ? ` Next best: ${a.alternatives.map(x => `${x.formation} ${x.playing_style} (${x.win.toFixed(1)}%)`).join(', ')}.` : '')
      + ' Change anything below and the number follows.';
  }
  function pushLog(reason, win) {
    log.unshift({ reason, delta: win - committed, win }); committed = win; log = log.slice(0, 14); renderLog();
  }
  function renderLog() {
    if (!log.length) { $('logList').innerHTML = '<li class="list-group-item text-muted">No changes yet.</li>'; return; }
    $('logList').innerHTML = log.map(l => `<li class="list-group-item d-flex justify-content-between"><span>${l.reason}</span><span class="${l.delta >= 0 ? 'text-success' : 'text-danger'} fw-bold">${sgn(l.delta)} &rarr; ${l.win.toFixed(1)}%</span></li>`).join('');
  }
  function renderBreakdown(d) {
    const m = d.mine, w = m.weights;
    const row = (a, b, cls) => `<tr class="${cls || ''}"><td>${a}</td><td class="text-end text-nowrap">${b}</td></tr>`;
    $('breakdown').innerHTML =
      row(`Baseline win rate vs ${d.opponent.style} <span class="text-muted small">(${m.style_sample} matches, smoothed; won ${d.wins}/${d.played})</span>`, m.baseline.toFixed(1) + '%') +
      row(`Matchup index ${m.index.toFixed(1)} <span class="text-muted small">(att ${m.duels.attack >= 0 ? '+' : ''}${m.duels.attack}, mid ${m.duels.midfield >= 0 ? '+' : ''}${m.duels.midfield}, def ${m.duels.defense >= 0 ? '+' : ''}${m.duels.defense}; weights ${w.attack}/${w.midfield}/${w.defense})</span>`, sgn(m.matchup_effect) + ' pts') +
      row(`${d.playing_style} plan vs ${d.opponent.style}: payoff ${m.plan_payoff} vs avg ${m.plan_reference}`, sgn(m.plan_effect) + ' pts') +
      row(`Venue: ${d.venue}`, sgn(m.venue_effect) + ' pts') +
      row('Estimated win probability (limited to 5-95%)', m.win.toFixed(1) + '%', 'table-primary fw-bold');
  }
  function renderCharts(d) {
    const r = d.mine.ratings, o = d.mine.opp_ratings;
    const duel = { labels: ['Our attack vs their defence', 'Midfield duel', 'Our defence vs their attack'],
      datasets: [{ label: 'Us', data: [r.attack, r.midfield, r.defense], backgroundColor: '#0d6efd' }, { label: 'Opponent', data: [o.defense, o.midfield, o.attack], backgroundColor: '#dc3545' }] };
    const sty = { labels: d.by_style.map(x => x.style), datasets: [{ data: d.by_style.map(x => x.win), backgroundColor: d.by_style.map(x => x.style === d.playing_style ? '#198754' : '#adb5bd') }] };
    if (!charts.duel) {
      charts.duel = new Chart($('duelChart'), { type: 'bar', data: duel, options: { animation: { duration: 250 }, scales: { y: { min: 40, max: 100 } } } });
      charts.style = new Chart($('styleChart'), { type: 'bar', data: sty, options: { animation: { duration: 250 }, scales: { y: { min: 0, max: 100 } }, plugins: { legend: { display: false } } } });
    } else { charts.duel.data = duel; charts.duel.update(); charts.style.data = sty; charts.style.update(); }
  }
  function renderContrib(slots) {
    $('contribBody').innerHTML = slots.map(s => `<tr><td><span class="tag" style="background:${COLORS[s.slot]}">${s.slot}</span></td><td>${s.name}${s.gate === 'Review' ? ' <span class="badge bg-warning text-dark">Ltd</span>' : ''}</td>
      <td>${s.natural}</td><td class="${s.fit < 1 ? 'text-danger fw-bold' : ''}">${Math.round(s.fit * 100)}%</td><td>${s.eff.toFixed(1)}</td>
      <td class="${s.contribution < 0 ? 'text-danger' : 'text-success'}">${sgn(s.contribution)}</td></tr>`).join('');
  }
  function renderSetups(rows) {
    $('setupsCard').classList.remove('d-none');
    $('setupsBody').innerHTML = rows.map((r, i) => `<tr><td>${i + 1}</td><td>${r.formation}</td><td>${r.playing_style}</td><td><strong>${r.win.toFixed(1)}%</strong></td>
      <td class="${r.win - last.mine.win >= 0 ? 'text-success' : 'text-danger'}">${sgn(r.win - last.mine.win)}</td><td><button class="btn btn-sm btn-outline-primary" data-i="${i}">Apply</button></td></tr>`).join('');
    $('setupsBody').onclick = e => {
      const b = e.target.closest('button'); if (!b) return; const r = rows[+b.dataset.i];
      state.formation = r.formation; state.playStyle = r.playing_style; state.assign = r.assignments;
      refresh({ reason: `Applied setup ${r.formation} / ${r.playing_style}` });
    };
  }

  // ------------------------------------------------------------ start
  initControls(); drawPitch(); initDrag();
  refresh({ action: 'auto_setup' });
})();
