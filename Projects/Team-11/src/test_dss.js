'use strict';

const assert = require('node:assert/strict');
const {
  openDb,
  getCatalog,
  getOverview,
  getSqlPresets,
  runSqlPreset,
  runOlapOperation
} = require('./sql_olap_service');
const { evaluateDecisionMatrix, buildDecisionModel } = require('./decision_engine');
const { createServer } = require('./server');

async function runTests() {
  const db = openDb();

  try {
    // 1. Star Schema & Dataset Integrity
    const catalog = getCatalog(db);
    assert.equal(catalog.products.length, 12, 'Expected 12 products');
    assert.equal(catalog.stores.length, 5, 'Expected 5 stores');
    assert.equal(catalog.years.length, 2, 'Expected 2 years (2025, 2026)');

    const overview = getOverview(db);
    assert.equal(overview.kpis.total_cycles, 6240, 'Expected 6,240 replenishment cycles');
    assert.equal(overview.monthlyTrend.length, 24, 'Expected 24 monthly points');
    assert.equal(overview.byCategory.length, 4, 'Expected 4 product categories');
    assert.equal(overview.byStore.length, 5, 'Expected 5 stores');
    assert.equal(overview.byRegime.length, 3, 'Expected 3 demand regimes');

    // 2. All 5 SQL Analysis Presets
    const presets = getSqlPresets();
    assert.equal(presets.length, 5, 'Expected 5 SQL presets');
    for (const preset of presets) {
      const res = runSqlPreset(db, preset.id);
      assert.ok(res.rows.length > 0, `SQL preset ${preset.id} returned empty result`);
    }

    // 3. All 4 OLAP Operations
    const rollupGeo = runOlapOperation(db, { operation: 'rollup', hierarchy: 'geography' });
    assert.ok(rollupGeo.rows.some((r) => r.region === 'ALL REGIONS (Grand Total)'));
    const rollupTime = runOlapOperation(db, { operation: 'rollup', hierarchy: 'time' });
    assert.ok(rollupTime.rows.some((r) => r.year_level === 'ALL YEARS (Grand Total)'));
    const drillProduct = runOlapOperation(db, {
      operation: 'drilldown',
      dimension: 'product',
      level: 3,
      filterValue: 'Electronics'
    });
    assert.equal(drillProduct.rows.length, 3, 'Expected 3 Electronics SKUs in drill-down');

    const sliceQ4 = runOlapOperation(db, {
      operation: 'slice',
      sliceDim: 'quarter',
      sliceValue: 'Q4'
    });
    assert.ok(sliceQ4.rows.length > 0, 'Slice on Q4 returned no rows');

    const diceSub = runOlapOperation(db, {
      operation: 'dice',
      years: [2026],
      seasons: ['Autumn', 'Winter'],
      regions: ['Greater Cairo'],
      categories: ['Electronics']
    });
    assert.equal(diceSub.rows.length, 2, 'Expected 2 rows for 2026 Autumn/Winter Greater Cairo Electronics');

    // 4. Exact Hand-Verified Math for Decision Modeling Criteria
    const evalResult = evaluateDecisionMatrix({
      alternatives: [100, 200, 300, 400],
      states: [
        { id: 'Low', label: 'Low Demand', demand: 100, probability: 0.25 },
        { id: 'Medium', label: 'Medium Demand', demand: 220, probability: 0.45 },
        { id: 'High', label: 'High Demand', demand: 360, probability: 0.30 }
      ],
      economics: {
        unitCost: 120,
        sellingPrice: 200,
        holdingCost: 35,
        stockoutPenalty: 25
      }
    });

    // Q=100 payoffs: [8000, 5000, 1500], EMV = 4700
    assert.equal(evalResult.payoffRows[0].cells[0].payoff, 8000);
    assert.equal(evalResult.payoffRows[0].cells[1].payoff, 5000);
    assert.equal(evalResult.payoffRows[0].cells[2].payoff, 1500);
    assert.equal(evalResult.payoffRows[0].emv, 4700);

    // Q=200 payoffs: [-7500, 15500, 12000], EMV = 8700
    assert.equal(evalResult.payoffRows[1].cells[0].payoff, -7500);
    assert.equal(evalResult.payoffRows[1].cells[1].payoff, 15500);
    assert.equal(evalResult.payoffRows[1].cells[2].payoff, 12000);
    assert.equal(evalResult.payoffRows[1].emv, 8700);

    // Q=400 payoffs: [-38500, -10300, 22600]
    assert.equal(evalResult.payoffRows[3].cells[2].payoff, 22600);

    assert.equal(evalResult.winners.maximin, 100, 'Maximin should pick 100');
    assert.equal(evalResult.winners.maximax, 400, 'Maximax should pick 400');
    assert.equal(evalResult.winners.minimaxRegret, 200, 'Minimax Regret should pick 200');
    assert.equal(evalResult.winners.emv, 200, 'EMV should pick 200');

    // EVwPI = 0.25*8000 + 0.45*15500 + 0.30*22600 = 2000 + 6975 + 6780 = 15755; EVPI = 15755 - 8700 = 7055
    assert.equal(evalResult.evwpi, 15755);
    assert.equal(evalResult.evpi, 7055);

    // 5. Database-Backed Model Verification (4-way divergence on SKU 10)
    const sku10Model = buildDecisionModel(db, { productId: 10 });
    assert.deepEqual(sku10Model.winners, {
      maximin: 100,
      maximax: 400,
      minimaxRegret: 200,
      emv: 300
    });

    // 6. Live HTTP Server & API Integration Tests
    const server = createServer(db);
    await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
    const { port } = server.address();
    const baseUrl = `http://127.0.0.1:${port}`;

    try {
      const htmlRes = await fetch(`${baseUrl}/`);
      assert.equal(htmlRes.status, 200);
      const htmlText = await htmlRes.text();
      assert.ok(htmlText.includes('dir="rtl"'));
      assert.ok(htmlText.includes('نظام دعم قرار إعادة تعبئة المخزون الذكي'));

      const health = await (await fetch(`${baseUrl}/api/health`)).json();
      assert.equal(health.status, 'ok');

      const sqlRes = await (await fetch(`${baseUrl}/api/sql/run?id=sql-3`)).json();
      assert.ok(sqlRes.rows.length > 0);

      const olapRes = await (
        await fetch(`${baseUrl}/api/olap`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ operation: 'slice', sliceDim: 'quarter', sliceValue: 'Q4' })
        })
      ).json();
      assert.ok(olapRes.rows.length > 0);

      const decRes = await (
        await fetch(`${baseUrl}/api/decision`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ productId: 1, storeId: 'ALL', alternatives: [100, 200, 300, 400], lang: 'ar' })
        })
      ).json();
      assert.equal(decRes.winners.emv, 200);
      assert.ok(decRes.recommendation.rationale.length >= 3);
      assert.ok(decRes.recommendation.rationale[0].includes('احتمالات طلب'));
    } finally {
      await new Promise((resolve) => server.close(resolve));
    }

    console.log('ALL DSS TESTS PASSED (Database, SQL, OLAP, Decision Math, and HTTP APIs verified).');
  } finally {
    db.close();
  }
}

runTests().catch((err) => {
  console.error('TEST FAILED:', err);
  process.exit(1);
});
