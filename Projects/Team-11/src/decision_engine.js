'use strict';

function round2(n) {
  return Math.round(n * 100) / 100;
}

function normalizeProbabilities(probs) {
  const sum = probs.reduce((acc, v) => acc + v, 0);
  if (sum <= 0) {
    return [1 / 3, 1 / 3, 1 / 3];
  }
  return probs.map((v) => v / sum);
}

/**
 * Pure computation of Payoff Matrix, Regret Matrix, and the 4 DSS criteria:
 * Maximin, Maximax, Minimax Regret, and EMV (plus EVPI).
 */
function evaluateDecisionMatrix({
  alternatives,
  states,
  economics
}) {
  const { unitCost, sellingPrice, holdingCost, stockoutPenalty } = economics;
  const probs = normalizeProbabilities(states.map((s) => s.probability));

  const payoffRows = alternatives.map((orderQty) => {
    const cells = states.map((state) => {
      const demand = state.demand;
      const sold = Math.min(orderQty, demand);
      const leftover = Math.max(orderQty - demand, 0);
      const unmet = Math.max(demand - orderQty, 0);
      const revenue = round2(sold * sellingPrice);
      const purchaseCost = round2(orderQty * unitCost);
      const holdingWasteCost = round2(leftover * holdingCost);
      const stockoutPenaltyCost = round2(unmet * stockoutPenalty);
      const payoff = round2(revenue - purchaseCost - holdingWasteCost - stockoutPenaltyCost);

      return {
        stateId: state.id,
        stateLabel: state.label,
        demand,
        sold,
        leftover,
        unmet,
        revenue,
        purchaseCost,
        holdingWasteCost,
        stockoutPenaltyCost,
        payoff
      };
    });

    const payoffs = cells.map((c) => c.payoff);
    const minPayoff = Math.min(...payoffs);
    const maxPayoff = Math.max(...payoffs);
    const emv = round2(payoffs.reduce((sum, p, idx) => sum + p * probs[idx], 0));

    return {
      orderQty,
      label: `Order ${orderQty} units`,
      cells,
      minPayoff,
      maxPayoff,
      emv
    };
  });

  // Best payoff per state of nature (used for Regret Matrix & EVwPI)
  const bestPayoffPerState = states.map((_, stateIdx) =>
    Math.max(...payoffRows.map((row) => row.cells[stateIdx].payoff))
  );

  const regretRows = payoffRows.map((row) => {
    const regrets = row.cells.map((cell, stateIdx) =>
      round2(bestPayoffPerState[stateIdx] - cell.payoff)
    );
    return {
      orderQty: row.orderQty,
      label: row.label,
      regrets,
      maxRegret: Math.max(...regrets)
    };
  });

  // 1. Maximin (highest minimum payoff)
  const maximinWinner = payoffRows.reduce((best, cur) =>
    cur.minPayoff > best.minPayoff ? cur : best
  );

  // 2. Maximax (highest maximum payoff)
  const maximaxWinner = payoffRows.reduce((best, cur) =>
    cur.maxPayoff > best.maxPayoff ? cur : best
  );

  // 3. Minimax Regret (lowest maximum regret)
  const minimaxRegretWinner = regretRows.reduce((best, cur) =>
    cur.maxRegret < best.maxRegret ? cur : best
  );

  // 4. EMV (highest expected monetary value)
  const emvWinner = payoffRows.reduce((best, cur) =>
    cur.emv > best.emv ? cur : best
  );

  // Expected Value with Perfect Information (EVwPI) & EVPI
  const evwpi = round2(
    bestPayoffPerState.reduce((sum, bestVal, idx) => sum + bestVal * probs[idx], 0)
  );
  const evpi = round2(evwpi - emvWinner.emv);

  const criteriaSummary = [
    {
      criterion: 'Maximin (Wald)',
      riskProfile: 'Conservative / Risk-Averse',
      rule: 'Maximize the minimum payoff across all demand states',
      recommendedQty: maximinWinner.orderQty,
      metricLabel: 'Worst-Case Payoff',
      metricValue: maximinWinner.minPayoff
    },
    {
      criterion: 'Maximax',
      riskProfile: 'Optimistic / Risk-Seeking',
      rule: 'Maximize the best possible payoff across all demand states',
      recommendedQty: maximaxWinner.orderQty,
      metricLabel: 'Best-Case Payoff',
      metricValue: maximaxWinner.maxPayoff
    },
    {
      criterion: 'Minimax Regret (Savage)',
      riskProfile: 'Balanced / Regret-Minimizing',
      rule: 'Minimize the maximum opportunity loss across states',
      recommendedQty: minimaxRegretWinner.orderQty,
      metricLabel: 'Maximum Regret',
      metricValue: minimaxRegretWinner.maxRegret
    },
    {
      criterion: 'EMV (Expected Monetary Value)',
      riskProfile: 'Risk-Neutral (Probability-Weighted)',
      rule: 'Maximize probability-weighted payoff using historical frequencies',
      recommendedQty: emvWinner.orderQty,
      metricLabel: 'Expected Payoff (EMV)',
      metricValue: emvWinner.emv
    }
  ];

  return {
    states: states.map((s, idx) => ({ ...s, probability: round2(probs[idx]) })),
    bestPayoffPerState,
    payoffRows,
    regretRows,
    criteriaSummary,
    winners: {
      maximin: maximinWinner.orderQty,
      maximax: maximaxWinner.orderQty,
      minimaxRegret: minimaxRegretWinner.orderQty,
      emv: emvWinner.orderQty
    },
    evwpi,
    evpi
  };
}

function buildRecommendationNarrative(product, storeLabel, evaluation, historicalStats, lang = 'en') {
  const { winners, criteriaSummary, states, payoffRows, evpi } = evaluation;
  const uniqueQty = new Set(Object.values(winners));
  const emvRow = payoffRows.find((r) => r.orderQty === winners.emv);
  const regretRow = evaluation.regretRows.find((r) => r.orderQty === winners.minimaxRegret);

  const primaryQty =
    product.is_perishable === 1 && winners.minimaxRegret < winners.emv
      ? winners.minimaxRegret
      : winners.emv;

  const primaryCriterion =
    primaryQty === winners.emv ? 'EMV' : 'Minimax Regret';

  const improvementVsLegacy =
    historicalStats && typeof historicalStats.avgLegacyProfit === 'number'
      ? round2(emvRow.emv - historicalStats.avgLegacyProfit)
      : null;

  if (lang === 'ar') {
    const arCriteria = criteriaSummary.map((c) => {
      if (c.criterion.startsWith('Maximin')) {
        return { ...c, criterion: 'معيار أقل الأضرار (Maximin)', riskProfile: 'متحفظ / يتجنب المخاطرة', metricLabel: 'أسوأ عائد محتمل' };
      }
      if (c.criterion.startsWith('Maximax')) {
        return { ...c, criterion: 'معيار أعلى العوائد (Maximax)', riskProfile: 'متفائل / يبحث عن أعلى ربح', metricLabel: 'أفضل عائد محتمل' };
      }
      if (c.criterion.startsWith('Minimax')) {
        return { ...c, criterion: 'معيار أقل أقصى ندم (Minimax Regret)', riskProfile: 'متوازن / يقلل تكلفة الفرصة الضائعة', metricLabel: 'أقصى ندم محتمل' };
      }
      return { ...c, criterion: 'القيمة النقدية المتوقعة (EMV)', riskProfile: 'محايد للمخاطرة (مرجح بالاحتمالات)', metricLabel: 'العائد المتوقع (EMV)' };
    });

    const divergenceNote =
      uniqueQty.size > 1
        ? `تختلف توصيات المعايير (${[...uniqueQty].join('، ')} وحدة) لأن كل معيار يعكس نظرة مختلفة للمخاطرة: معيار Maximin (${winners.maximin}) يحمي الشركة في حالة الطلب المنخفض (${states[0].demand} وحدة) حيث تبلغ خسارة التخزين والتلف ${product.holdingCost} ج.م/وحدة؛ ومعيار Maximax (${winners.maximax}) يستهدف أقصى ربح عند الطلب المرتفع (${states[2].demand} وحدة)؛ بينما يوازن Minimax Regret (${winners.minimaxRegret}) وEMV (${winners.emv}) بين تكلفة الفائض وغرامة نفاد المخزون (${product.stockoutPenalty} ج.م/وحدة).`
        : `تتفق جميع المعايير الأربعة على طلب ${winners.emv} وحدة، مما يدل على أن هذا البديل هو الأقوى عبر جميع مستويات المخاطرة.`;

    const rationale = [
      `بالنسبة للمنتج "${product.product_name}" (${storeLabel})، تُظهر البيانات التاريخية عبر ${historicalStats ? historicalStats.totalCycles : 'عدة'} دورة توريد احتمالات طلب تجريبية: منخفض (${Math.round(states[0].probability * 100)}%)، متوسط (${Math.round(states[1].probability * 100)}%)، ومرتفع (${Math.round(states[2].probability * 100)}%).`,
      divergenceNote,
      `التوصية الإدارية: اعتماد سياسة معيار ${primaryCriterion} بطلب ${primaryQty} وحدة لكل دورة (متوسط العائد المتوقع EMV = ${emvRow.emv.toLocaleString()} ج.م؛ وأقصى ندم = ${regretRow.maxRegret.toLocaleString()} ج.م).${
        product.is_perishable === 1
          ? ' ولأن هذا الصنف سريع التلف وتكلفة هدره مرتفعة، فإن الالتزام بكمية متوازنة يمنع الخسائر الحادة في أسابيع الطلب الضعيف.'
          : ''
      }`,
      improvementVsLegacy !== null
        ? `بمقارنة القرار الموصى به بمتوسط الربح التاريخي السابق (${historicalStats.avgLegacyProfit.toLocaleString()} ج.م/دورة)، يحقق النظام فرقًا قدره ${improvementVsLegacy >= 0 ? '+' : ''}${improvementVsLegacy.toLocaleString()} ج.م/دورة. وتبلغ القيمة المتوقعة للمعلومة الكاملة (EVPI) نحو ${evpi.toLocaleString()} ج.م/دورة، وهو الحد الأقصى للميزانية التي يستحق إنفاقها لتحسين دقة التنبؤ بالطلب.`
        : `القيمة المتوقعة للمعلومة الكاملة (EVPI) = ${evpi.toLocaleString()} ج.م/دورة.`
    ];

    return {
      recommendedOrderQty: primaryQty,
      primaryCriterion,
      hasDivergence: uniqueQty.size > 1,
      distinctRecommendations: [...uniqueQty],
      rationale,
      criteriaSummary: arCriteria
    };
  }

  const divergenceNote =
    uniqueQty.size > 1
      ? `Different criteria recommend different quantities (${[...uniqueQty].join(', ')} units) because each criterion prioritizes a distinct risk attitude: Maximin (${winners.maximin}) shields against Low Demand (${states[0].demand} units) where unsold stock incurs ${product.holdingCost} EGP/unit in holding/waste losses; Maximax (${winners.maximax}) chases High Demand (${states[2].demand} units); while Minimax Regret (${winners.minimaxRegret}) and EMV (${winners.emv}) balance overstock cost against lost-sales penalties (${product.stockoutPenalty} EGP/unit).`
      : `All four criteria converge on ordering ${winners.emv} units, indicating a robust dominant strategy across risk profiles.`;

  const rationale = [
    `For "${product.product_name}" (${storeLabel}), historical data across ${historicalStats ? historicalStats.totalCycles : 'multiple'} replenishment cycles shows empirical demand probabilities of Low (${Math.round(states[0].probability * 100)}%), Medium (${Math.round(states[1].probability * 100)}%), and High (${Math.round(states[2].probability * 100)}%).`,
    divergenceNote,
    `Management Recommendation: Adopt the ${primaryCriterion}-optimal policy of ordering ${primaryQty} units per cycle (EMV = ${emvRow.emv.toLocaleString()} EGP; Minimax Max Regret = ${regretRow.maxRegret.toLocaleString()} EGP).${
      product.is_perishable === 1
        ? ' Because this SKU is perishable with elevated holding/spoilage losses, keeping buffer sizes disciplined prevents write-offs during Low Demand weeks.'
        : ''
    }`,
    improvementVsLegacy !== null
      ? `Compared with the historical average cycle profit (${historicalStats.avgLegacyProfit.toLocaleString()} EGP), the recommended policy changes expected weekly profit by ${improvementVsLegacy >= 0 ? '+' : ''}${improvementVsLegacy.toLocaleString()} EGP/cycle. The Expected Value of Perfect Information (EVPI) is ${evpi.toLocaleString()} EGP/cycle, representing the upper budget limit worth investing in tighter demand forecasting.`
      : `Expected Value of Perfect Information (EVPI) = ${evpi.toLocaleString()} EGP/cycle.`
  ];

  return {
    recommendedOrderQty: primaryQty,
    primaryCriterion,
    hasDivergence: uniqueQty.size > 1,
    distinctRecommendations: [...uniqueQty],
    rationale,
    criteriaSummary
  };
}

function buildDecisionModel(db, options = {}) {
  const lang = options.lang === 'ar' ? 'ar' : 'en';
  const productId = Number(options.productId || 1);
  const storeId = options.storeId && options.storeId !== 'ALL' ? Number(options.storeId) : 'ALL';

  const product = db
    .prepare(
      `SELECT product_id, sku, product_name, category, sub_category, supplier_name,
              unit_cost, selling_price, holding_cost, stockout_penalty, is_perishable, base_weekly_demand
       FROM Dim_Product WHERE product_id = ?`
    )
    .get(productId);

  if (!product) {
    throw new Error(`Product not found for productId=${productId}`);
  }

  let storeLabel =
    lang === 'ar'
      ? 'جميع الفروع الـ 5 (متوسط الشبكة لكل دورة)'
      : 'All 5 Stores (Network Average per Store Cycle)';
  if (storeId !== 'ALL') {
    const store = db
      .prepare('SELECT store_id, store_name, city, region FROM Dim_Store WHERE store_id = ?')
      .get(storeId);
    if (!store) {
      throw new Error(`Store not found for storeId=${storeId}`);
    }
    storeLabel = `${store.store_name} (${store.city})`;
  }

  const whereClause = storeId === 'ALL' ? 'WHERE product_id = ?' : 'WHERE product_id = ? AND store_id = ?';
  const params = storeId === 'ALL' ? [productId] : [productId, storeId];

  const regimeStats = db
    .prepare(
      `SELECT
          demand_regime,
          COUNT(*) AS observations,
          ROUND(AVG(demand_qty), 0) AS avg_demand,
          MIN(demand_qty) AS min_demand,
          MAX(demand_qty) AS max_demand,
          ROUND(AVG(net_profit), 2) AS avg_profit
       FROM Fact_Inventory_Sales
       ${whereClause}
       GROUP BY demand_regime`
    )
    .all(...params);

  const legacySummary = db
    .prepare(
      `SELECT
          COUNT(*) AS total_cycles,
          ROUND(AVG(ordered_qty), 1) AS avg_ordered_qty,
          ROUND(AVG(demand_qty), 1) AS avg_demand_qty,
          ROUND(AVG(net_profit), 2) AS avg_legacy_profit
       FROM Fact_Inventory_Sales
       ${whereClause}`
    )
    .get(...params);

  const regimeMap = new Map(regimeStats.map((r) => [r.demand_regime, r]));
  const totalObs = regimeStats.reduce((sum, r) => sum + r.observations, 0) || 1;

  const customDemand = options.demandLevels || {};
  const customProbs = options.probabilities || {};

  const orderedRegimes =
    lang === 'ar'
      ? [
          { id: 'Low', label: 'طلب منخفض' },
          { id: 'Medium', label: 'طلب متوسط' },
          { id: 'High', label: 'طلب مرتفع' }
        ]
      : [
          { id: 'Low', label: 'Low Demand' },
          { id: 'Medium', label: 'Medium Demand' },
          { id: 'High', label: 'High Demand' }
        ];

  const states = orderedRegimes.map((r) => {
    const stat = regimeMap.get(r.id);
    const derivedDemand = stat ? Math.round(stat.avg_demand / 5) * 5 : product.base_weekly_demand;
    const derivedProb = stat ? stat.observations / totalObs : 1 / 3;
    const demandOverride = Number(customDemand[r.id]);
    const probOverride = Number(customProbs[r.id]);
    return {
      id: r.id,
      label: r.label,
      demand: Number.isFinite(demandOverride) && demandOverride > 0 ? demandOverride : derivedDemand,
      probability: Number.isFinite(probOverride) && probOverride >= 0 ? probOverride : derivedProb,
      historicalObservations: stat ? stat.observations : 0,
      historicalRange: stat ? `${stat.min_demand}–${stat.max_demand}` : 'N/A'
    };
  });

  const alternatives =
    Array.isArray(options.alternatives) && options.alternatives.length >= 3
      ? options.alternatives.map((n) => Math.max(10, Math.round(Number(n)))).sort((a, b) => a - b)
      : [100, 200, 300, 400];

  const ov = options.economics || {};
  const economics = {
    unitCost: Number.isFinite(Number(ov.unitCost)) && Number(ov.unitCost) > 0 ? Number(ov.unitCost) : product.unit_cost,
    sellingPrice:
      Number.isFinite(Number(ov.sellingPrice)) && Number(ov.sellingPrice) > 0
        ? Number(ov.sellingPrice)
        : product.selling_price,
    holdingCost:
      Number.isFinite(Number(ov.holdingCost)) && Number(ov.holdingCost) >= 0
        ? Number(ov.holdingCost)
        : product.holding_cost,
    stockoutPenalty:
      Number.isFinite(Number(ov.stockoutPenalty)) && Number(ov.stockoutPenalty) >= 0
        ? Number(ov.stockoutPenalty)
        : product.stockout_penalty
  };

  const effectiveProduct = { ...product, ...economics };
  const evaluation = evaluateDecisionMatrix({
    alternatives,
    states,
    economics
  });

  const recommendation = buildRecommendationNarrative(effectiveProduct, storeLabel, evaluation, {
    totalCycles: legacySummary.total_cycles,
    avgOrderedQty: legacySummary.avg_ordered_qty,
    avgDemandQty: legacySummary.avg_demand_qty,
    avgLegacyProfit: legacySummary.avg_legacy_profit
  }, lang);

  return {
    product: effectiveProduct,
    storeId,
    storeLabel,
    alternatives,
    economics,
    historicalStats: {
      totalCycles: legacySummary.total_cycles,
      avgOrderedQty: legacySummary.avg_ordered_qty,
      avgDemandQty: legacySummary.avg_demand_qty,
      avgLegacyProfit: legacySummary.avg_legacy_profit
    },
    ...evaluation,
    criteriaSummary: recommendation.criteriaSummary,
    recommendation
  };
}

module.exports = {
  evaluateDecisionMatrix,
  buildDecisionModel
};
