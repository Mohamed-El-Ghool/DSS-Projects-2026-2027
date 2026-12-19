/* ==========================================================================
   Smart Inventory Replenishment DSS - Decision Engine & Criteria Evaluator
   Course: IS431 Decision Support Systems
   ========================================================================== */

(function () {
  function calculatePayoff(orderQty, actualDemand, productObj) {
    const q = Number(orderQty || 0);
    const d = Number(actualDemand || 0);

    const unitPrice = Number(productObj.unit_price || 0);
    const unitCost = Number(productObj.unit_cost || 0);
    const holdingCost = Number(productObj.holding_cost_per_unit || 0);
    const stockoutPenalty = Number(productObj.stockout_penalty_per_unit || 0);

    const sold = Math.min(q, d);
    const leftover = Math.max(0, q - d);
    const shortage = Math.max(0, d - q);

    const unitMargin = unitPrice - unitCost;
    const netProfit = sold * unitMargin - leftover * holdingCost - shortage * stockoutPenalty;

    return Number(netProfit.toFixed(2));
  }

  function buildPayoffMatrix(productObj, orderAlternatives, customDemands) {
    const dss = window.INVENTORY_DSS || {};
    const alternatives =
      Array.isArray(orderAlternatives) && orderAlternatives.length > 0
        ? orderAlternatives
        : (dss.DECISION_CONFIG && dss.DECISION_CONFIG.ORDER_ALTERNATIVES) || [100, 150, 200, 250, 300];

    const demands = customDemands || (productObj && productObj.demand_means) || {
      Low: 100,
      Medium: 160,
      High: 220
    };

    return alternatives.map((qty) => {
      const lowPayoff = calculatePayoff(qty, demands.Low, productObj);
      const mediumPayoff = calculatePayoff(qty, demands.Medium, productObj);
      const highPayoff = calculatePayoff(qty, demands.High, productObj);

      return {
        orderQty: Number(qty),
        demands: {
          Low: Number(demands.Low),
          Medium: Number(demands.Medium),
          High: Number(demands.High)
        },
        payoffs: {
          Low: lowPayoff,
          Medium: mediumPayoff,
          High: highPayoff
        }
      };
    });
  }

  function evaluateCriteria(payoffMatrix, probabilities) {
    const defaultProbs =
      (window.INVENTORY_DSS && window.INVENTORY_DSS.HISTORICAL_PROBABILITIES) || {
        Low: 0.2667,
        Medium: 0.4333,
        High: 0.3000
      };

    const rawProbs = probabilities || defaultProbs;
    const pLow = Number(rawProbs.Low ?? defaultProbs.Low);
    const pMed = Number(rawProbs.Medium ?? defaultProbs.Medium);
    const pHigh = Number(rawProbs.High ?? defaultProbs.High);
    const sumProbs = pLow + pMed + pHigh;

    const normProbs =
      sumProbs > 0
        ? { Low: pLow / sumProbs, Medium: pMed / sumProbs, High: pHigh / sumProbs }
        : { Low: 1 / 3, Medium: 1 / 3, High: 1 / 3 };

    const states = ["Low", "Medium", "High"];
    const bestInState = {};
    states.forEach((state) => {
      const values = payoffMatrix.map((row) => row.payoffs[state]);
      bestInState[state] = values.length > 0 ? Math.max(...values) : 0;
    });

    const regretTable = payoffMatrix.map((row) => {
      const regrets = {
        Low: Number((bestInState.Low - row.payoffs.Low).toFixed(2)),
        Medium: Number((bestInState.Medium - row.payoffs.Medium).toFixed(2)),
        High: Number((bestInState.High - row.payoffs.High).toFixed(2))
      };
      const maxRegret = Math.max(regrets.Low, regrets.Medium, regrets.High);
      return {
        orderQty: row.orderQty,
        regrets,
        maxRegret: Number(maxRegret.toFixed(2))
      };
    });

    const evaluatedRows = payoffMatrix.map((row, idx) => {
      const minPayoff = Math.min(row.payoffs.Low, row.payoffs.Medium, row.payoffs.High);
      const maxPayoff = Math.max(row.payoffs.Low, row.payoffs.Medium, row.payoffs.High);
      const maxRegret = regretTable[idx].maxRegret;
      const emv = Number(
        (
          row.payoffs.Low * normProbs.Low +
          row.payoffs.Medium * normProbs.Medium +
          row.payoffs.High * normProbs.High
        ).toFixed(2)
      );

      return {
        orderQty: row.orderQty,
        payoffs: row.payoffs,
        minPayoff: Number(minPayoff.toFixed(2)),
        maxPayoff: Number(maxPayoff.toFixed(2)),
        maxRegret,
        emv
      };
    });

    let maximinWinner = evaluatedRows[0] || null;
    let maximaxWinner = evaluatedRows[0] || null;
    let minimaxRegretWinner = evaluatedRows[0] || null;
    let emvWinner = evaluatedRows[0] || null;

    evaluatedRows.forEach((item) => {
      if (!maximinWinner || item.minPayoff > maximinWinner.minPayoff) {
        maximinWinner = item;
      }
      if (!maximaxWinner || item.maxPayoff > maximaxWinner.maxPayoff) {
        maximaxWinner = item;
      }
      if (!minimaxRegretWinner || item.maxRegret < minimaxRegretWinner.maxRegret) {
        minimaxRegretWinner = item;
      }
      if (!emvWinner || item.emv > emvWinner.emv) {
        emvWinner = item;
      }
    });

    return {
      rows: evaluatedRows,
      regretTable,
      maximinWinner,
      maximaxWinner,
      minimaxRegretWinner,
      emvWinner
    };
  }

  window.DECISION_ENGINE = {
    calculatePayoff,
    buildPayoffMatrix,
    evaluateCriteria
  };

  window.calculatePayoff = calculatePayoff;
  window.buildPayoffMatrix = buildPayoffMatrix;
  window.evaluateCriteria = evaluateCriteria;
})();