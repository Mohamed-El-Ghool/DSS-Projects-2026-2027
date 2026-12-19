/* ==========================================================================
   Smart Inventory Replenishment DSS - OLAP & SQL Engine
   Course: IS431 Decision Support Systems
   ========================================================================== */

(function () {
  function getDataset(data) {
    if (Array.isArray(data) && data.length > 0) {
      return data;
    }
    return (window.INVENTORY_DSS && window.INVENTORY_DSS.RAW_DATA) || [];
  }

  function getRowRevenue(row) {
    if (typeof row.revenue === "number") {
      return row.revenue;
    }
    return Number(row.units_sold || 0) * Number(row.unit_price || 0);
  }

  function getRowProfit(row) {
    const units = Number(row.units_sold || 0);
    const margin = Number(row.unit_price || 0) - Number(row.unit_cost || 0);
    return units * margin;
  }

  function aggregateByKey(rows, keyFn, labelFn) {
    const map = new Map();

    rows.forEach((row) => {
      const key = keyFn(row);
      const label = labelFn ? labelFn(row) : String(key);
      if (!map.has(key)) {
        map.set(key, {
          key,
          label,
          total_units: 0,
          total_revenue: 0,
          gross_profit: 0,
          record_count: 0
        });
      }
      const entry = map.get(key);
      entry.total_units += Number(row.units_sold || 0);
      entry.total_revenue += getRowRevenue(row);
      entry.gross_profit += getRowProfit(row);
      entry.record_count += 1;
    });

    return Array.from(map.values()).map((item) => ({
      ...item,
      avg_units: item.record_count > 0 ? Number((item.total_units / item.record_count).toFixed(2)) : 0
    }));
  }

  function runRollUp(data, groupByLevel = "region_quarter") {
    const rows = getDataset(data);

    if (groupByLevel === "region") {
      return aggregateByKey(rows, (r) => r.region, (r) => r.region);
    }
    if (groupByLevel === "quarter") {
      return aggregateByKey(rows, (r) => r.quarter, (r) => r.quarter);
    }
    if (groupByLevel === "category") {
      return aggregateByKey(rows, (r) => r.category, (r) => r.category);
    }

    // Default Roll-up: from Stores/Months up to Region & Quarter
    return aggregateByKey(
      rows,
      (r) => `${r.region} | ${r.quarter}`,
      (r) => `${r.region} (${r.quarter})`
    );
  }

  function runDrillDown(data, quarterFilter = "Q3") {
    const rows = getDataset(data);
    const filtered = quarterFilter
      ? rows.filter((r) => String(r.quarter).toUpperCase() === String(quarterFilter).toUpperCase())
      : rows;

    return aggregateByKey(
      filtered,
      (r) => `${r.month} | ${r.store_name}`,
      (r) => `${r.month} - ${r.store_name}`
    );
  }

  function runSlice(data, dimension = "region", value = "Greater Cairo") {
    const rows = getDataset(data);
    const dimKey = dimension || "region";
    const targetVal = value || "Greater Cairo";

    const filtered = rows.filter((r) => String(r[dimKey]) === String(targetVal));
    return aggregateByKey(
      filtered,
      (r) => `${r.product_id} | ${r.product_name}`,
      (r) => `${r.product_name} (${r.product_id})`
    );
  }

  function runDice(data, filtersObject = {}) {
    const rows = getDataset(data);
    const products = filtersObject.products || ["PRD-104", "PRD-106"];
    const stores = filtersObject.stores || ["Cairo Branch", "Alex Branch"];
    const quarters = filtersObject.quarters || ["Q2", "Q3"];

    const filtered = rows.filter((r) => {
      const matchProduct =
        !products.length ||
        products.includes(r.product_id) ||
        products.includes(r.product_name);
      const matchStore =
        !stores.length ||
        stores.includes(r.store_name) ||
        stores.includes(r.store_id);
      const matchQuarter = !quarters.length || quarters.includes(r.quarter);
      return matchProduct && matchStore && matchQuarter;
    });

    return aggregateByKey(
      filtered,
      (r) => `${r.product_name} | ${r.store_name} | ${r.quarter}`,
      (r) => `${r.product_name} • ${r.store_name} (${r.quarter})`
    );
  }

  function getGeneratedSQL(operationType = "rollup", params = {}) {
    switch (operationType) {
      case "drilldown": {
        const q = params.quarterFilter || "Q3";
        return [
          "SELECT month, store_name, SUM(units_sold) AS total_units,",
          "       SUM(units_sold * unit_price) AS total_revenue",
          "FROM smart_inventory_dataset",
          `WHERE quarter = '${q}'`,
          "GROUP BY month, store_name",
          "ORDER BY month ASC, total_revenue DESC;"
        ].join("\n");
      }
      case "slice": {
        const dim = params.dimension || "region";
        const val = params.value || "Greater Cairo";
        return [
          "SELECT product_id, product_name, SUM(units_sold) AS total_units,",
          "       SUM(units_sold * unit_price) AS total_revenue",
          "FROM smart_inventory_dataset",
          `WHERE ${dim} = '${val}'`,
          "GROUP BY product_id, product_name",
          "ORDER BY total_revenue DESC;"
        ].join("\n");
      }
      case "dice": {
        const prods = (params.products || ["PRD-104", "PRD-106"]).map((p) => `'${p}'`).join(", ");
        const stores = (params.stores || ["Cairo Branch", "Alex Branch"]).map((s) => `'${s}'`).join(", ");
        const quarters = (params.quarters || ["Q2", "Q3"]).map((q) => `'${q}'`).join(", ");
        return [
          "SELECT product_name, store_name, quarter,",
          "       SUM(units_sold) AS total_units,",
          "       SUM(units_sold * unit_price) AS total_revenue",
          "FROM smart_inventory_dataset",
          `WHERE product_id IN (${prods})`,
          `  AND store_name IN (${stores})`,
          `  AND quarter IN (${quarters})`,
          "GROUP BY product_name, store_name, quarter",
          "ORDER BY total_revenue DESC;"
        ].join("\n");
      }
      case "rollup":
      default: {
        return [
          "SELECT region, quarter,",
          "       SUM(units_sold) AS total_units,",
          "       SUM(units_sold * unit_price) AS total_revenue",
          "FROM smart_inventory_dataset",
          "GROUP BY region, quarter",
          "ORDER BY region ASC, quarter ASC;"
        ].join("\n");
      }
    }
  }

  window.OLAP_ENGINE = {
    runRollUp,
    runDrillDown,
    runSlice,
    runDice,
    getGeneratedSQL
  };

  window.runRollUp = runRollUp;
  window.runDrillDown = runDrillDown;
  window.runSlice = runSlice;
  window.runDice = runDice;
  window.getGeneratedSQL = getGeneratedSQL;
})();