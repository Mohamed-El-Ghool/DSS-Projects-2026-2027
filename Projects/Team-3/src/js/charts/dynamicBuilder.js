/* ==========================================================================
   Smart Inventory Replenishment DSS - Dynamic Chart Builder
   Course: IS431 Decision Support Systems
   ========================================================================== */

(function () {
  let dynamicChartInstance = null;

  const METRIC_LABELS = {
    total_revenue: "Total Revenue",
    total_units: "Total Units",
    gross_profit: "Gross Profit",
    avg_units: "Avg Units"
  };

  const DIMENSION_LABELS = {
    product_name: "Product",
    category: "Category",
    store_name: "Store Branch",
    region: "Region",
    quarter: "Quarter",
    month: "Month",
    demand_regime: "Demand Regime"
  };

  function resolveDataset(candidate) {
    if (Array.isArray(candidate) && candidate.length > 0) {
      return candidate;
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

  function computeMetricValue(groupRows, yMetricKey) {
    if (!groupRows || !groupRows.length) return 0;

    let totalUnits = 0;
    let totalRevenue = 0;
    let grossProfit = 0;

    groupRows.forEach((r) => {
      const units = Number(r.units_sold || 0);
      const price = Number(r.unit_price || 0);
      const cost = Number(r.unit_cost || 0);
      totalUnits += units;
      totalRevenue += units * price;
      grossProfit += units * (price - cost);
    });

    switch (yMetricKey) {
      case "total_units":
        return Number(totalUnits.toFixed(2));
      case "gross_profit":
        return Number(grossProfit.toFixed(2));
      case "avg_units":
        return Number((totalUnits / groupRows.length).toFixed(2));
      case "total_revenue":
      default:
        return Number(totalRevenue.toFixed(2));
    }
  }

  /**
   * Supports both:
   *   updateDynamicChart(rawData, xAxisKey, yMetricKey, chartType)
   * and:
   *   updateDynamicChart(xAxisKey, yMetricKey, chartType)
   */
  function updateDynamicChart(rawDataOrX, xOrY, yOrType, maybeType) {
    const canvas = document.getElementById("chart-dynamic-output");
    if (!canvas || typeof Chart === "undefined") {
      return null;
    }

    const ctx = canvas.getContext("2d");
    if (!ctx) {
      return null;
    }

    let rows;
    let xKey;
    let yKey;
    let type;

    if (Array.isArray(rawDataOrX)) {
      rows = resolveDataset(rawDataOrX);
      xKey = xOrY || "product_name";
      yKey = yOrType || "total_revenue";
      type = maybeType || "bar";
    } else {
      rows = resolveDataset(null);
      xKey = rawDataOrX || "product_name";
      yKey = xOrY || "total_revenue";
      type = yOrType || "bar";
    }

    const groups = new Map();
    rows.forEach((row) => {
      const dimVal = String(row[xKey] ?? "Unknown");
      if (!groups.has(dimVal)) {
        groups.set(dimVal, []);
      }
      groups.get(dimVal).push(row);
    });

    const labels = Array.from(groups.keys());
    const values = labels.map((label) => computeMetricValue(groups.get(label), yKey));
    const colors =
      typeof window.getMinMaxColors === "function"
        ? window.getMinMaxColors(values)
        : values.map(() => "#3B82F6");

    if (dynamicChartInstance) {
      dynamicChartInstance.destroy();
    }

    const isCircular = type === "pie" || type === "polarArea";
    const yTitle = METRIC_LABELS[yKey] || yKey;
    const xTitle = DIMENSION_LABELS[xKey] || xKey;

    dynamicChartInstance = new Chart(ctx, {
      type,
      data: {
        labels,
        datasets: [
          {
            label: `${yTitle} by ${xTitle}`,
            data: values,
            backgroundColor: colors,
            borderColor: type === "line" ? "#3B82F6" : colors,
            pointBackgroundColor: colors,
            pointBorderColor: colors,
            pointRadius: type === "line" ? 5 : 3,
            borderWidth: 2,
            fill: false
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            display: true,
            position: "top"
          },
          tooltip: {
            callbacks: {
              label: (context) => {
                const rawVal = isCircular ? context.parsed : context.parsed?.y;
                return `${context.label}: ${Number(rawVal || 0).toLocaleString()}`;
              }
            }
          }
        },
        scales: isCircular
          ? {}
          : {
              x: {
                title: {
                  display: true,
                  text: xTitle
                }
              },
              y: {
                beginAtZero: true,
                title: {
                  display: true,
                  text: yTitle
                }
              }
            }
      }
    });

    return dynamicChartInstance;
  }

  function resizeDynamicChart() {
    if (dynamicChartInstance && typeof dynamicChartInstance.resize === "function") {
      dynamicChartInstance.resize();
    }
  }

  window.updateDynamicChart = updateDynamicChart;
  window.resizeDynamicChart = resizeDynamicChart;
})();