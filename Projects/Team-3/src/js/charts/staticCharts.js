/* ==========================================================================
   Smart Inventory Replenishment DSS - Static Charts & Dynamic Min/Max Colors
   Course: IS431 Decision Support Systems
   ========================================================================== */

(function () {
  const COLOR_MAX = "#10B981"; // Green: highest value
  const COLOR_MIN = "#EF4444"; // Red: lowest value
  const COLOR_MID = "#3B82F6"; // Blue: intermediate/standard values

  const chartInstances = {};

  function resolveRawData(rawData) {
    if (Array.isArray(rawData) && rawData.length > 0) {
      return rawData;
    }
    const dss = window.INVENTORY_DSS || {};
    if (Array.isArray(dss.RAW_DATA) && dss.RAW_DATA.length > 0) {
      return dss.RAW_DATA;
    }
    if (Array.isArray(dss.rawData) && dss.rawData.length > 0) {
      return dss.rawData;
    }
    return [];
  }

  function getMinMaxColors(values) {
    const numericValues = (values || []).map((v) => Number(v)).filter((v) => !Number.isNaN(v));
    if (!numericValues.length) {
      return [];
    }

    const maxVal = Math.max(...numericValues);
    const minVal = Math.min(...numericValues);

    if (maxVal === minVal) {
      return (values || []).map(() => COLOR_MID);
    }

    return (values || []).map((rawVal) => {
      const val = Number(rawVal);
      if (val === maxVal) return COLOR_MAX;
      if (val === minVal) return COLOR_MIN;
      return COLOR_MID;
    });
  }

  function renderOrUpdateChart(canvasId, config) {
    const canvas = document.getElementById(canvasId);
    if (!canvas || typeof Chart === "undefined") {
      return null;
    }

    const ctx = canvas.getContext("2d");
    if (!ctx) {
      return null;
    }

    if (chartInstances[canvasId]) {
      chartInstances[canvasId].destroy();
    }

    chartInstances[canvasId] = new Chart(ctx, config);
    return chartInstances[canvasId];
  }

  function renderAllStaticCharts(rawData) {
    const rows = resolveRawData(rawData);

    // 1. Product Revenue & Profit Comparison (6 Products)
    const productMap = new Map();
    rows.forEach((r) => {
      const key = r.product_id || r.product_name;
      if (!key) return;

      if (!productMap.has(key)) {
        productMap.set(key, {
          label: r.product_name || String(key),
          revenue: 0,
          profit: 0
        });
      }
      const entry = productMap.get(key);
      const units = Number(r.units_sold || 0);
      const price = Number(r.unit_price || 0);
      const cost = Number(r.unit_cost || 0);
      entry.revenue += units * price;
      entry.profit += units * (price - cost);
    });

    const productItems = Array.from(productMap.values());
    const prodLabels = productItems.map((p) => p.label);
    const prodRevenues = productItems.map((p) => Number(p.revenue.toFixed(2)));
    const prodProfits = productItems.map((p) => Number(p.profit.toFixed(2)));

    renderOrUpdateChart("chart-static-product-revenue", {
      type: "bar",
      data: {
        labels: prodLabels,
        datasets: [
          {
            label: "Total Revenue",
            data: prodRevenues,
            backgroundColor: getMinMaxColors(prodRevenues),
            borderColor: getMinMaxColors(prodRevenues),
            borderWidth: 1
          },
          {
            label: "Gross Profit",
            data: prodProfits,
            backgroundColor: getMinMaxColors(prodProfits),
            borderColor: getMinMaxColors(prodProfits),
            borderWidth: 1
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { position: "top" },
          tooltip: {
            callbacks: {
              label: (ctx) => `${ctx.dataset.label}: ${Number(ctx.parsed.y || 0).toLocaleString()}`
            }
          }
        },
        scales: {
          y: { beginAtZero: true }
        }
      }
    });

    // 2. Sales Distribution by Store & Region
    const storeMap = new Map();
    rows.forEach((r) => {
      const key = r.store_name || r.store_id;
      if (!key) return;

      if (!storeMap.has(key)) {
        const baseName = r.store_name || String(key);
        storeMap.set(key, {
          label: r.region ? `${baseName} (${r.region})` : baseName,
          revenue: 0
        });
      }
      storeMap.get(key).revenue += Number(r.units_sold || 0) * Number(r.unit_price || 0);
    });

    const storeItems = Array.from(storeMap.values());
    const storeLabels = storeItems.map((s) => s.label);
    const storeRevenues = storeItems.map((s) => Number(s.revenue.toFixed(2)));

    renderOrUpdateChart("chart-static-store-region", {
      type: "bar",
      data: {
        labels: storeLabels,
        datasets: [
          {
            label: "Store Revenue",
            data: storeRevenues,
            backgroundColor: getMinMaxColors(storeRevenues),
            borderColor: getMinMaxColors(storeRevenues),
            borderWidth: 1
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: false },
          tooltip: {
            callbacks: {
              label: (ctx) => `Store Revenue: ${Number(ctx.parsed.y || 0).toLocaleString()}`
            }
          }
        },
        scales: {
          y: { beginAtZero: true }
        }
      }
    });

    // 3. Monthly Sales Trend
    const monthMap = new Map();
    rows.forEach((r) => {
      const m = r.month;
      if (!m) return;
      monthMap.set(m, (monthMap.get(m) || 0) + Number(r.units_sold || 0));
    });

    const sortedMonths = Array.from(monthMap.entries()).sort((a, b) =>
      String(a[0]).localeCompare(String(b[0]))
    );
    const monthLabels = sortedMonths.map(([m]) => m);
    const monthUnits = sortedMonths.map(([, u]) => u);
    const monthPointColors = getMinMaxColors(monthUnits);

    renderOrUpdateChart("chart-static-monthly-trend", {
      type: "line",
      data: {
        labels: monthLabels,
        datasets: [
          {
            label: "Monthly Units Sold",
            data: monthUnits,
            borderColor: COLOR_MID,
            backgroundColor: monthPointColors,
            pointBackgroundColor: monthPointColors,
            pointBorderColor: monthPointColors,
            pointRadius: 6,
            pointHoverRadius: 8,
            borderWidth: 2.5,
            tension: 0.25,
            fill: false
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { position: "top" },
          tooltip: {
            callbacks: {
              label: (ctx) => `Units Sold: ${Number(ctx.parsed.y || 0).toLocaleString()}`
            }
          }
        },
        scales: {
          y: { beginAtZero: true }
        }
      }
    });
  }

  function resizeAllStaticCharts() {
    Object.values(chartInstances).forEach((instance) => {
      if (instance && typeof instance.resize === "function") {
        instance.resize();
      }
    });
  }

  window.getMinMaxColors = getMinMaxColors;
  window.renderAllStaticCharts = renderAllStaticCharts;
  window.resizeAllStaticCharts = resizeAllStaticCharts;
})();