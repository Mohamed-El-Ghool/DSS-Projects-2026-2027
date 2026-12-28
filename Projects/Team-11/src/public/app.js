'use strict';

const state = {
  catalog: null,
  presets: [],
  activeSqlId: 'sql-1',
  activeSqlRows: [],
  activeOlapOp: 'rollup',
  activeOlapRows: [],
  decisionResult: null,
  overviewData: null,
  activeOverviewTable: 'stores'
};

const fmtNum = (n) => Number(n).toLocaleString('en-US', { maximumFractionDigits: 2 });
const fmtEgp = (n) => `${Number(n).toLocaleString('en-US', { maximumFractionDigits: 0 })} ج.م`;
const fmtCompact = (n) => {
  const num = Number(n);
  if (Math.abs(num) >= 1_000_000) return `${(num / 1_000_000).toFixed(1)}M`;
  if (Math.abs(num) >= 1_000) return `${Math.round(num / 1_000).toLocaleString('en-US')}K+`;
  return fmtNum(num);
};

const TAB_META_AR = {
  overview: { title: 'لوحة القيادة والمؤشرات', crumb: '01 · النظرة العامة' },
  sql: { title: 'مستكشف تحليلات SQL', crumb: '02 · تحليل SQL' },
  olap: { title: 'مكعب البيانات OLAP', crumb: '03 · مكعب OLAP' },
  decision: { title: 'نموذج القرار ومصفوفة العوائد', crumb: '04 · نموذج القرار' },
  whatif: { title: 'محاكي ماذا لو (What-If)', crumb: '05 · تحليل الحساسية' }
};

const SQL_PRESET_AR = {
  'sql-1': {
    title: 'الدورات عالية الهدر أو العجز للمنتجات سريعة التلف (2026)',
    description: 'تصفية دورات عام 2026 للمنتجات سريعة التلف التي وصل فيها الفائض أو العجز إلى 80 وحدة فأكثر.'
  },
  'sql-2': {
    title: 'ملخص مؤشرات إعادة التوريد على مستوى الفروع',
    description: 'تجميع الطلب والإيرادات وتكلفة التلف وغرامات النفاد وأدنى وأعلى وإجمالي ربح لجميع الفروع الـ 5.'
  },
  'sql-3': {
    title: 'المنتجات والفروع ذات تكلفة الاحتكاك المرتفعة (HAVING)',
    description: 'استخدام GROUP BY وHAVING لعزل الأزواج (منتج × فرع) التي تتجاوز خسائرها من الهدر والنفاد 45,000 ج.م.'
  },
  'sql-4': {
    title: 'معدل تلبية الطلب حسب الفئة: مواسم الذروة مقابل العادية',
    description: 'مقارنة متوسط الطلب ونسبة التلبية (Fill Rate %) وصافي الربح بين مواسم الذروة والمواسم العادية.'
  },
  'sql-5': {
    title: 'احتمالات حالات الطلب التاريخية (مصدر EMV)',
    description: 'حساب التكرار النسبي لحالات الطلب (منخفض / متوسط / مرتفع) ومتوسط الطلب لكل فئة لتغذية نموذج EMV.'
  }
};

const COLUMN_LABELS_AR = {
  week_start_date: 'بداية الأسبوع',
  quarter: 'الربع',
  store_name: 'اسم الفرع',
  store_code: 'كود الفرع',
  store_size: 'حجم الفرع',
  city: 'المدينة',
  region: 'المنطقة',
  product_name: 'اسم المنتج',
  sku: 'كود الصنف',
  category: 'الفئة',
  sub_category: 'الفئة الفرعية',
  ordered_qty: 'الكمية المطلوبة',
  demand_qty: 'الطلب الفعلي',
  leftover_qty: 'الفائض المتبقي',
  total_leftover: 'إجمالي الفائض',
  total_leftover_units: 'إجمالي وحدات الفائض',
  unmet_demand_qty: 'العجز غير الملبى',
  total_unmet: 'إجمالي العجز',
  total_unmet_units: 'إجمالي وحدات العجز',
  inefficiency_cost: 'تكلفة الهدر والعجز',
  total_friction_cost: 'إجمالي تكلفة الاحتكاك',
  friction_cost: 'تكلفة الاحتكاك',
  net_profit: 'صافي الربح',
  total_net_profit: 'إجمالي صافي الربح',
  avg_cycle_profit: 'متوسط ربح الدورة',
  avg_profit: 'متوسط الربح',
  worst_cycle_profit: 'أسوأ ربح لدورة',
  best_cycle_profit: 'أعلى ربح لدورة',
  total_cycles: 'عدد الدورات',
  cycles: 'عدد الدورات',
  cycles_analyzed: 'الدورات المحللة',
  cycle_count: 'عدد الدورات',
  total_demand: 'إجمالي الطلب',
  total_demand_units: 'إجمالي وحدات الطلب',
  total_sold: 'إجمالي المباع',
  total_sold_units: 'إجمالي الوحدات المباعة',
  avg_weekly_demand: 'متوسط الطلب الأسبوعي',
  avg_demand: 'متوسط الطلب',
  avg_demand_q4: 'متوسط طلب الربع الرابع',
  avg_regime_demand: 'متوسط طلب الحالة',
  min_regime_demand: 'أدنى طلب',
  max_regime_demand: 'أقصى طلب',
  total_revenue: 'إجمالي الإيرادات',
  slice_revenue: 'إيرادات الشريحة',
  slice_net_profit: 'صافي ربح الشريحة',
  total_waste_cost: 'إجمالي تكلفة الهدر',
  total_stockout_penalty: 'إجمالي غرامة النفاد',
  fill_rate_pct: 'نسبة تلبية الطلب %',
  season_type: 'نوع الموسم',
  season: 'الموسم',
  year: 'السنة',
  year_level: 'مستوى السنة',
  quarter_level: 'مستوى الربع',
  month: 'الشهر',
  month_name: 'اسم الشهر',
  time_level: 'المستوى الزمني',
  category_level: 'مستوى الفئة',
  sub_category_level: 'المستوى الفرعي',
  demand_regime: 'حالة الطلب',
  observations: 'عدد المشاهدات',
  probability_pct: 'الاحتمال %',
  share_pct: 'النسبة %'
};

const VALUE_LABELS_AR = {
  Low: 'طلب منخفض (Low)',
  Medium: 'طلب متوسط (Medium)',
  High: 'طلب مرتفع (High)',
  Electronics: 'إلكترونيات (Electronics)',
  'Fresh Grocery': 'بقالة طازجة (Fresh Grocery)',
  'Home Appliances': 'أجهزة منزلية (Home Appliances)',
  'Personal Care': 'عناية شخصية (Personal Care)',
  'Greater Cairo': 'القاهرة الكبرى',
  'Delta & Coast': 'الدلتا والساحل',
  'Upper Egypt': 'صعيد مصر',
  Large: 'كبير',
  Small: 'صغير',
  'Peak Season': 'موسم ذروة',
  'Regular Season': 'موسم عادي',
  Winter: 'الشتاء',
  Spring: 'الربيع',
  Summer: 'الصيف',
  Autumn: 'الخريف',
  'ALL REGIONS (Grand Total)': 'جميع المناطق (الإجمالي الكلي)',
  'ALL YEARS (Region Subtotal)': 'جميع السنوات (مجموع المنطقة)',
  'ALL YEARS (Grand Total)': 'جميع السنوات (الإجمالي الكلي)',
  'ALL QUARTERS (Year Subtotal)': 'جميع الأرباع (مجموع السنة)',
  'ALL CATEGORIES (Grand Total)': 'جميع الفئات (الإجمالي الكلي)',
  'ALL SUB-CATEGORIES (Category Subtotal)': 'جميع الفئات الفرعية (مجموع الفئة)',
  'ALL YEARS': 'جميع السنوات',
  ALL: 'الكل'
};

const ICONS = {
  wallet: `<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12V7H5a2 2 0 0 1 0-4h14v4"/><path d="M3 5v14a2 2 0 0 0 2 2h16v-5"/><path d="M18 12a2 2 0 0 0 0 4h4v-4Z"/></svg>`,
  db: `<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/><path d="M3 12c0 1.66 4 3 9 3s9-1.34 9-3"/></svg>`,
  cube: `<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/></svg>`,
  alert: `<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10.29 3.86 1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>`,
  matrix: `<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18"/><path d="M9 21V9"/></svg>`,
  sliders: `<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="4" y1="21" x2="4" y2="14"/><line x1="4" y1="10" x2="4" y2="3"/><line x1="12" y1="21" x2="12" y2="12"/><line x1="12" y1="8" x2="12" y2="3"/><line x1="20" y1="21" x2="20" y2="16"/><line x1="20" y1="12" x2="20" y2="3"/></svg>`,
  trend: `<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/><polyline points="16 7 22 7 22 13"/></svg>`,
  box: `<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16Z"/><path d="m3.3 7 8.7 5 8.7-5"/><path d="M12 22V12"/></svg>`
};

function translateCellValue(col, val) {
  if (col === 'store_size' && val === 'Medium') return 'متوسط';
  return VALUE_LABELS_AR[val] || val;
}

async function apiGet(url) {
  const res = await fetch(url);
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || 'فشل الطلب');
  return data;
}

async function apiPost(url, payload) {
  const res = await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || 'فشل الطلب');
  return data;
}

function escapeHtml(text) {
  return String(text)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;');
}

function filterRowsByQuery(rows, query) {
  const q = String(query || '').trim().toLowerCase();
  if (!q) return rows;
  return rows.filter((row) =>
    Object.entries(row).some(([col, val]) => {
      const text = `${val} ${translateCellValue(col, val)}`.toLowerCase();
      return text.includes(q);
    })
  );
}

function renderStatusTag(col, rawVal, translated) {
  if (col === 'store_size') {
    const tone = rawVal === 'Large' ? 'is-green' : rawVal === 'Medium' ? 'is-orange' : 'is-red';
    return `<span class="status-pill-tag ${tone}">${escapeHtml(translated)}</span>`;
  }
  if (col === 'demand_regime') {
    const tone = rawVal === 'High' ? 'is-green' : rawVal === 'Medium' ? 'is-orange' : 'is-red';
    return `<span class="status-pill-tag ${tone}">${escapeHtml(translated)}</span>`;
  }
  if (col === 'season_type') {
    const tone = rawVal === 'Peak Season' ? 'is-orange' : 'is-green';
    return `<span class="status-pill-tag ${tone}">${escapeHtml(translated)}</span>`;
  }
  return escapeHtml(translated);
}

function renderDataTable(rows, options = {}) {
  if (!rows || rows.length === 0) {
    return '<p class="muted" style="padding:14px;">لا توجد صفوف مطابقة لهذا الاختيار.</p>';
  }
  const cols = Object.keys(rows[0]);
  const highlightFn = options.rowClassFn || (() => '');

  const thead = cols
    .map((c) => `<th>${escapeHtml(COLUMN_LABELS_AR[c] || c.replace(/_/g, ' '))}</th>`)
    .join('');

  const tbody = rows
    .map((row) => {
      const cls = highlightFn(row);
      const tds = cols
        .map((c) => {
          const val = row[c];
          if (typeof val === 'number') {
            if (c === 'year' || c === 'month') {
              return `<td class="num">${val}</td>`;
            }
            const colorCls =
              c.includes('profit') || c === 'emv'
                ? val >= 0
                  ? 'pos'
                  : 'neg'
                : '';
            return `<td class="num ${colorCls}">${fmtNum(val)}</td>`;
          }
          const translated = translateCellValue(c, val);
          return `<td>${renderStatusTag(c, val, translated)}</td>`;
        })
        .join('');
      return `<tr class="${cls}">${tds}</tr>`;
    })
    .join('');

  return `<table><thead><tr>${thead}</tr></thead><tbody>${tbody}</tbody></table>`;
}

// ============================================================================
// Solid Reference Charts & Sparklines
// ============================================================================
function buildSmoothSparkline(values, strokeColor) {
  const pts = values && values.length >= 2 ? values : [10, 14, 12, 18, 15, 22];
  const min = Math.min(...pts);
  const max = Math.max(...pts);
  const span = max - min || 1;
  const w = 82;
  const h = 36;
  const pad = 4;

  const coords = pts.map((v, i) => ({
    x: pad + (i / (pts.length - 1)) * (w - pad * 2),
    y: pad + (1 - (v - min) / span) * (h - pad * 2)
  }));

  let d = `M ${coords[0].x.toFixed(1)} ${coords[0].y.toFixed(1)}`;
  for (let i = 1; i < coords.length; i++) {
    const prev = coords[i - 1];
    const curr = coords[i];
    const midX = ((prev.x + curr.x) / 2).toFixed(1);
    d += ` C ${midX} ${prev.y.toFixed(1)}, ${midX} ${curr.y.toFixed(1)}, ${curr.x.toFixed(1)} ${curr.y.toFixed(1)}`;
  }

  return `
    <svg viewBox="0 0 ${w} ${h}" width="${w}" height="${h}" class="sparkline-wrap" dir="ltr">
      <path d="${d}" fill="none" stroke="${strokeColor}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" />
    </svg>
  `;
}

function renderOrangeRingHeroCard(kpis) {
  const pct = Math.min(100, Math.max(0, Number(kpis.fill_rate_pct || 0)));
  const r = 41;
  const c = 2 * Math.PI * r;
  const dash = (pct / 100) * c;

  return `
    <button class="orange-hero-card" id="orange-hero-jump" type="button" title="الانتقال إلى نموذج القرار">
      <span class="orange-arrow" aria-hidden="true">&#8599;</span>
      <div class="ring-wrap">
        <svg viewBox="0 0 102 102" width="102" height="102">
          <circle cx="51" cy="51" r="${r}" fill="none" stroke="rgba(255,255,255,0.28)" stroke-width="8" />
          <circle
            cx="51" cy="51" r="${r}"
            fill="none"
            stroke="#ffffff"
            stroke-width="8"
            stroke-linecap="round"
            stroke-dasharray="${dash.toFixed(2)} ${c.toFixed(2)}"
            transform="rotate(-90 51 51)"
          />
        </svg>
        <div class="ring-center">${pct}%</div>
      </div>
      <div>
        <div class="orange-hero-num">${fmtNum(kpis.total_cycles)}</div>
        <div class="orange-hero-label">إجمالي دورات التوريد</div>
        <div class="orange-hero-sub">نسبة تلبية الطلب عبر 104 أسبوع و5 فروع</div>
      </div>
    </button>
  `;
}

function renderCategoryPillChart(categories) {
  if (!categories || categories.length === 0) return '';
  const width = 620;
  const height = 225;
  const padL = 54;
  const padR = 24;
  const padT = 24;
  const padB = 36;
  const plotW = width - padL - padR;
  const plotH = height - padT - padB;

  const palette = ['#e87817', '#2cc58b', '#4a9eff', '#c964cf'];
  const catNamesAr = {
    Electronics: 'إلكترونيات',
    'Fresh Grocery': 'بقالة طازجة',
    'Home Appliances': 'أجهزة منزلية',
    'Personal Care': 'عناية شخصية'
  };

  const maxVal =
    Math.max(...categories.map((c) => Math.max(c.net_profit, c.waste_cost + c.stockout_cost))) * 1.18 || 1;

  const groupW = plotW / categories.length;
  const pillW = 24;

  const grid = [0, 0.33, 0.66, 1].map((t) => {
    const val = t * maxVal;
    const y = padT + (1 - t) * plotH;
    return `
      <line x1="${padL}" y1="${y}" x2="${width - padR}" y2="${y}" stroke="#2b2b2e" stroke-dasharray="4,4" />
      <text x="${padL - 8}" y="${y + 4}" text-anchor="end" font-size="10.5" fill="#7f8089">${(val / 1000000).toFixed(1)}M</text>
    `;
  });

  const legendHtml =
    categories
      .map((c, idx) => {
        const color = palette[idx % palette.length];
        return `<span class="chart-legend-item"><span class="legend-dot" style="background:${color}"></span>${escapeHtml(catNamesAr[c.category] || c.category)}</span>`;
      })
      .join('') +
    `<span class="chart-legend-item"><span class="legend-dot" style="background:#e55353"></span>تكلفة الهدر والنفاد</span>`;

  const bars = categories
    .map((c, idx) => {
      const gx = padL + idx * groupW + groupW / 2;
      const color = palette[idx % palette.length];
      const friction = c.waste_cost + c.stockout_cost;
      const hProfit = Math.max(8, (Math.max(0, c.net_profit) / maxVal) * plotH);
      const hFriction = Math.max(8, (friction / maxVal) * plotH);
      const yProfit = padT + plotH - hProfit;
      const yFriction = padT + plotH - hFriction;
      const label = catNamesAr[c.category] || c.category;
      const delay = (idx * 0.06).toFixed(2);
      return `
        <rect class="svg-pill-bar" style="animation-delay:${delay}s" x="${gx - pillW - 4}" y="${yProfit}" width="${pillW}" height="${hProfit}" rx="7" fill="${color}">
          <title>${label} — صافي الربح: ${fmtEgp(c.net_profit)}</title>
        </rect>
        <text x="${gx - pillW / 2 - 4}" y="${yProfit - 7}" text-anchor="middle" font-size="10.5" font-weight="700" fill="${color}">${(c.net_profit / 1000000).toFixed(1)}M</text>

        <rect class="svg-pill-bar" style="animation-delay:${delay}s" x="${gx + 4}" y="${yFriction}" width="${pillW}" height="${hFriction}" rx="7" fill="#e55353">
          <title>${label} — تكلفة الهدر والنفاد: ${fmtEgp(friction)}</title>
        </rect>
        <text x="${gx + pillW / 2 + 4}" y="${yFriction - 7}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#e55353">${(friction / 1000000).toFixed(1)}M</text>

        <text x="${gx}" y="${height - 10}" text-anchor="middle" font-size="11.5" font-weight="700" fill="#f5f5f5">${escapeHtml(label)}</text>
      `;
    })
    .join('');

  return `
    <div class="chart-legend">${legendHtml}</div>
    <svg viewBox="0 0 ${width} ${height}" width="100%" height="220" dir="ltr">
      ${grid.join('')}
      ${bars}
    </svg>
  `;
}

function renderMonthlySvgChart(data) {
  if (!data || data.length === 0) return '';
  const width = 620;
  const height = 225;
  const padL = 54;
  const padR = 20;
  const padT = 22;
  const padB = 34;
  const plotW = width - padL - padR;
  const plotH = height - padT - padB;

  const vals = data.map((d) => d.net_profit);
  const minVal = Math.min(0, ...vals);
  const maxVal = Math.max(...vals) * 1.1;
  const span = maxVal - minVal || 1;

  const xAt = (i) => padL + (i / Math.max(1, data.length - 1)) * plotW;
  const yAt = (v) => padT + ((maxVal - v) / span) * plotH;

  const linePoints = data.map((d, i) => `${xAt(i).toFixed(1)},${yAt(d.net_profit).toFixed(1)}`).join(' ');
  const areaPoints = `${xAt(0).toFixed(1)},${yAt(0).toFixed(1)} ${linePoints} ${xAt(data.length - 1).toFixed(1)},${yAt(0).toFixed(1)}`;

  const gridLines = [0, 0.33, 0.66, 1].map((t) => {
    const val = minVal + t * span;
    const y = yAt(val);
    return `
      <line x1="${padL}" y1="${y}" x2="${width - padR}" y2="${y}" stroke="#2b2b2e" stroke-dasharray="4,4" />
      <text x="${padL - 8}" y="${y + 4}" text-anchor="end" font-size="10.5" fill="#7f8089">${Math.round(val / 1000)}k</text>
    `;
  });

  const xLabels = data
    .filter((_, i) => i % 4 === 0 || i === data.length - 1)
    .map((d) => {
      const idx = data.indexOf(d);
      return `<text x="${xAt(idx)}" y="${height - 10}" text-anchor="middle" font-size="10" fill="#7f8089">${d.period}</text>`;
    });

  const dots = data
    .map(
      (d, i) => `
      <circle cx="${xAt(i)}" cy="${yAt(d.net_profit)}" r="3.5" fill="#e87817" stroke="#1b1b1c" stroke-width="1.5">
        <title>${d.period}: صافي الربح ${fmtEgp(d.net_profit)} | الطلب ${fmtNum(d.total_demand)} وحدة</title>
      </circle>`
    )
    .join('');

  return `
    <svg viewBox="0 0 ${width} ${height}" width="100%" height="220" dir="ltr">
      ${gridLines.join('')}
      <polygon points="${areaPoints}" fill="rgba(232, 120, 23, 0.09)" />
      <polyline fill="none" stroke="#e87817" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" points="${linePoints}" />
      ${dots}
      ${xLabels.join('')}
    </svg>
  `;
}

function renderEmvSvgChart(payoffRows, winners) {
  const width = 560;
  const height = 205;
  const padL = 70;
  const padR = 24;
  const padT = 22;
  const padB = 34;
  const plotW = width - padL - padR;
  const plotH = height - padT - padB;

  const vals = payoffRows.map((r) => r.emv);
  const minVal = Math.min(0, ...vals);
  const maxVal = Math.max(0, ...vals) * 1.18 || 100;
  const span = maxVal - minVal || 1;
  const zeroY = padT + ((maxVal - 0) / span) * plotH;
  const colW = plotW / payoffRows.length;
  const barW = Math.min(44, colW * 0.5);

  const bars = payoffRows
    .map((r, i) => {
      const cx = padL + i * colW + colW / 2;
      const isWinner = r.orderQty === winners.emv;
      const valY = padT + ((maxVal - r.emv) / span) * plotH;
      const topY = Math.min(zeroY, valY);
      const h = Math.max(4, Math.abs(zeroY - valY));
      const fill = isWinner ? '#2cc58b' : r.emv >= 0 ? '#e87817' : '#e55353';
      const labelY = r.emv >= 0 ? topY - 7 : topY + h + 14;
      const delay = (i * 0.06).toFixed(2);
      return `
        <rect class="svg-pill-bar" style="animation-delay:${delay}s" x="${cx - barW / 2}" y="${topY}" width="${barW}" height="${h}" rx="7" fill="${fill}" />
        <text x="${cx}" y="${labelY}" text-anchor="middle" font-size="11.5" font-weight="700" fill="${fill}">${fmtNum(r.emv)}</text>
        <text x="${cx}" y="${height - 10}" text-anchor="middle" font-size="11.5" font-weight="${isWinner ? '700' : '500'}" fill="${isWinner ? '#2cc58b' : '#b4b5bc'}">Q=${r.orderQty}</text>
      `;
    })
    .join('');

  return `
    <svg viewBox="0 0 ${width} ${height}" width="100%" height="200" dir="ltr">
      <line x1="${padL}" y1="${zeroY}" x2="${width - padR}" y2="${zeroY}" stroke="#3b3b40" stroke-width="1.4" />
      <text x="${padL - 8}" y="${zeroY + 4}" text-anchor="end" font-size="10.5" fill="#7f8089">0</text>
      ${bars}
    </svg>
  `;
}

// ============================================================================
// Tab 1: Overview
// ============================================================================
function renderOverviewTables(filterTerm = '') {
  if (!state.overviewData) return;
  document.getElementById('store-table-wrap').innerHTML = renderDataTable(
    filterRowsByQuery(state.overviewData.byStore, filterTerm)
  );
  document.getElementById('regime-table-wrap').innerHTML = renderDataTable(
    filterRowsByQuery(state.overviewData.byRegime, filterTerm)
  );
}

async function loadOverview() {
  const data = await apiGet('/api/overview');
  state.overviewData = data;
  const k = data.kpis;
  const totalFriction = k.total_waste_cost + k.total_stockout_cost;

  const quickTiles = [
    {
      featured: true,
      tab: 'decision',
      icon: ICONS.wallet,
      title: 'صافي الربح الكلي',
      value: `${fmtCompact(k.total_net_profit)} EGP`
    },
    {
      featured: false,
      tab: 'sql',
      icon: ICONS.db,
      title: 'تحليل SQL المباشر',
      value: '5 Queries'
    },
    {
      featured: false,
      tab: 'olap',
      icon: ICONS.cube,
      title: 'مكعب OLAP',
      value: '4 Operations'
    },
    {
      featured: false,
      tab: 'decision',
      icon: ICONS.matrix,
      title: 'مصفوفة العوائد والندم',
      value: 'EMV & Savage'
    },
    {
      featured: false,
      tab: 'decision',
      icon: ICONS.alert,
      title: 'خسائر الفائض والنفاد',
      value: `${fmtCompact(totalFriction)} EGP`
    },
    {
      featured: false,
      tab: 'whatif',
      icon: ICONS.sliders,
      title: 'محاكي ماذا لو',
      value: 'Sensitivity'
    }
  ];

  document.getElementById('kpi-grid').innerHTML = quickTiles
    .map(
      (t) => `
      <button class="qa-tile ${t.featured ? 'is-featured' : ''}" data-jump-tab="${t.tab}" type="button">
        <div class="qa-ico">${t.icon}</div>
        <div>
          <div class="qa-title">${t.title}</div>
          <div class="qa-value">${t.value}</div>
        </div>
      </button>`
    )
    .join('');

  document.querySelectorAll('.qa-tile[data-jump-tab]').forEach((btn) => {
    btn.addEventListener('click', () => switchTab(btn.dataset.jumpTab));
  });

  document.getElementById('fillrate-gauge-box').innerHTML = renderOrangeRingHeroCard(k);
  const heroJump = document.getElementById('orange-hero-jump');
  if (heroJump) {
    heroJump.addEventListener('click', () => switchTab('decision'));
  }

  const profitSeries = data.monthlyTrend.slice(-10).map((m) => m.net_profit);
  const demandSeries = data.monthlyTrend.slice(-10).map((m) => m.total_demand);
  const altSeries = data.monthlyTrend.slice(0, 10).map((m) => m.net_profit);

  const statRows = [
    {
      tone: 'green',
      icon: ICONS.trend,
      value: fmtNum(k.total_sold_units),
      caption: 'إجمالي الوحدات المباعة',
      sparkColor: '#2cc58b',
      series: profitSeries
    },
    {
      tone: 'blue',
      icon: ICONS.wallet,
      value: `${(k.total_revenue / 1_000_000).toFixed(1)}M+`,
      caption: 'إجمالي الإيرادات (ج.م)',
      sparkColor: '#eab308',
      series: demandSeries
    },
    {
      tone: 'orchid',
      icon: ICONS.box,
      value: fmtNum(k.total_unmet_units),
      caption: 'وحدات الطلب غير الملبى',
      sparkColor: '#e55353',
      series: altSeries
    }
  ];

  document.getElementById('stats-stack').innerHTML = statRows
    .map(
      (row) => `
      <div class="stat-row-card">
        <div class="stat-left-info">
          <div class="stat-badge-ico ${row.tone}">${row.icon}</div>
          <div>
            <div class="stat-num">${row.value}</div>
            <div class="stat-caption">${row.caption}</div>
          </div>
        </div>
        ${buildSmoothSparkline(row.series, row.sparkColor)}
      </div>`
    )
    .join('');

  document.getElementById('category-chart').innerHTML = renderCategoryPillChart(data.byCategory);
  document.getElementById('monthly-chart').innerHTML = renderMonthlySvgChart(data.monthlyTrend);
  renderOverviewTables();
}

// ============================================================================
// Tab 2: SQL Analysis
// ============================================================================
async function initSqlTab() {
  const { presets } = await apiGet('/api/sql/presets');
  state.presets = presets;
  const listEl = document.getElementById('sql-preset-list');
  listEl.innerHTML = presets
    .map((p, idx) => {
      const ar = SQL_PRESET_AR[p.id] || {};
      return `
      <button class="sql-tile ${p.id === state.activeSqlId ? 'active' : ''}" data-id="${p.id}" type="button">
        <div class="sql-tile-num">Q${idx + 1}</div>
        <div>
          <div class="sql-tile-title">${escapeHtml(ar.title || p.title)}</div>
          <div class="sql-tile-tags">${p.concepts.join(' · ')}</div>
        </div>
      </button>`;
    })
    .join('');

  listEl.addEventListener('click', async (e) => {
    const btn = e.target.closest('.sql-tile');
    if (!btn) return;
    await runSqlQuery(btn.dataset.id);
  });

  const sqlFilter = document.getElementById('sql-table-filter');
  if (sqlFilter) {
    sqlFilter.addEventListener('input', (e) => {
      document.getElementById('sql-results').innerHTML = renderDataTable(
        filterRowsByQuery(state.activeSqlRows, e.target.value)
      );
    });
  }

  const copyBtn = document.getElementById('copy-sql-btn');
  if (copyBtn) {
    copyBtn.addEventListener('click', async () => {
      const sqlText = document.getElementById('sql-code').textContent || '';
      if (!sqlText) return;
      try {
        await navigator.clipboard.writeText(sqlText);
        copyBtn.textContent = 'تم النسخ';
        setTimeout(() => {
          copyBtn.textContent = 'نسخ SQL';
        }, 1400);
      } catch {}
    });
  }

  await runSqlQuery(state.activeSqlId);
}

async function runSqlQuery(id) {
  state.activeSqlId = id;
  document.querySelectorAll('.sql-tile').forEach((el) => {
    el.classList.toggle('active', el.dataset.id === id);
  });
  const { preset, rows } = await apiGet(`/api/sql/run?id=${encodeURIComponent(id)}`);
  state.activeSqlRows = rows;

  const ar = SQL_PRESET_AR[preset.id] || {};
  document.getElementById('sql-title').textContent = ar.title || preset.title;
  document.getElementById('sql-desc').textContent = ar.description || preset.description;
  document.getElementById('sql-concepts').innerHTML = preset.concepts
    .map((c) => `<span class="badge-pill">${escapeHtml(c)}</span>`)
    .join('');
  document.getElementById('sql-code').textContent = preset.sql;
  document.getElementById('sql-row-count').textContent = `${rows.length} صف`;

  const mRows = document.getElementById('sql-metric-rows');
  const mConcepts = document.getElementById('sql-metric-concepts');
  if (mRows) mRows.textContent = fmtNum(rows.length);
  if (mConcepts) mConcepts.textContent = String(preset.concepts.length);

  const filterEl = document.getElementById('sql-table-filter');
  const filterQ = filterEl ? filterEl.value : '';
  document.getElementById('sql-results').innerHTML = renderDataTable(filterRowsByQuery(rows, filterQ));
}

// ============================================================================
// Tab 3: OLAP Cube
// ============================================================================
function renderOlapControls() {
  const op = state.activeOlapOp;
  const container = document.getElementById('olap-controls');
  const cat = state.catalog;

  if (op === 'rollup') {
    container.innerHTML = `
      <div class="form-row">
        <label>
          <span>تسلسل التجميع التصاعدي (Roll-up Hierarchy)</span>
          <select id="olap-rollup-hierarchy">
            <option value="geography">الجغرافيا والزمن (المنطقة &larr; الإجمالي الكلي)</option>
            <option value="time">البُعد الزمني (الربع &larr; السنة &larr; الإجمالي الكلي)</option>
            <option value="product">المنتجات (الفئة الفرعية &larr; الفئة &larr; الإجمالي الكلي)</option>
          </select>
        </label>
        <div class="action-align">
          <button id="olap-exec-btn" class="cta-orange-pill full-w" type="button">تنفيذ التجميع (Roll-up)</button>
        </div>
      </div>`;
  } else if (op === 'drilldown') {
    container.innerHTML = `
      <div class="form-row">
        <label>
          <span>بُعد التفصيل التنازلي</span>
          <select id="olap-dd-dim">
            <option value="product">المنتجات (الفئة &larr; الفرعية &larr; المنتج)</option>
            <option value="geography">الجغرافيا (المنطقة &larr; المدينة &larr; الفرع)</option>
            <option value="time">الزمن (السنة &larr; الربع &larr; الشهر)</option>
          </select>
        </label>
        <label>
          <span>مستوى التفصيل</span>
          <select id="olap-dd-level">
            <option value="1">المستوى 1 (ملخص أعلى)</option>
            <option value="2">المستوى 2 (متوسط)</option>
            <option value="3" selected>المستوى 3 (تفصيلي)</option>
          </select>
        </label>
        <label>
          <span>تصفية أب اختيارية (مثل: Fresh Grocery أو Greater Cairo أو 2026)</span>
          <input id="olap-dd-filter" type="text" dir="ltr" placeholder="اتركه فارغًا لعرض الكل" />
        </label>
        <div class="action-align">
          <button id="olap-exec-btn" class="cta-orange-pill full-w" type="button">تنفيذ التفصيل (Drill-down)</button>
        </div>
      </div>`;
  } else if (op === 'slice') {
    container.innerHTML = `
      <div class="form-row">
        <label>
          <span>بُعد الشريحة (Slice Dimension)</span>
          <select id="olap-slice-dim">
            <option value="quarter">الربع السنوي (Quarter)</option>
            <option value="season">الموسم (Season)</option>
            <option value="category">فئة المنتج (Category)</option>
            <option value="region">المنطقة (Region)</option>
            <option value="year">السنة (Year)</option>
          </select>
        </label>
        <label>
          <span>القيمة المثبتة للشريحة</span>
          <select id="olap-slice-val"></select>
        </label>
        <div class="action-align">
          <button id="olap-exec-btn" class="cta-orange-pill full-w" type="button">تنفيذ الشريحة (Slice)</button>
        </div>
      </div>`;
    const dimSel = document.getElementById('olap-slice-dim');
    const valSel = document.getElementById('olap-slice-val');
    const fillSliceVals = () => {
      const map = {
        quarter: cat.quarters,
        season: cat.seasons,
        category: cat.categories,
        region: cat.regions,
        year: cat.years
      };
      const vals = map[dimSel.value] || [];
      valSel.innerHTML = vals
        .map((v) => `<option value="${v}">${VALUE_LABELS_AR[v] || v}</option>`)
        .join('');
      if (dimSel.value === 'quarter') valSel.value = 'Q4';
    };
    dimSel.addEventListener('change', fillSliceVals);
    fillSliceVals();
  } else if (op === 'dice') {
    const checkboxes = (name, items, defaults) =>
      items
        .map(
          (val) => `
          <label class="check-item">
            <input type="checkbox" name="${name}" value="${val}" ${defaults.includes(val) ? 'checked' : ''} />
            <span>${VALUE_LABELS_AR[val] || val}</span>
          </label>`
        )
        .join('');

    container.innerHTML = `
      <div class="checkbox-grid">
        <div class="check-group">
          <h4>السنوات</h4>
          ${checkboxes('dice-year', cat.years.map(String), ['2026'])}
        </div>
        <div class="check-group">
          <h4>المواسم</h4>
          ${checkboxes('dice-season', cat.seasons, ['Autumn', 'Winter'])}
        </div>
        <div class="check-group">
          <h4>المناطق</h4>
          ${checkboxes('dice-region', cat.regions, ['Greater Cairo', 'Delta & Coast'])}
        </div>
        <div class="check-group">
          <h4>فئات المنتجات</h4>
          ${checkboxes('dice-cat', cat.categories, ['Electronics', 'Home Appliances'])}
        </div>
      </div>
      <div style="margin-top: 14px;">
        <button id="olap-exec-btn" class="cta-orange-pill" type="button">تنفيذ المكعب الفرعي (Dice)</button>
      </div>`;
  }

  document.getElementById('olap-exec-btn').addEventListener('click', executeOlap);
}

function renderOlapTableWithFilter(rows, filterQ = '') {
  const filtered = filterRowsByQuery(rows, filterQ);
  document.getElementById('olap-results').innerHTML = renderDataTable(filtered, {
    rowClassFn: (row) => {
      const vals = Object.values(row).join(' ');
      return vals.includes('ALL ') ? 'subtotal-row' : '';
    }
  });
}

function renderOlapStatsSummary(op, rows) {
  const box = document.getElementById('olap-stats-summary');
  if (!box) return;
  const colCount = rows.length > 0 ? Object.keys(rows[0]).length : 0;
  const opNames = {
    rollup: 'تجميع تصاعدي (Roll-up)',
    drilldown: 'تفصيل تنازلي (Drill-down)',
    slice: 'شريحة بُعد واحدة (Slice)',
    dice: 'مكعب فرعي متعدد الأبعاد (Dice)'
  };
  box.innerHTML = `
    <div class="stat-row-card">
      <div class="stat-left-info">
        <div class="stat-badge-ico orange">${ICONS.cube}</div>
        <div>
          <div class="stat-num">${fmtNum(rows.length)}</div>
          <div class="stat-caption">${opNames[op] || op}</div>
        </div>
      </div>
      <span class="status-pill-tag is-orange">${op.toUpperCase()}</span>
    </div>
    <div class="stat-row-card">
      <div class="stat-left-info">
        <div class="stat-badge-ico green">${ICONS.matrix}</div>
        <div>
          <div class="stat-num">${colCount} أعمدة</div>
          <div class="stat-caption">أبعاد ومقاييس مستخرجة من المكعب</div>
        </div>
      </div>
      <span class="status-pill-tag is-green">Star Schema</span>
    </div>
  `;
}

async function executeOlap() {
  const op = state.activeOlapOp;
  const payload = { operation: op };

  if (op === 'rollup') {
    payload.hierarchy = document.getElementById('olap-rollup-hierarchy').value;
  } else if (op === 'drilldown') {
    payload.dimension = document.getElementById('olap-dd-dim').value;
    payload.level = Number(document.getElementById('olap-dd-level').value);
    payload.filterValue = document.getElementById('olap-dd-filter').value;
  } else if (op === 'slice') {
    payload.sliceDim = document.getElementById('olap-slice-dim').value;
    payload.sliceValue = document.getElementById('olap-slice-val').value;
  } else if (op === 'dice') {
    const checked = (name) =>
      Array.from(document.querySelectorAll(`input[name="${name}"]:checked`)).map((i) => i.value);
    payload.years = checked('dice-year').map(Number);
    payload.seasons = checked('dice-season');
    payload.regions = checked('dice-region');
    payload.categories = checked('dice-cat');
  }

  const res = await apiPost('/api/olap', payload);
  state.activeOlapRows = res.rows;
  document.getElementById('olap-op-badge').textContent = op.toUpperCase();
  document.getElementById('olap-sql').textContent = res.sql;
  document.getElementById('olap-row-count').textContent = `${res.rows.length} صف`;
  renderOlapStatsSummary(op, res.rows);

  const olapFilter = document.getElementById('olap-table-filter');
  renderOlapTableWithFilter(res.rows, olapFilter ? olapFilter.value : '');
}

function initOlapTab() {
  document.querySelectorAll('.op-pill').forEach((btn) => {
    btn.addEventListener('click', async () => {
      state.activeOlapOp = btn.dataset.op;
      document.querySelectorAll('.op-pill').forEach((b) => b.classList.toggle('active', b === btn));
      renderOlapControls();
      await executeOlap();
    });
  });

  const olapFilter = document.getElementById('olap-table-filter');
  if (olapFilter) {
    olapFilter.addEventListener('input', (e) => {
      renderOlapTableWithFilter(state.activeOlapRows, e.target.value);
    });
  }

  renderOlapControls();
  executeOlap();
}

// ============================================================================
// Tab 4: Decision Modeling
// ============================================================================
function parseAlternativesInput(str) {
  const nums = String(str)
    .split(',')
    .map((s) => Number(s.trim()))
    .filter((n) => Number.isFinite(n) && n > 0);
  return nums.length >= 3 ? nums : [100, 200, 300, 400];
}

function renderCriteriaCards(containerId, summary) {
  const toneClass = ['red', 'blue', 'orange', 'green'];
  const iconList = [ICONS.alert, ICONS.trend, ICONS.matrix, ICONS.wallet];
  document.getElementById(containerId).innerHTML = summary
    .map(
      (c, i) => `
      <article class="criterion-card">
        <div class="criterion-head">
          <div>
            <div class="criterion-title">${escapeHtml(c.criterion)}</div>
            <div class="criterion-profile">${escapeHtml(c.riskProfile)}</div>
          </div>
          <div class="criterion-ico ${toneClass[i]}">${iconList[i]}</div>
        </div>
        <div class="criterion-winner">طلب ${c.recommendedQty} وحدة</div>
        <div class="criterion-metric">${escapeHtml(c.metricLabel)}: <strong>${fmtEgp(c.metricValue)}</strong></div>
      </article>`
    )
    .join('');
}

function renderDecisionOrangeHero(model) {
  const box = document.getElementById('dec-orange-hero');
  if (!box) return;
  const bestEmvRow = model.payoffRows.find((r) => r.orderQty === model.winners.emv) || model.payoffRows[0];
  const emvVal = bestEmvRow ? bestEmvRow.emv : 0;
  const r = 41;
  const c = 2 * Math.PI * r;
  const pct = Math.min(100, Math.max(25, Math.round(100 - (model.evpi / Math.max(1, Math.abs(emvVal))) * 100)));
  const dash = (pct / 100) * c;

  box.innerHTML = `
    <div class="orange-hero-card" style="cursor:default;">
      <div class="ring-wrap">
        <svg viewBox="0 0 102 102" width="102" height="102">
          <circle cx="51" cy="51" r="${r}" fill="none" stroke="rgba(255,255,255,0.28)" stroke-width="8" />
          <circle
            cx="51" cy="51" r="${r}"
            fill="none"
            stroke="#ffffff"
            stroke-width="8"
            stroke-linecap="round"
            stroke-dasharray="${dash.toFixed(2)} ${c.toFixed(2)}"
            transform="rotate(-90 51 51)"
          />
        </svg>
        <div class="ring-center">Q*=${model.recommendation.recommendedOrderQty}</div>
      </div>
      <div>
        <div class="orange-hero-num">${fmtNum(emvVal)}</div>
        <div class="orange-hero-label">أفضل EMV (ج.م)</div>
        <div class="orange-hero-sub">قيمة المعلومة الكاملة EVPI: ${fmtEgp(model.evpi)}</div>
      </div>
    </div>
  `;
}

function renderPayoffMatrixTable(containerId, model, inspectable = true) {
  const { states, payoffRows, winners } = model;
  const headers = states
    .map(
      (s) =>
        `<th>${escapeHtml(s.label)}<br><small>الطلب=${s.demand} · الاحتمال=${Math.round(s.probability * 100)}%</small></th>`
    )
    .join('');

  const rowsHtml = payoffRows
    .map((row, rIdx) => {
      const isEmvWinner = row.orderQty === winners.emv;
      const cellsHtml = row.cells
        .map((cell, cIdx) => {
          const cls = cell.payoff >= 0 ? 'pos' : 'neg';
          const clickAttr = inspectable ? `data-r="${rIdx}" data-c="${cIdx}"` : '';
          return `<td class="num ${cls} ${inspectable ? 'clickable-cell' : ''}" ${clickAttr}>${fmtNum(cell.payoff)}</td>`;
        })
        .join('');
      return `
        <tr class="${isEmvWinner ? 'highlight-row' : ''}">
          <td><strong>طلب ${row.orderQty} وحدة</strong>${isEmvWinner ? ' ★' : ''}</td>
          ${cellsHtml}
          <td class="num">${fmtNum(row.minPayoff)}</td>
          <td class="num">${fmtNum(row.maxPayoff)}</td>
          <td class="num ${row.emv >= 0 ? 'pos' : 'neg'}">${fmtNum(row.emv)}</td>
        </tr>`;
    })
    .join('');

  document.getElementById(containerId).innerHTML = `
    <table>
      <thead>
        <tr>
          <th>بديل القرار</th>
          ${headers}
          <th>أقل عائد (Maximin)</th>
          <th>أعلى عائد (Maximax)</th>
          <th>القيمة المتوقعة (EMV)</th>
        </tr>
      </thead>
      <tbody>${rowsHtml}</tbody>
    </table>`;

  if (inspectable) {
    const wrap = document.getElementById(containerId);
    wrap.querySelectorAll('.clickable-cell').forEach((td) => {
      td.addEventListener('click', () => {
        wrap.querySelectorAll('.clickable-cell').forEach((el) => el.classList.remove('selected-cell'));
        td.classList.add('selected-cell');
        const r = Number(td.dataset.r);
        const c = Number(td.dataset.c);
        showCellInspector(model.payoffRows[r], model.payoffRows[r].cells[c], model.economics);
      });
    });
    const winIdx = payoffRows.findIndex((r) => r.orderQty === winners.emv);
    if (winIdx >= 0) {
      const target = wrap.querySelector(`.clickable-cell[data-r="${winIdx}"][data-c="1"]`);
      if (target) target.click();
    }
  }
}

function showCellInspector(row, cell, econ) {
  document.getElementById('cell-inspector').innerHTML = `
    <strong>تفاصيل معادلة الحساب — طلب ${row.orderQty} وحدة في حالة "${escapeHtml(cell.stateLabel)}" (الطلب الفعلي = ${cell.demand} وحدة):</strong><br>
    الكمية المباعة = min(${row.orderQty}, ${cell.demand}) = <strong>${cell.sold}</strong> &nbsp;|&nbsp;
    الفائض = <strong>${cell.leftover}</strong> &nbsp;|&nbsp;
    العجز غير الملبى = <strong>${cell.unmet}</strong>
    <code>Payoff = (${cell.sold} × ${econ.sellingPrice}) − (${row.orderQty} × ${econ.unitCost}) − (${cell.leftover} × ${econ.holdingCost}) − (${cell.unmet} × ${econ.stockoutPenalty})
    = ${fmtNum(cell.revenue)} − ${fmtNum(cell.purchaseCost)} − ${fmtNum(cell.holdingWasteCost)} − ${fmtNum(cell.stockoutPenaltyCost)} = ${fmtNum(cell.payoff)} EGP</code>
  `;
}

function renderRegretMatrixTable(containerId, model) {
  const { states, regretRows, winners } = model;
  const headers = states.map((s) => `<th>ندم ${escapeHtml(s.label)}</th>`).join('');
  const rowsHtml = regretRows
    .map((row) => {
      const isWinner = row.orderQty === winners.minimaxRegret;
      const cells = row.regrets.map((val) => `<td class="num">${fmtNum(val)}</td>`).join('');
      return `
        <tr class="${isWinner ? 'highlight-row' : ''}">
          <td><strong>طلب ${row.orderQty} وحدة</strong>${isWinner ? ' ★' : ''}</td>
          ${cells}
          <td class="num"><strong>${fmtNum(row.maxRegret)}</strong></td>
        </tr>`;
    })
    .join('');

  document.getElementById(containerId).innerHTML = `
    <table>
      <thead>
        <tr>
          <th>بديل القرار</th>
          ${headers}
          <th>أقصى ندم (Minimax Regret)</th>
        </tr>
      </thead>
      <tbody>${rowsHtml}</tbody>
    </table>`;
}

function renderRecommendation(containerId, model) {
  const rec = model.recommendation;
  const paragraphs = rec.rationale.map((line) => `<p>${escapeHtml(line)}</p>`).join('');
  document.getElementById(containerId).innerHTML = `
    <div class="rec-headline">القرار الموصى به: طلب ${rec.recommendedOrderQty} وحدة لكل دورة (الأمثل وفق معيار ${escapeHtml(rec.primaryCriterion)})</div>
    ${paragraphs}
  `;
}

async function runDecisionAnalysis() {
  const productId = Number(document.getElementById('dec-product').value);
  const storeId = document.getElementById('dec-store').value;
  const alternatives = parseAlternativesInput(document.getElementById('dec-alternatives').value);

  const model = await apiPost('/api/decision', { productId, storeId, alternatives, lang: 'ar' });
  state.decisionResult = model;

  const p = model.product;
  document.getElementById('dec-product-strip').innerHTML = `
    <span>الصنف: <strong>${escapeHtml(p.sku)} (${escapeHtml(VALUE_LABELS_AR[p.category] || p.category)})</strong></span>
    <span>سعر البيع: <strong>${p.selling_price} ج.م</strong></span>
    <span>تكلفة الشراء: <strong>${p.unit_cost} ج.م</strong></span>
    <span>تكلفة التخزين/التلف: <strong>${p.holding_cost} ج.م</strong></span>
    <span>غرامة النفاد: <strong>${p.stockout_penalty} ج.م</strong></span>
    <span>سريع التلف: <strong>${p.is_perishable ? 'نعم' : 'لا'}</strong></span>
    <span>متوسط الربح التاريخي السابق: <strong>${fmtEgp(model.historicalStats.avgLegacyProfit)}</strong></span>
  `;

  renderCriteriaCards('dec-criteria-cards', model.criteriaSummary);
  renderDecisionOrangeHero(model);
  renderPayoffMatrixTable('payoff-matrix-wrap', model, true);
  renderRegretMatrixTable('regret-matrix-wrap', model);
  document.getElementById('emv-chart').innerHTML = renderEmvSvgChart(model.payoffRows, model.winners);
  document.getElementById('rec-badge').textContent = `طلب ${model.recommendation.recommendedOrderQty} وحدة · EVPI ${fmtEgp(model.evpi)}`;
  renderRecommendation('rec-content', model);

  syncWhatIfSlidersFromModel(model);
}

function initDecisionTab() {
  const prodSel = document.getElementById('dec-product');
  const storeSel = document.getElementById('dec-store');

  prodSel.innerHTML = state.catalog.products
    .map(
      (p) =>
        `<option value="${p.product_id}">${p.sku} — ${p.product_name} (${VALUE_LABELS_AR[p.category] || p.category})${
          p.product_id === 10 ? ' ★ اختلاف الـ 4 معايير' : ''
        }</option>`
    )
    .join('');

  storeSel.innerHTML =
    `<option value="ALL">جميع الفروع الـ 5 (متوسط الشبكة)</option>` +
    state.catalog.stores
      .map((s) => `<option value="${s.store_id}">${s.store_name} (${s.city})</option>`)
      .join('');

  document.getElementById('dec-run-btn').addEventListener('click', runDecisionAnalysis);
  prodSel.addEventListener('change', runDecisionAnalysis);
  storeSel.addEventListener('change', runDecisionAnalysis);

  document.querySelectorAll('[data-matrix-view]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const view = btn.dataset.matrixView;
      document.querySelectorAll('[data-matrix-view]').forEach((b) => b.classList.toggle('active', b === btn));
      const payoffEl = document.getElementById('payoff-section-block');
      const regretEl = document.getElementById('regret-section-block');
      const hintEl = document.getElementById('matrix-hint-badge');
      if (view === 'payoff') {
        payoffEl.style.display = 'block';
        regretEl.style.display = 'none';
        if (hintEl) hintEl.textContent = 'اضغط على أي خلية لشرح المعادلة';
      } else if (view === 'regret') {
        payoffEl.style.display = 'none';
        regretEl.style.display = 'block';
        if (hintEl) hintEl.textContent = 'معيار Savage: تقليل أقصى ندم ممكن';
      } else {
        payoffEl.style.display = 'block';
        regretEl.style.display = 'block';
        if (hintEl) hintEl.textContent = 'اضغط على أي خلية لشرح المعادلة';
      }
    });
  });

  runDecisionAnalysis();
}

// ============================================================================
// Tab 5: What-If Simulator
// ============================================================================
function syncWhatIfSlidersFromModel(model) {
  const p = model.product;
  document.getElementById('whatif-sku-label').textContent = `${p.product_name}`;
  document.getElementById('sim-price').value = p.selling_price;
  document.getElementById('sim-cost').value = p.unit_cost;
  document.getElementById('sim-holding').value = p.holding_cost;
  document.getElementById('sim-penalty').value = p.stockout_penalty;
  document.getElementById('sim-plow').value = Math.round(model.states[0].probability * 100);
  document.getElementById('sim-pmed').value = Math.round(model.states[1].probability * 100);
  document.getElementById('sim-phigh').value = Math.round(model.states[2].probability * 100);
  updateSliderLabels();
  runWhatIf();
}

function updateSliderLabels() {
  document.getElementById('lbl-price').textContent = `${document.getElementById('sim-price').value} ج.م`;
  document.getElementById('lbl-cost').textContent = `${document.getElementById('sim-cost').value} ج.م`;
  document.getElementById('lbl-holding').textContent = `${document.getElementById('sim-holding').value} ج.م`;
  document.getElementById('lbl-penalty').textContent = `${document.getElementById('sim-penalty').value} ج.م`;

  const wL = Number(document.getElementById('sim-plow').value);
  const wM = Number(document.getElementById('sim-pmed').value);
  const wH = Number(document.getElementById('sim-phigh').value);
  const total = wL + wM + wH || 1;
  document.getElementById('lbl-plow').textContent = `${Math.round((wL / total) * 100)}%`;
  document.getElementById('lbl-pmed').textContent = `${Math.round((wM / total) * 100)}%`;
  document.getElementById('lbl-phigh').textContent = `${Math.round((wH / total) * 100)}%`;
}

async function runWhatIf() {
  if (!state.decisionResult) return;
  const productId = Number(document.getElementById('dec-product').value);
  const storeId = document.getElementById('dec-store').value;
  const alternatives = parseAlternativesInput(document.getElementById('dec-alternatives').value);

  const model = await apiPost('/api/decision', {
    productId,
    storeId,
    alternatives,
    lang: 'ar',
    economics: {
      sellingPrice: Number(document.getElementById('sim-price').value),
      unitCost: Number(document.getElementById('sim-cost').value),
      holdingCost: Number(document.getElementById('sim-holding').value),
      stockoutPenalty: Number(document.getElementById('sim-penalty').value)
    },
    probabilities: {
      Low: Number(document.getElementById('sim-plow').value),
      Medium: Number(document.getElementById('sim-pmed').value),
      High: Number(document.getElementById('sim-phigh').value)
    }
  });

  renderCriteriaCards('whatif-criteria-cards', model.criteriaSummary);
  renderPayoffMatrixTable('whatif-matrix-wrap', model, false);
  document.getElementById('whatif-evpi').textContent = `EVPI: ${fmtEgp(model.evpi)}`;
  renderRecommendation('whatif-rec-body', model);
}

function initWhatIfTab() {
  ['sim-price', 'sim-cost', 'sim-holding', 'sim-penalty', 'sim-plow', 'sim-pmed', 'sim-phigh'].forEach(
    (id) => {
      document.getElementById(id).addEventListener('input', () => {
        document.querySelectorAll('[data-scenario]').forEach((b) => b.classList.remove('active'));
        updateSliderLabels();
        runWhatIf();
      });
    }
  );

  document.querySelectorAll('[data-scenario]').forEach((btn) => {
    btn.addEventListener('click', () => {
      if (!state.decisionResult) return;
      document.querySelectorAll('[data-scenario]').forEach((b) => b.classList.toggle('active', b === btn));
      const base = state.decisionResult;
      const sc = btn.dataset.scenario;
      if (sc === 'base') {
        syncWhatIfSlidersFromModel(base);
        return;
      }
      if (sc === 'spoilage') {
        document.getElementById('sim-holding').value = Math.min(150, base.product.holding_cost * 3);
        document.getElementById('sim-plow').value = 50;
        document.getElementById('sim-pmed').value = 35;
        document.getElementById('sim-phigh').value = 15;
      } else if (sc === 'surge') {
        document.getElementById('sim-plow').value = 10;
        document.getElementById('sim-pmed').value = 30;
        document.getElementById('sim-phigh').value = 60;
      } else if (sc === 'shortage') {
        document.getElementById('sim-penalty').value = Math.min(150, Math.max(85, base.product.stockout_penalty * 3));
        document.getElementById('sim-holding').value = Math.max(5, Math.round(base.product.holding_cost * 0.5));
      }
      updateSliderLabels();
      runWhatIf();
    });
  });
}

// ============================================================================
// Bootstrap & Navigation
// ============================================================================
function switchTab(tabName) {
  document.querySelectorAll('.tab-btn').forEach((btn) => {
    const isActive = btn.dataset.tab === tabName;
    btn.classList.toggle('active', isActive);
    btn.setAttribute('aria-selected', isActive ? 'true' : 'false');
  });
  document.querySelectorAll('.tab-panel').forEach((panel) => {
    panel.classList.toggle('active', panel.id === `tab-${tabName}`);
  });
  const meta = TAB_META_AR[tabName];
  if (meta) {
    const titleEl = document.getElementById('workspace-title');
    const crumbEl = document.getElementById('workspace-crumb');
    if (titleEl) titleEl.textContent = meta.title;
    if (crumbEl) crumbEl.textContent = meta.crumb;
  }
}

async function bootstrap() {
  document.querySelectorAll('.tab-btn').forEach((btn) => {
    btn.addEventListener('click', () => switchTab(btn.dataset.tab));
  });

  const railToggle = document.getElementById('rail-toggle-btn');
  const shell = document.getElementById('shell-layout');
  if (railToggle && shell) {
    railToggle.addEventListener('click', () => {
      shell.classList.toggle('rail-expanded');
    });
  }

  document.getElementById('jump-to-decision').addEventListener('click', () => switchTab('decision'));
  document.getElementById('quick-optimize-btn').addEventListener('click', () => switchTab('decision'));

  document.querySelectorAll('[data-overview-table]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const target = btn.dataset.overviewTable;
      state.activeOverviewTable = target;
      document.querySelectorAll('[data-overview-table]').forEach((b) => {
        b.classList.toggle('active', b === btn);
      });
      document.getElementById('store-table-wrap').style.display = target === 'stores' ? 'block' : 'none';
      document.getElementById('regime-table-wrap').style.display = target === 'regimes' ? 'block' : 'none';
    });
  });

  const tableFilter = document.getElementById('overview-table-filter');
  if (tableFilter) {
    tableFilter.addEventListener('input', (e) => {
      renderOverviewTables(e.target.value);
    });
  }

  const globalSearch = document.getElementById('global-search-input');
  if (globalSearch) {
    globalSearch.addEventListener('change', (e) => {
      const val = e.target.value.trim().toLowerCase();
      if (!val) return;
      if (val.includes('sql')) switchTab('sql');
      else if (val.includes('olap')) switchTab('olap');
      else if (val.includes('قرار') || val.includes('decision') || val.includes('payoff')) switchTab('decision');
      else if (val.includes('ماذا') || val.includes('what')) switchTab('whatif');
      else if (val.includes('عامة') || val.includes('فروع')) switchTab('overview');
      else {
        switchTab('overview');
        if (tableFilter) {
          tableFilter.value = e.target.value;
          renderOverviewTables(e.target.value);
        }
      }
    });
  }

  state.catalog = await apiGet('/api/catalog');
  await loadOverview();
  await initSqlTab();
  initOlapTab();
  initDecisionTab();
  initWhatIfTab();
}

bootstrap().catch((err) => {
  console.error('Failed to initialize DSS UI:', err);
  document.body.insertAdjacentHTML(
    'afterbegin',
    `<div style="background:#2b1518;color:#ffb4b4;padding:12px 24px;font-weight:700;border-bottom:1px solid #e55353;">حدث خطأ أثناء تحميل النظام: ${escapeHtml(err.message)}</div>`
  );
});
