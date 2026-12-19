/* ==========================================================================
   Smart Inventory Replenishment DSS - Application Controller & Event Bindings
   Course: IS431 Decision Support Systems
   ========================================================================== */

(function () {
  let emvChartInstance = null;
  let olapChartInstance = null;
  let currentOlapOperation = "rollup";
  let currentSliceFilter = null;

  /**
   * Formats large monetary / metric values into compact K / M notation
   * while keeping exact precision for counts, branches, and order quantities.
   * @param {number} value
   * @param {number} decimals
   */
  function formatCompactNumber(value, decimals = 1) {
    const num = Number(value);
    if (Number.isNaN(num)) return "0";

    const absNum = Math.abs(num);
    const sign = num < 0 ? "-" : "";

    if (absNum >= 1_000_000) {
      const scaled = num / 1_000_000;
      const clean = Number(scaled.toFixed(decimals));
      return `${clean}M`;
    }

    if (absNum >= 1_000) {
      const scaled = num / 1_000;
      const clean = Number(scaled.toFixed(decimals));
      return `${clean}K`;
    }

    return `${sign}${Math.round(absNum).toLocaleString()}`;
  }

  function formatExactNumber(value) {
    const num = Number(value);
    if (Number.isNaN(num)) return "0";
    return num.toLocaleString();
  }

  function setSidebarOpen(isOpen) {
    const drawer = document.getElementById("sidebar-drawer");
    const backdrop = document.getElementById("sidebar-backdrop");
    const toggleBtn = document.getElementById("btn-toggle-sidebar");

    document.body.classList.toggle("sidebar-open", isOpen);
    if (drawer) {
      drawer.classList.toggle("is-open", isOpen);
    }
    if (backdrop) {
      backdrop.classList.toggle("is-open", isOpen);
      backdrop.setAttribute("aria-hidden", String(!isOpen));
    }
    if (toggleBtn) {
      toggleBtn.setAttribute("aria-expanded", String(isOpen));
    }
  }

  function resizeOverviewCharts() {
    if (typeof window.resizeAllStaticCharts === "function") {
      window.resizeAllStaticCharts();
    }
    if (typeof window.resizeDynamicChart === "function") {
      window.resizeDynamicChart();
    }
  }

  function switchSection(sectionId, tabId) {
    if (!sectionId) return;

    const sections = document.querySelectorAll(".dashboard-section");
    sections.forEach((sec) => {
      sec.classList.toggle("active", sec.id === sectionId);
    });

    const navItems = document.querySelectorAll(".sidebar-nav .nav-item, [data-section]");
    navItems.forEach((btn) => {
      const targetSec = btn.getAttribute("data-section");
      if (!targetSec) return;
      const isActive = tabId ? btn.id === tabId : targetSec === sectionId;
      btn.classList.toggle("active", isActive);
      if (btn.hasAttribute("aria-selected")) {
        btn.setAttribute("aria-selected", String(isActive));
      }
    });

    if (sectionId === "section-overview") {
      requestAnimationFrame(resizeOverviewCharts);
    }

    if (sectionId === "section-olap-cube" && typeof window.render3DCube === "function") {
      const rawData = (window.INVENTORY_DSS && window.INVENTORY_DSS.RAW_DATA) || [];
      window.render3DCube(rawData, currentSliceFilter);
    }

    if (sectionId === "section-decision-model") {
      updateDecisionSection();
    }

    setSidebarOpen(false);
  }

  function populateKpis() {
    const dss = window.INVENTORY_DSS || {};
    const meta = dss.META || {};
    const products = dss.PRODUCTS || [];
    const stores = dss.STORES || [];

    const totalRevEl = document.getElementById("kpi-total-revenue");
    const totalUnitsEl = document.getElementById("kpi-total-units");
    const topProductEl = document.getElementById("kpi-top-product");
    const topProductUnitsEl = document.getElementById("kpi-top-product-units");
    const topStoreEl = document.getElementById("kpi-top-store");

    if (totalRevEl) {
      totalRevEl.textContent = formatCompactNumber(meta.TOTAL_REVENUE ?? 2214650, 2);
    }
    if (totalUnitsEl) {
      totalUnitsEl.textContent = `${formatCompactNumber(meta.TOTAL_UNITS_SOLD ?? 41255, 1)} Units`;
    }

    if (products.length > 0) {
      const topRevProd = [...products].sort((a, b) => b.total_revenue - a.total_revenue)[0];
      const topUnitProd = [...products].sort((a, b) => b.total_units - a.total_units)[0];
      if (topProductEl && topRevProd) {
        topProductEl.textContent = `${topRevProd.product_name} (${formatCompactNumber(topRevProd.total_revenue, 1)})`;
      }
      if (topProductUnitsEl && topUnitProd) {
        topProductUnitsEl.textContent = `Top units sold: ${topUnitProd.product_name} (${formatCompactNumber(topUnitProd.total_units, 1)})`;
      }
    }

    if (stores.length > 0) {
      const topStore = [...stores].sort((a, b) => b.total_revenue - a.total_revenue)[0];
      if (topStoreEl && topStore) {
        topStoreEl.textContent = `${topStore.store_name} (${formatCompactNumber(topStore.total_revenue, 1)})`;
      }
    }
  }

  function renderOverviewCharts() {
    const rawData = (window.INVENTORY_DSS && window.INVENTORY_DSS.RAW_DATA) || [];
    if (typeof window.renderAllStaticCharts === "function") {
      window.renderAllStaticCharts(rawData);
    }
  }

  function renderDynamicChartFromControls() {
    if (typeof window.updateDynamicChart !== "function") return;

    const xAxisEl = document.getElementById("select-x-axis");
    const yAxisEl = document.getElementById("select-y-axis");
    const chartTypeEl = document.getElementById("select-chart-type");

    const xAxis = xAxisEl ? xAxisEl.value : "product_name";
    const yAxis = yAxisEl ? yAxisEl.value : "total_revenue";
    const chartType = chartTypeEl ? chartTypeEl.value : "bar";
    const rawData = (window.INVENTORY_DSS && window.INVENTORY_DSS.RAW_DATA) || [];

    window.updateDynamicChart(rawData, xAxis, yAxis, chartType);
  }

  function renderOlapChart(rows) {
    const canvas = document.getElementById("chart-olap-results");
    if (!canvas || typeof Chart === "undefined") return;

    if (olapChartInstance) {
      olapChartInstance.destroy();
    }

    const safeRows = rows || [];
    olapChartInstance = new Chart(canvas.getContext("2d"), {
      type: "bar",
      data: {
        labels: safeRows.map((r) => r.label),
        datasets: [
          {
            label: "Total Revenue",
            data: safeRows.map((r) => r.total_revenue),
            backgroundColor: "#6366F1",
            borderRadius: 4
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: {
          y: {
            ticks: {
              callback: (val) => formatCompactNumber(val, 1)
            }
          }
        }
      }
    });
  }

  function renderOlapResultsTable(rows) {
    const tbody = document.querySelector("#table-olap-results tbody");
    if (!tbody) return;

    tbody.innerHTML = "";
    (rows || []).forEach((r) => {
      const tr = document.createElement("tr");
      tr.innerHTML = `
        <td>${r.label}</td>
        <td>${formatCompactNumber(r.total_units, 1)}</td>
        <td>${formatCompactNumber(r.total_revenue, 1)}</td>
      `;
      tbody.appendChild(tr);
    });
  }

  function executeOlapOperation(opType) {
    currentOlapOperation = opType || "rollup";
    const dss = window.INVENTORY_DSS || {};
    const rawData = dss.RAW_DATA || [];
    const sqlPreview = document.getElementById("sql-query-preview");

    document.querySelectorAll("#olap-operations-buttons .btn-olap, [data-operation]").forEach((btn) => {
      btn.classList.toggle("active", btn.getAttribute("data-operation") === currentOlapOperation);
    });

    let results = [];
    let sqlText = "";
    currentSliceFilter = null;

    if (currentOlapOperation === "drilldown") {
      results = typeof window.runDrillDown === "function" ? window.runDrillDown(rawData, "Q3") : [];
      sqlText = typeof window.getGeneratedSQL === "function" ? window.getGeneratedSQL("drilldown", { quarterFilter: "Q3" }) : "";
    } else if (currentOlapOperation === "slice") {
      currentSliceFilter = { dimension: "region", value: "Greater Cairo" };
      results = typeof window.runSlice === "function" ? window.runSlice(rawData, "region", "Greater Cairo") : [];
      sqlText = typeof window.getGeneratedSQL === "function" ? window.getGeneratedSQL("slice", { dimension: "region", value: "Greater Cairo" }) : "";
    } else if (currentOlapOperation === "dice") {
      const diceParams = {
        products: ["PRD-104", "PRD-106"],
        stores: ["Cairo Branch", "Alex Branch"],
        quarters: ["Q2", "Q3"]
      };
      results = typeof window.runDice === "function" ? window.runDice(rawData, diceParams) : [];
      sqlText = typeof window.getGeneratedSQL === "function" ? window.getGeneratedSQL("dice", diceParams) : "";
    } else {
      results = typeof window.runRollUp === "function" ? window.runRollUp(rawData, "region_quarter") : [];
      sqlText = typeof window.getGeneratedSQL === "function" ? window.getGeneratedSQL("rollup", {}) : "";
    }

    if (sqlPreview) {
      sqlPreview.innerHTML = `<code>${sqlText}</code>`;
    }
    renderOlapResultsTable(results);
    renderOlapChart(results);

    if (typeof window.render3DCube === "function") {
      window.render3DCube(rawData, currentSliceFilter);
    }
  }

  function getSelectedProduct() {
    const dss = window.INVENTORY_DSS || {};
    const products = dss.PRODUCTS || [];
    const selectEl = document.getElementById("select-decision-product");
    const selectedId = selectEl ? selectEl.value : "PRD-106";
    return products.find((p) => p.product_id === selectedId) || products[0];
  }

  function populateDecisionSelectors() {
    const dss = window.INVENTORY_DSS || {};
    const products = dss.PRODUCTS || [];
    const stores = dss.STORES || [];

    const prodSelect = document.getElementById("select-decision-product");
    if (prodSelect && prodSelect.options.length === 0 && products.length > 0) {
      products.forEach((p) => {
        const opt = document.createElement("option");
        opt.value = p.product_id;
        opt.textContent = `${p.product_name} (${p.product_id})`;
        if (p.product_id === "PRD-106") opt.selected = true;
        prodSelect.appendChild(opt);
      });
    }

    const storeSelect = document.getElementById("select-decision-store");
    if (storeSelect && storeSelect.options.length <= 1 && stores.length > 0) {
      stores.forEach((s) => {
        if (!Array.from(storeSelect.options).some((o) => o.value === s.store_id)) {
          const opt = document.createElement("option");
          opt.value = s.store_id;
          opt.textContent = `${s.store_name} (${s.region})`;
          storeSelect.appendChild(opt);
        }
      });
    }
  }

  function getStoreDemandScale(storeId) {
    const dss = window.INVENTORY_DSS || {};
    const stores = dss.STORES || [];
    if (!storeId || storeId === "ALL" || !stores.length) {
      return 1;
    }
    const targetStore = stores.find((s) => s.store_id === storeId);
    if (!targetStore) return 1;
    const avgStoreUnits = dss.META && dss.META.TOTAL_UNITS_SOLD ? dss.META.TOTAL_UNITS_SOLD / stores.length : 10313.75;
    return targetStore.total_units / avgStoreUnits;
  }

  function getOrderAlternativesInput() {
    const dss = window.INVENTORY_DSS || {};
    const defaults = (dss.DECISION_CONFIG && dss.DECISION_CONFIG.ORDER_ALTERNATIVES) || [100, 150, 200, 250, 300];
    const inputEl = document.getElementById("input-order-quantities");
    if (!inputEl || !inputEl.value.trim()) {
      return defaults;
    }
    const parsed = inputEl.value
      .split(",")
      .map((part) => Number(part.trim()))
      .filter((n) => !Number.isNaN(n) && n > 0);
    return parsed.length > 0 ? parsed : defaults;
  }

  function getCurrentProbabilities() {
    const dss = window.INVENTORY_DSS || {};
    const hist = dss.HISTORICAL_PROBABILITIES || { Low: 0.2667, Medium: 0.4333, High: 0.3000 };

    const lowSlider = document.getElementById("slider-prob-low");
    const medSlider = document.getElementById("slider-prob-medium");
    const highSlider = document.getElementById("slider-prob-high");

    const lowPct = lowSlider ? Number(lowSlider.value) : hist.Low * 100;
    const medPct = medSlider ? Number(medSlider.value) : hist.Medium * 100;
    const highPct = highSlider ? Number(highSlider.value) : hist.High * 100;

    if (document.getElementById("value-prob-low")) {
      document.getElementById("value-prob-low").textContent = `${lowPct.toFixed(1)}%`;
    }
    if (document.getElementById("value-prob-medium")) {
      document.getElementById("value-prob-medium").textContent = `${medPct.toFixed(1)}%`;
    }
    if (document.getElementById("value-prob-high")) {
      document.getElementById("value-prob-high").textContent = `${highPct.toFixed(1)}%`;
    }

    const totalPct = lowPct + medPct + highPct;
    const totalEl = document.getElementById("total-probability-value");
    const totalBox = document.getElementById("probability-total-indicator");
    if (totalEl) {
      totalEl.textContent = `${totalPct.toFixed(1)}%`;
    }
    if (totalBox) {
      totalBox.classList.toggle("is-warning", Math.abs(totalPct - 100) > 0.2);
    }

    return {
      Low: lowPct / 100,
      Medium: medPct / 100,
      High: highPct / 100
    };
  }

  function renderEmvChart(evaluatedRows) {
    const canvas = document.getElementById("chart-decision-emv");
    if (!canvas || typeof Chart === "undefined") return;

    const labels = (evaluatedRows || []).map((r) => `Order ${formatExactNumber(r.orderQty)}`);
    const emvValues = (evaluatedRows || []).map((r) => r.emv);
    const colors =
      typeof window.getMinMaxColors === "function"
        ? window.getMinMaxColors(emvValues)
        : emvValues.map(() => "#3B82F6");

    if (emvChartInstance) {
      emvChartInstance.destroy();
    }

    emvChartInstance = new Chart(canvas.getContext("2d"), {
      type: "bar",
      data: {
        labels,
        datasets: [
          {
            label: "Expected Monetary Value (EMV)",
            data: emvValues,
            backgroundColor: colors,
            borderColor: colors,
            borderWidth: 1
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: false }
        },
        scales: {
          y: {
            beginAtZero: false,
            ticks: {
              callback: (val) => formatCompactNumber(val, 1)
            }
          }
        }
      }
    });
  }

  function updateDecisionSection() {
    const product = getSelectedProduct();
    if (!product || typeof window.buildPayoffMatrix !== "function" || typeof window.evaluateCriteria !== "function") {
      return;
    }

    const storeSelect = document.getElementById("select-decision-store");
    const scale = getStoreDemandScale(storeSelect ? storeSelect.value : "ALL");
    const demands = {
      Low: Number((product.demand_means.Low * scale).toFixed(1)),
      Medium: Number((product.demand_means.Medium * scale).toFixed(1)),
      High: Number((product.demand_means.High * scale).toFixed(1))
    };

    const alternatives = getOrderAlternativesInput();
    const matrix = window.buildPayoffMatrix(product, alternatives, demands);
    const probs = getCurrentProbabilities();
    const evaluated = window.evaluateCriteria(matrix, probs);
    if (!evaluated) return;

    const rows = evaluated.rows || [];
    const tbody = document.querySelector("#table-payoff-matrix tbody");
    if (tbody) {
      tbody.innerHTML = "";
      rows.forEach((row) => {
        const tr = document.createElement("tr");
        const isWinner = evaluated.emvWinner && row.orderQty === evaluated.emvWinner.orderQty;
        if (isWinner) {
          tr.classList.add("winner-row");
        }

        const formatPayoffCell = (val) => {
          const cls = val > 0 ? "cell-positive" : val < 0 ? "cell-negative" : "";
          return `<td class="${cls}">${formatCompactNumber(val, 1)}</td>`;
        };

        tr.innerHTML = `
          <td><strong>${formatExactNumber(row.orderQty)}</strong></td>
          ${formatPayoffCell(row.payoffs.Low)}
          ${formatPayoffCell(row.payoffs.Medium)}
          ${formatPayoffCell(row.payoffs.High)}
          <td>${formatCompactNumber(row.minPayoff, 1)}</td>
          <td>${formatCompactNumber(row.maxPayoff, 1)}</td>
          <td>${formatCompactNumber(row.maxRegret, 1)}</td>
          ${formatPayoffCell(row.emv)}
        `;
        tbody.appendChild(tr);
      });
    }

    const maximinEl = document.getElementById("result-maximin");
    const maximaxEl = document.getElementById("result-maximax");
    const regretEl = document.getElementById("result-minimax-regret");
    const emvEl = document.getElementById("result-emv");

    if (maximinEl && evaluated.maximinWinner) {
      maximinEl.textContent = `Qty ${formatExactNumber(evaluated.maximinWinner.orderQty)} (Min: ${formatCompactNumber(evaluated.maximinWinner.minPayoff, 1)})`;
    }
    if (maximaxEl && evaluated.maximaxWinner) {
      maximaxEl.textContent = `Qty ${formatExactNumber(evaluated.maximaxWinner.orderQty)} (Max: ${formatCompactNumber(evaluated.maximaxWinner.maxPayoff, 1)})`;
    }
    if (regretEl && evaluated.minimaxRegretWinner) {
      regretEl.textContent = `Qty ${formatExactNumber(evaluated.minimaxRegretWinner.orderQty)} (Max Regret: ${formatCompactNumber(evaluated.minimaxRegretWinner.maxRegret, 1)})`;
    }
    if (emvEl && evaluated.emvWinner) {
      emvEl.textContent = `Qty ${formatExactNumber(evaluated.emvWinner.orderQty)} (EMV: ${formatCompactNumber(evaluated.emvWinner.emv, 1)})`;
    }

    renderEmvChart(rows);
    renderManagementRecommendations(product, evaluated, probs);
  }

  function renderManagementRecommendations(selectedProduct, currentEval, probs) {
    const dss = window.INVENTORY_DSS || {};
    const products = dss.PRODUCTS || [];
    const stores = dss.STORES || [];
    const alternatives = getOrderAlternativesInput();

    const execEl = document.getElementById("recommendation-executive-content");
    const byProdEl = document.getElementById("recommendation-by-product");
    const byStoreEl = document.getElementById("recommendation-by-store");
    const tradeoffsEl = document.getElementById("recommendation-tradeoffs-explanation");

    if (execEl && currentEval && currentEval.emvWinner) {
      execEl.innerHTML =
        `<p><strong>Primary EMV Recommendation for ${selectedProduct.product_name} (${selectedProduct.product_id}):</strong> ` +
        `Order <strong>${formatExactNumber(currentEval.emvWinner.orderQty)} units</strong> to achieve an expected payoff of ` +
        `<strong>${formatCompactNumber(currentEval.emvWinner.emv, 1)}</strong> under weights ` +
        `Low ${(probs.Low * 100).toFixed(1)}%, Medium ${(probs.Medium * 100).toFixed(1)}%, High ${(probs.High * 100).toFixed(1)}%.</p>`;
    }

    if (byProdEl && typeof window.buildPayoffMatrix === "function" && typeof window.evaluateCriteria === "function") {
      byProdEl.innerHTML = products
        .map((prod) => {
          const mat = window.buildPayoffMatrix(prod, alternatives, prod.demand_means);
          const ev = window.evaluateCriteria(mat, probs);
          if (!ev || !ev.emvWinner) {
            return `<div><strong>${prod.product_name}:</strong> N/A</div>`;
          }
          return `<div><strong>${prod.product_name}:</strong> Order <strong>${formatExactNumber(ev.emvWinner.orderQty)}</strong> units (EMV: ${formatCompactNumber(ev.emvWinner.emv, 1)})</div>`;
        })
        .join("");
    }

    if (byStoreEl && currentEval && currentEval.emvWinner) {
      const totalStoreRev = stores.reduce((acc, s) => acc + Number(s.total_revenue || 0), 0) || 1;
      const storeCount = stores.length || 1;
      byStoreEl.innerHTML = stores
        .map((st) => {
          const share = ((Number(st.total_revenue || 0) / totalStoreRev) * 100).toFixed(1);
          const suggestedQty = Math.round(
            (currentEval.emvWinner.orderQty * Number(st.total_revenue || 0)) / (totalStoreRev / storeCount)
          );
          return `<div><strong>${st.store_name} (${st.region}):</strong> ~<strong>${formatExactNumber(suggestedQty)}</strong> units allocation (${share}% revenue share)</div>`;
        })
        .join("");
    }

    if (tradeoffsEl) {
      tradeoffsEl.innerHTML =
        "<p><strong>Why Criteria Differ:</strong> <em>Maximin</em> protects against worst-case overstock/low demand, " +
        "<em>Maximax</em> chases peak demand upside, <em>Minimax Regret</em> minimizes missed opportunity across states, " +
        "and <em>EMV</em> weights outcomes by demand probabilities.</p>" +
        "<p><strong>Cost Impact (High-Cost vs. Low-Cost Items):</strong> High-unit-cost items with steep holding and stockout penalties " +
        "(such as <strong>Portable SSD 1TB</strong> with holding cost 6.0 and stockout penalty 15.0) penalize miscalculated order sizes heavily, " +
        "pushing conservative and regret-averse rules toward tighter quantities compared to lower-cost items with smaller penalties.</p>";
    }
  }

  function bindEvents() {
    const toggleBtn = document.getElementById("btn-toggle-sidebar");
    const backdrop = document.getElementById("sidebar-backdrop");
    if (toggleBtn) {
      toggleBtn.addEventListener("click", () => {
        const isOpen = !document.body.classList.contains("sidebar-open");
        setSidebarOpen(isOpen);
      });
    }
    if (backdrop) {
      backdrop.addEventListener("click", () => setSidebarOpen(false));
    }

    document.querySelectorAll(".sidebar-nav .nav-item, [data-section]").forEach((btn) => {
      btn.addEventListener("click", (e) => {
        const secId = btn.getAttribute("data-section");
        if (secId) {
          e.preventDefault();
          switchSection(secId, btn.id || null);
        }
      });
    });

    const generateChartBtn = document.getElementById("btn-generate-chart");
    if (generateChartBtn) {
      generateChartBtn.addEventListener("click", renderDynamicChartFromControls);
    }

    ["select-x-axis", "select-y-axis", "select-chart-type"].forEach((id) => {
      const el = document.getElementById(id);
      if (el) {
        el.addEventListener("change", renderDynamicChartFromControls);
      }
    });

    window.addEventListener("resize", () => {
      resizeOverviewCharts();
      if (emvChartInstance && typeof emvChartInstance.resize === "function") {
        emvChartInstance.resize();
      }
      if (olapChartInstance && typeof olapChartInstance.resize === "function") {
        olapChartInstance.resize();
      }
    });

    document.querySelectorAll("#olap-operations-buttons .btn-olap, [data-operation]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const op = btn.getAttribute("data-operation");
        if (op) executeOlapOperation(op);
      });
    });

    const decisionControls = [
      "select-decision-product",
      "select-decision-store",
      "input-order-quantities",
      "slider-prob-low",
      "slider-prob-medium",
      "slider-prob-high"
    ];
    decisionControls.forEach((id) => {
      const el = document.getElementById(id);
      if (el) {
        el.addEventListener("input", updateDecisionSection);
        el.addEventListener("change", updateDecisionSection);
      }
    });

    const resetProbsBtn = document.getElementById("btn-reset-probabilities");
    if (resetProbsBtn) {
      resetProbsBtn.addEventListener("click", () => {
        const hist = (window.INVENTORY_DSS && window.INVENTORY_DSS.HISTORICAL_PROBABILITIES) || {
          Low: 0.2667,
          Medium: 0.4333,
          High: 0.3000
        };
        const lowEl = document.getElementById("slider-prob-low");
        const medEl = document.getElementById("slider-prob-medium");
        const highEl = document.getElementById("slider-prob-high");
        if (lowEl) lowEl.value = (hist.Low * 100).toFixed(1);
        if (medEl) medEl.value = (hist.Medium * 100).toFixed(1);
        if (highEl) highEl.value = (hist.High * 100).toFixed(1);
        updateDecisionSection();
      });
    }
  }

  function initApp() {
    populateKpis();
    populateDecisionSelectors();
    bindEvents();
    renderOverviewCharts();
    renderDynamicChartFromControls();
    executeOlapOperation("rollup");
    updateDecisionSection();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initApp);
  } else {
    initApp();
  }
})();