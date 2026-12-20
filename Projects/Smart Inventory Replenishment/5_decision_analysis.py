
import duckdb

# =====================================
# 1. Connect to Database
# =====================================

con = duckdb.connect("inventory.db")

# =====================================
# 2. Get Demand Statistics
# Item 15 - Store 2
# =====================================

stats = con.execute("""
SELECT
    QUANTILE_CONT(sales, 0.25) AS q1,
    QUANTILE_CONT(sales, 0.75) AS q3
FROM sales
WHERE item = 15 AND store = 2
""").fetchone()

q1 = stats[0]
q3 = stats[1]

demand_data = con.execute("""
SELECT sales
FROM sales
WHERE item = 15 AND store = 2
""").fetchall()

low_values = [r[0] for r in demand_data if r[0] <= q1]
medium_values = [r[0] for r in demand_data if q1 < r[0] <= q3]
high_values = [r[0] for r in demand_data if r[0] > q3]

states = [
    ("Low Demand", low_values),
    ("Medium Demand", medium_values),
    ("High Demand", high_values)
]

demands = [
    sum(values) / len(values)
    for name, values in states
]

probabilities = [
    len(values) / len(demand_data)
    for name, values in states
]

print("========== DEMAND STATES ==========")

for i, (name, values) in enumerate(states):
    print(
        name,
        "| Days:", len(values),
        "| Average Demand:", round(demands[i], 2),
        "| Probability:", round(probabilities[i] * 100, 2), "%"
    )

# =====================================
# 3. Decision Alternatives
# =====================================

alternatives = [100, 200, 300]

# =====================================
# 4. Assumed Financial Values
# =====================================

selling_price = 10
purchase_cost = 6
salvage_value = 2

print("\n========== ASSUMPTIONS ==========")
print("Selling Price:", selling_price)
print("Purchase Cost:", purchase_cost)
print("Salvage Value:", salvage_value)

# =====================================
# 5. Calculate Payoff Matrix
# =====================================

payoff_matrix = []

for quantity in alternatives:

    row = []

    for demand in demands:

        sold = min(quantity, demand)
        leftover = max(quantity - demand, 0)

        revenue = sold * selling_price
        salvage_revenue = leftover * salvage_value
        purchasing_cost = quantity * purchase_cost

        profit = (
            revenue
            + salvage_revenue
            - purchasing_cost
        )

        row.append(profit)

    payoff_matrix.append(row)

print("\n========== PAYOFF MATRIX ==========")
print("Rows: Order Quantities")
print("Columns: Low, Medium, High Demand")

for i, quantity in enumerate(alternatives):
    print(
        "Order", quantity,
        ":", [round(x, 2) for x in payoff_matrix[i]]
    )

# =====================================
# 6. MAXIMIN
# =====================================

minimum_payoffs = [
    min(row) for row in payoff_matrix
]

maximin_index = minimum_payoffs.index(
    max(minimum_payoffs)
)

print("\n========== MAXIMIN ==========")
print("Minimum Payoffs:", minimum_payoffs)
print("Best Order Quantity:", alternatives[maximin_index])

# =====================================
# 7. MAXIMAX
# =====================================

maximum_payoffs = [
    max(row) for row in payoff_matrix
]

maximax_index = maximum_payoffs.index(
    max(maximum_payoffs)
)

print("\n========== MAXIMAX ==========")
print("Maximum Payoffs:", maximum_payoffs)
print("Best Order Quantity:", alternatives[maximax_index])

# =====================================
# 8. MINIMAX REGRET
# =====================================

best_payoff_per_state = [
    max(payoff_matrix[i][j] for i in range(len(alternatives)))
    for j in range(len(demands))
]

regret_matrix = []

for i in range(len(alternatives)):
    row = []

    for j in range(len(demands)):
        regret = (
            best_payoff_per_state[j]
            - payoff_matrix[i][j]
        )
        row.append(regret)

    regret_matrix.append(row)

maximum_regrets = [
    max(row) for row in regret_matrix
]

minimax_index = maximum_regrets.index(
    min(maximum_regrets)
)

print("\n========== MINIMAX REGRET ==========")
print("Regret Matrix:")

for i, quantity in enumerate(alternatives):
    print(
        "Order", quantity,
        ":", [round(x, 2) for x in regret_matrix[i]]
    )

print("Maximum Regrets:", maximum_regrets)
print("Best Order Quantity:", alternatives[minimax_index])

# =====================================
# 9. EXPECTED MONETARY VALUE (EMV)
# =====================================

emv_values = []

for row in payoff_matrix:

    emv = sum(
        row[i] * probabilities[i]
        for i in range(len(probabilities))
    )

    emv_values.append(emv)

emv_index = emv_values.index(max(emv_values))

print("\n========== EXPECTED MONETARY VALUE ==========")

for i, quantity in enumerate(alternatives):
    print(
        "Order", quantity,
        "| EMV:", round(emv_values[i], 2)
    )

print("Best Order Quantity:", alternatives[emv_index])

# =====================================
# 10. Final Comparison
# =====================================

print("\n========== FINAL DECISION COMPARISON ==========")

print("Maximin:", alternatives[maximin_index])
print("Maximax:", alternatives[maximax_index])
print("Minimax Regret:", alternatives[minimax_index])
print("EMV:", alternatives[emv_index])

con.close()

print("\nDecision Analysis Completed Successfully!")
