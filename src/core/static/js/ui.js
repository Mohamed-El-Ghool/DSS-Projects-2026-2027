// Theme (light / dark) + shared chart helpers.
(function () {
  const root = document.documentElement;
  const css = n => getComputedStyle(root).getPropertyValue(n).trim();
  const Q = window.Q = { css: css, c: i => css('--c' + i), theme: () => root.getAttribute('data-bs-theme') || 'light' };

  Q.chartDefaults = function () {
    if (!window.Chart) return;
    const D = Chart.defaults;
    D.color = css('--muted'); D.borderColor = css('--line');
    D.font.family = '"Hanken Grotesk", system-ui, sans-serif'; D.font.size = 12;
    D.responsive = true; D.maintainAspectRatio = false;
    D.plugins.legend.labels.usePointStyle = true; D.plugins.legend.labels.boxWidth = 8; D.plugins.legend.labels.boxHeight = 8;
    D.plugins.tooltip.backgroundColor = css('--tip-bg'); D.plugins.tooltip.titleColor = '#fff'; D.plugins.tooltip.bodyColor = '#dbe4f0';
    D.plugins.tooltip.padding = 10; D.plugins.tooltip.cornerRadius = 8; D.plugins.tooltip.boxPadding = 4;
    D.elements.bar.borderRadius = 5; D.elements.line.borderWidth = 2.2; D.elements.point.radius = 2.5; D.elements.point.hoverRadius = 5;
    D.datasets.bar.maxBarThickness = 38;
  };
  Q._cur = [];
  Q.chart = function (id, cfg) { const el = document.getElementById(id); if (!el) return null; const c = new Chart(el, cfg); Q._cur.push(c); return c; };
  // Q.page(build): run build() now and again (after destroying its charts) whenever the theme changes, so colours always match.
  Q.page = function (build) {
    const run = () => { Q._cur.forEach(c => { try { c.destroy(); } catch (e) {} }); Q._cur = []; build(); };
    run(); window.addEventListener('themechange', run); return run;
  };
  Q.fade = (hex, a) => { const m = hex.replace('#', ''); const n = parseInt(m.length === 3 ? m.split('').map(c => c + c).join('') : m, 16); return `rgba(${n >> 16},${(n >> 8) & 255},${n & 255},${a})`; };
  Q.spark = function (canvas, data, color) {
    if (!canvas || !window.Chart || data.length < 2) return;
    Q._cur.push(new Chart(canvas, { type: 'line', data: { labels: data.map((_, i) => i), datasets: [{ data: data, borderColor: color, borderWidth: 2, pointRadius: 0, tension: .35, fill: false }] },
      options: { animation: false, events: [], plugins: { legend: { display: false }, tooltip: { enabled: false } }, scales: { x: { display: false }, y: { display: false } } } }));
  };

  function setTheme(t, persist) {
    root.setAttribute('data-bs-theme', t);
    if (persist) { try { localStorage.setItem('theme', t); } catch (e) {} }
    document.querySelectorAll('[data-theme-icon]').forEach(i => { i.className = 'bi ' + (t === 'dark' ? 'bi-sun' : 'bi-moon-stars'); });
    document.querySelectorAll('[data-theme-toggle]').forEach(b => b.setAttribute('aria-label', t === 'dark' ? 'Switch to light mode' : 'Switch to dark mode'));
    Q.chartDefaults();
    if (window.Chart) Object.values(Chart.instances).forEach(c => { try { c.update('none'); } catch (e) {} });
    window.dispatchEvent(new CustomEvent('themechange', { detail: t }));
  }
  Q.setTheme = setTheme;
  document.addEventListener('click', e => { if (e.target.closest('[data-theme-toggle]')) setTheme(Q.theme() === 'dark' ? 'light' : 'dark', true); });
  Q.chartDefaults();
  setTheme(Q.theme(), false);
})();
