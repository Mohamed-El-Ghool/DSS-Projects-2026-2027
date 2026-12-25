# Mapping: DSS Mini Project requirements -> implementation

| Requirement (DSS_Mini_Project.pptx) | Where in the system |
|---|---|
| Database with multiple related tables, real-looking data | `Database/FTIDSS_Full_Database_With_Data.sql` (6 tables, 412 rows) |
| SQL queries: SELECT, JOIN, GROUP BY, aggregates | `SQL Explorer` (7 queries, each shows its SQL) |
| OLAP / multidimensional model (dimensions, measures, hierarchy) | `Analytics > OLAP Cube`: Position x OpponentStyle x Month(Stage); measures AvgRating, Goals, Appearances |
| 3D cube visualisation | Plotly scatter3d (colour = rating, size = goals) |
| Slice | Slice button + style selector (default High Press) |
| Dice | Round 2 AND Home AND Position IN (MID, FWD) |
| Roll-up | `GROUP BY ROLLUP (TournamentStage, MonthName)` with Stage Total / Grand Total |
| Drill-down | Position -> Players -> Match-by-match (click bars) |
| Show SQL behind each operation | "View SQL" box on every operation |
| Decision under uncertainty: payoff matrix, states, probabilities | `Decision Analysis` page (table `TacticalPayoffMatrix`), editable by the analyst |
| Maximin, Maximax, Minimax Regret, EMV | `DecisionAnalysisService`, regret table + winner highlighted per criterion |
| Explain how values were calculated | Rationale per cell + historical evidence SQL + opponent-style frequency |
| Final recommendation + explanation | Green recommendation banner and per-criterion explanations; also drives the suggested formation on `Squad & Selection` |
| Dashboard with charts / KPIs | Coach dashboard (availability doughnut, readiness bar, attention list, next match) |
| Role-based access, confidentiality | ASP.NET Identity, 4 roles, status-only for Coach |

Expected results with the seeded data (computed by hand from the payoff table):

| Criterion | A1 Offensive 4-3-3 | A2 Balanced 4-2-3-1 | A3 Defensive 5-3-2 | Winner |
|---|---|---|---|---|
| Maximin | 42 | 74 | 50 | A2 |
| Maximax | 92 | 82 | 85 | A1 |
| Max regret | 43 | 16 | 42 | A2 |
| EMV | 68.90 | 77.70 | 67.85 | A2 |

Recommendation: A2 Balanced (4-2-3-1) wins 3 of 4 criteria.

## Extension: Lineup Lab (not required by the slides)
Coach-defined line-up / formation / playing style -> estimated win probability with a transparent breakdown
(baseline history + line-up strength + plan payoff). Uses the same payoff matrix (known state column, or EMV when the opponent style is unknown).

The Lineup Lab also models the opponent (style, formation, line ratings via Opponent profiles), venue, formation shape and out-of-position players; every change recalculates the win probability.
