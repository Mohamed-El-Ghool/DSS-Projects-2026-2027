/* ==========================================================================
   Smart Inventory Replenishment DSS - 3D OLAP Cube Visualizer (Plotly.js)
   ========================================================================== */

(function () {
  let resizeObserverAttached = false;
  let lastRenderArgs = { rawData: null, activeSliceFilter: null };

  function getCurrentMode() {
    const sel = document.getElementById("select-cube-mode");
    return sel ? sel.value : "scatter3d";
  }

  function getUniqueValues(rows, key, fallbackList = []) {
    const fromRows = [];
    const seen = new Set();
    (rows || []).forEach((r) => {
      if (r[key] && !seen.has(String(r[key]))) {
        seen.add(String(r[key]));
        fromRows.push(String(r[key]));
      }
    });
    if (fromRows.length > 0) return fromRows;
    return Array.isArray(fallbackList) ? fallbackList : [];
  }

  function buildAggregatedCells(rows, products, stores, quarters) {
    const cellMap = new Map();
    rows.forEach((r) => {
      const p = String(r.product_name || "");
      const s = String(r.store_name || "");
      const q = String(r.quarter || "");
      if (!p || !s || !q) return;
      if (products.length && !products.includes(p)) return;
      if (stores.length && !stores.includes(s)) return;
      if (quarters.length && !quarters.includes(q)) return;

      const key = `${p}__${s}__${q}`;
      if (!cellMap.has(key)) {
        cellMap.set(key, {
          product: p,
          store: s,
          quarter: q,
          units: 0,
          revenue: 0
        });
      }
      const cell = cellMap.get(key);
      cell.units += Number(r.units_sold || 0);
      cell.revenue += Number(r.units_sold || 0) * Number(r.unit_price || 0);
    });
    return cellMap;
  }

  function bindCubeControls(container) {
    const modeSelect = document.getElementById("select-cube-mode");
    if (modeSelect && !modeSelect.dataset.bound) {
      modeSelect.dataset.bound = "true";
      modeSelect.addEventListener("change", () => {
        render3DCube(lastRenderArgs.rawData, lastRenderArgs.activeSliceFilter);
      });
    }

    const resetBtn = document.getElementById("btn-reset-cube-view");
    if (resetBtn && !resetBtn.dataset.bound) {
      resetBtn.dataset.bound = "true";
      resetBtn.addEventListener("click", () => {
        if (container && typeof Plotly !== "undefined" && container.data) {
          Plotly.relayout(container, {
            "scene.camera": { eye: { x: 1.55, y: 1.55, z: 1.25 } }
          });
        }
      });
    }

    if (!resizeObserverAttached && container && typeof ResizeObserver !== "undefined") {
      resizeObserverAttached = true;
      let timer = null;
      const ro = new ResizeObserver(() => {
        clearTimeout(timer);
        timer = setTimeout(() => {
          if (typeof Plotly !== "undefined" && container && container.data) {
            Plotly.Plots.resize(container);
          }
        }, 80);
      });
      ro.observe(container);
    }
  }

  function render3DCube(rawData, activeSliceFilter = null) {
    lastRenderArgs = { rawData, activeSliceFilter };
    const container = document.getElementById("olap-3d-cube");
    const detailsBox = document.getElementById("olap-cube-cell-details");
    if (!container || typeof Plotly === "undefined") {
      return;
    }

    bindCubeControls(container);

    const dss = window.INVENTORY_DSS || {};
    let rows = Array.isArray(rawData) && rawData.length > 0 ? rawData : dss.RAW_DATA || [];

    if (activeSliceFilter && activeSliceFilter.dimension && activeSliceFilter.value) {
      rows = rows.filter(
        (r) => String(r[activeSliceFilter.dimension]) === String(activeSliceFilter.value)
      );
    }

    const fallbackProducts = (dss.PRODUCTS || []).map((p) => p.product_name);
    const fallbackStores = (dss.STORES || []).map((s) => s.store_name);
    const fallbackQuarters =
      dss.PERIODS && Array.isArray(dss.PERIODS.QUARTERS)
        ? dss.PERIODS.QUARTERS.map((q) => q.quarter)
        : ["Q1", "Q2", "Q3", "Q4"];

    const products = getUniqueValues(rows, "product_name", fallbackProducts);
    const stores = getUniqueValues(rows, "store_name", fallbackStores);
    const quarters = getUniqueValues(rows, "quarter", fallbackQuarters);

    const cellMap = buildAggregatedCells(rows, products, stores, quarters);
    const mode = getCurrentMode();

    const sharedColorbar = {
      title: { text: "Units", side: "top", font: { size: 11 } },
      thickness: 12,
      len: 0.72,
      x: 1.02,
      y: 0.5,
      xpad: 6
    };

    const sharedColorscale = [
      [0, "#EF4444"],
      [0.5, "#3B82F6"],
      [1, "#10B981"]
    ];

    let traces = [];
    let layout = {};

    if (mode === "heatmap") {
      const colLabels = [];
      stores.forEach((s) => {
        quarters.forEach((q) => {
          colLabels.push(`${s} (${q})`);
        });
      });

      const zMatrix = products.map((p) =>
        colLabels.map((colLabel) => {
          const matchedKey = Array.from(cellMap.keys()).find((k) => {
            const c = cellMap.get(k);
            return c.product === p && `${c.store} (${c.quarter})` === colLabel;
          });
          return matchedKey ? cellMap.get(matchedKey).units : 0;
        })
      );

      traces = [
        {
          type: "heatmap",
          x: colLabels,
          y: products,
          z: zMatrix,
          colorscale: sharedColorscale,
          colorbar: sharedColorbar,
          hovertemplate:
            "<b>Product:</b> %{y}<br>" +
            "<b>Store &amp; Quarter:</b> %{x}<br>" +
            "<b>Units Sold:</b> %{z}<extra></extra>"
        }
      ];

      layout = {
        autosize: true,
        margin: { l: 135, r: 75, b: 95, t: 24 },
        paper_bgcolor: "rgba(0,0,0,0)",
        plot_bgcolor: "rgba(0,0,0,0)",
        xaxis: { tickangle: -25, automargin: true },
        yaxis: { automargin: true }
      };
    } else if (mode === "surface_mesh") {
      const zSurface = products.map((p) =>
        stores.map((s) => {
          let sum = 0;
          quarters.forEach((q) => {
            const c = cellMap.get(`${p}__${s}__${q}`);
            if (c) sum += c.units;
          });
          return sum;
        })
      );

      traces = [
        {
          type: "surface",
          x: stores,
          y: products,
          z: zSurface,
          colorscale: sharedColorscale,
          colorbar: sharedColorbar,
          contours: {
            z: { show: true, usecolormap: true, highlightcolor: "#0F172A", project: { z: false } }
          },
          hovertemplate:
            "<b>Store:</b> %{x}<br>" +
            "<b>Product:</b> %{y}<br>" +
            "<b>Total Units:</b> %{z}<extra></extra>"
        }
      ];

      layout = {
        autosize: true,
        margin: { l: 10, r: 70, b: 15, t: 24 },
        paper_bgcolor: "rgba(0,0,0,0)",
        plot_bgcolor: "rgba(0,0,0,0)",
        scene: {
          aspectmode: "cube",
          camera: { eye: { x: 1.55, y: 1.55, z: 1.25 } },
          xaxis: { title: "Stores", tickfont: { size: 10 } },
          yaxis: { title: "Products", tickfont: { size: 10 } },
          zaxis: { title: "Units", tickfont: { size: 10 } }
        }
      };
    } else {
      const xVals = [];
      const yVals = [];
      const zVals = [];
      const unitVals = [];
      const customData = [];

      cellMap.forEach((cell) => {
        xVals.push(cell.product);
        yVals.push(cell.store);
        zVals.push(cell.quarter);
        unitVals.push(cell.units);
        customData.push([cell.product, cell.store, cell.quarter, cell.units, cell.revenue]);
      });

      traces = [
        {
          type: "scatter3d",
          mode: "markers",
          x: xVals,
          y: yVals,
          z: zVals,
          customdata: customData,
          marker: {
            size: 8,
            sizemode: "diameter",
            color: unitVals,
            colorscale: sharedColorscale,
            colorbar: sharedColorbar,
            line: {
              color: "#0F172A",
              width: 0.8
            },
            opacity: 0.9
          },
          hovertemplate:
            "<b>Product:</b> %{customdata[0]}<br>" +
            "<b>Store:</b> %{customdata[1]}<br>" +
            "<b>Quarter:</b> %{customdata[2]}<br>" +
            "<b>Units Sold:</b> %{customdata[3]}<br>" +
            "<b>Revenue:</b> %{customdata[4]}<extra></extra>"
        }
      ];

      layout = {
        autosize: true,
        margin: { l: 10, r: 70, b: 15, t: 24 },
        paper_bgcolor: "rgba(0,0,0,0)",
        plot_bgcolor: "rgba(0,0,0,0)",
        scene: {
          aspectmode: "cube",
          camera: { eye: { x: 1.55, y: 1.55, z: 1.25 } },
          xaxis: { title: "Products (X)", tickfont: { size: 10 } },
          yaxis: { title: "Stores (Y)", tickfont: { size: 10 } },
          zaxis: { title: "Quarters (Z)", tickfont: { size: 10 } }
        }
      };
    }

    Plotly.react(container, traces, layout, {
      responsive: true,
      displayModeBar: true,
      modeBarButtonsToRemove: ["toImage"]
    });

    if (typeof container.removeAllListeners === "function") {
      container.removeAllListeners("plotly_click");
    }

    container.on("plotly_click", (eventData) => {
      if (!eventData || !eventData.points || !eventData.points.length || !detailsBox) {
        return;
      }
      const pt = eventData.points[0];
      if (pt.customdata) {
        const [prod, store, qtr, units, rev] = pt.customdata;
        detailsBox.innerHTML =
          `<strong>Selected Intersection:</strong> ${prod} &times; ${store} (${qtr}) &mdash; ` +
          `<strong>Units Sold:</strong> ${Number(units).toLocaleString()} | ` +
          `<strong>Revenue:</strong> ${Number(rev).toLocaleString()}`;
      } else {
        detailsBox.innerHTML =
          `<strong>Selected Point:</strong> ${pt.y || ""} &mdash; ${pt.x || ""} &mdash; ` +
          `<strong>Value:</strong> ${Number(pt.z || 0).toLocaleString()}`;
      }
    });
  }

  window.render3DCube = render3DCube;
})();
