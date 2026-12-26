-- =====================================================================
-- database/queries.sql
-- DSS Project - Bank Telemarketing Campaign Targeting Decision
-- Engine: DuckDB (run with: python database/run_queries.py)
--
-- Every query is numbered, says what requirement of the course it
-- demonstrates, and returns a real result set against the 41,188 calls
-- stored in database/bank_dss.duckdb.
-- =====================================================================


-- =====================================================================
-- Q1  SELECT / WHERE
-- Requirement: "SELECT/WHERE"
-- Business question: how many calls ended in a subscription, and what do
-- the successful calls look like? We filter on the outcome column.
-- =====================================================================
SELECT call_id, age, job, contact, month, duration, attempts, subscribed
FROM campaign
WHERE subscribed = 'yes'
  AND poutcome = 'success'
ORDER BY duration DESC
LIMIT 10;


-- =====================================================================
-- Q2  JOIN
-- Requirement: "JOIN"
-- Business question: do calls made in a favourable economic month convert
-- better? The economic indicators live in the `macro` table, the call facts
-- in `campaign`, so this is a real join on the month key.
-- =====================================================================
SELECT
    c.month,
    m.economic_state,
    ROUND(m.avg_euribor3m, 3)                        AS euribor3m,
    ROUND(m.avg_emp_var_rate, 3)                     AS emp_var_rate,
    COUNT(*)                                         AS calls,
    SUM(c.converted)                                 AS subscriptions,
    ROUND(AVG(c.converted) * 100, 2)                 AS conversion_pct
FROM campaign c
JOIN macro m ON c.month = m.month
GROUP BY c.month, m.economic_state, m.avg_euribor3m, m.avg_emp_var_rate
ORDER BY m.avg_euribor3m;


-- =====================================================================
-- Q3  Aggregate functions
-- Requirement: "aggregate functions"
-- Business question: the headline numbers of the campaign.
-- =====================================================================
SELECT
    COUNT(*)                                   AS total_calls,
    COUNT(DISTINCT job)                        AS distinct_jobs,
    SUM(converted)                             AS total_subscriptions,
    ROUND(AVG(converted) * 100, 2)             AS conversion_pct,
    ROUND(AVG(duration), 1)                    AS avg_duration_sec,
    MIN(duration)                              AS min_duration_sec,
    MAX(duration)                              AS max_duration_sec,
    ROUND(AVG(attempts), 2)                    AS avg_attempts,
    ROUND(SUM(duration) / 3600.0, 1)           AS total_call_hours
FROM campaign;


-- =====================================================================
-- Q4  GROUP BY + HAVING
-- Requirement: "GROUP BY and HAVING"
-- Business question: which job categories are worth targeting? We keep only
-- segments with more than 1,000 calls so the rate is statistically usable.
-- =====================================================================
SELECT
    job,
    job_class,
    COUNT(*)                                                  AS calls,
    SUM(converted)                                            AS subscriptions,
    ROUND(SUM(CASE WHEN subscribed = 'yes' THEN 1 ELSE 0 END) * 100.0
          / COUNT(*), 2)                                      AS conversion_pct
FROM campaign
GROUP BY job, job_class
HAVING COUNT(*) > 1000
ORDER BY conversion_pct DESC;


-- =====================================================================
-- Q5  WHERE + GROUP BY (comparison of the two channels)
-- Business question: is the mobile channel really better than the landline?
-- =====================================================================
SELECT
    contact,
    COUNT(*)                                     AS calls,
    SUM(converted)                               AS subscriptions,
    ROUND(AVG(converted) * 100, 2)               AS conversion_pct,
    ROUND(AVG(attempts), 2)                      AS avg_attempts,
    ROUND(AVG(duration), 1)                      AS avg_duration_sec
FROM campaign
WHERE contact IN ('cellular', 'telephone')
GROUP BY contact
ORDER BY conversion_pct DESC;


-- =====================================================================
-- Q6  ROLL-UP  (OLAP)
-- Requirement: "roll-up"
-- Rolls the month level up to the quarter level and then to the grand
-- total, in one result set. GROUPING() tells us which level a row is.
-- =====================================================================
SELECT
    CASE WHEN GROUPING(quarter) = 1 THEN 'ALL' ELSE quarter END AS quarter,
    CASE WHEN GROUPING(month)   = 1 THEN 'ALL' ELSE month   END AS month,
    COUNT(*)                                   AS calls,
    ROUND(AVG(converted) * 100, 2)             AS conversion_pct,
    GROUPING(quarter, month)                   AS grouping_level
FROM campaign
GROUP BY ROLLUP (quarter, month)
ORDER BY grouping_level DESC, quarter, month;


-- =====================================================================
-- Q7  DRILL-DOWN  (OLAP)
-- Requirement: "drill-down"
-- Same measure, three levels of detail: job class -> job -> education.
-- Level 1 of 3: job class.
-- =====================================================================
SELECT
    job_class,
    COUNT(*)                                   AS calls,
    ROUND(AVG(converted) * 100, 2)             AS conversion_pct
FROM campaign
GROUP BY job_class
ORDER BY conversion_pct DESC;

-- Level 2 of 3: drill from job class into the individual jobs.
SELECT
    job_class,
    job,
    COUNT(*)                                   AS calls,
    ROUND(AVG(converted) * 100, 2)             AS conversion_pct
FROM campaign
GROUP BY job_class, job
ORDER BY job_class, conversion_pct DESC;

-- Level 3 of 3: drill from job into education level.
SELECT
    job_class,
    job,
    education,
    COUNT(*)                                   AS calls,
    ROUND(AVG(converted) * 100, 2)             AS conversion_pct
FROM campaign
WHERE job IN ('student', 'retired')
GROUP BY job_class, job, education
HAVING COUNT(*) >= 30
ORDER BY job, conversion_pct DESC;


-- =====================================================================
-- Q8  SLICE  (OLAP)
-- Requirement: "slice"
-- One dimension fixed (contact = 'cellular'), everything else aggregated.
-- =====================================================================
SELECT
    job_class,
    COUNT(*)                                   AS calls,
    ROUND(AVG(converted) * 100, 2)             AS conversion_pct,
    ROUND(AVG(attempts), 2)                    AS avg_attempts
FROM campaign
WHERE contact = 'cellular'
GROUP BY job_class
ORDER BY conversion_pct DESC;


-- =====================================================================
-- Q9  DICE  (OLAP)
-- Requirement: "dice"
-- A sub-cube: two dimensions restricted at once (three months x previous
-- campaign outcome) and a third dimension kept as a cross-tab column.
-- =====================================================================
SELECT
    month,
    poutcome,
    COUNT(*)                                                   AS calls,
    SUM(converted)                                             AS subscriptions,
    ROUND(SUM(CASE WHEN subscribed = 'yes' THEN 1 ELSE 0 END) * 100.0
          / COUNT(*), 2)                                       AS conversion_pct
FROM campaign
WHERE month IN ('mar', 'sep', 'oct')
  AND poutcome = 'success'
GROUP BY month, poutcome
ORDER BY conversion_pct DESC;


-- =====================================================================
-- Q10  Cross-tab of the two decision dimensions used by the model
-- Business question: response rate by contact channel x previous outcome.
-- =====================================================================
SELECT
    contact,
    poutcome,
    COUNT(*)                                   AS calls,
    ROUND(AVG(converted) * 100, 2)             AS conversion_pct,
    ROUND(AVG(attempts), 2)                    AS avg_attempts
FROM campaign
GROUP BY contact, poutcome
ORDER BY contact, conversion_pct DESC;


-- =====================================================================
-- Q11  Attempts vs. success: the cost side of the decision
-- Business question: does calling the same customer more often help?
-- =====================================================================
SELECT
    CASE
        WHEN attempts = 1 THEN '1 call'
        WHEN attempts = 2 THEN '2 calls'
        WHEN attempts = 3 THEN '3 calls'
        WHEN attempts <= 5 THEN '4-5 calls'
        ELSE '6+ calls'
    END                                        AS attempt_bucket,
    COUNT(*)                                   AS calls,
    ROUND(AVG(converted) * 100, 2)             AS conversion_pct
FROM campaign
GROUP BY attempt_bucket
ORDER BY MIN(attempts);


-- =====================================================================
-- Q12  The three alternatives of the decision model, measured on real data
-- A1 = everyone, A2 = past success + students + retired, A3 = cellular only
--      and at most 2 attempts.
-- =====================================================================
SELECT 'A1 - call everyone' AS alternative,
       COUNT(*) AS customers,
       ROUND(AVG(converted) * 100, 2) AS conversion_pct,
       ROUND(AVG(attempts), 2) AS avg_attempts
FROM campaign
UNION ALL
SELECT 'A2 - past success + students + retired',
       COUNT(*),
       ROUND(AVG(converted) * 100, 2),
       ROUND(AVG(attempts), 2)
FROM campaign
WHERE poutcome = 'success' OR job IN ('student', 'retired')
UNION ALL
SELECT 'A3 - cellular only, max 2 attempts',
       COUNT(*),
       ROUND(AVG(converted) * 100, 2),
       ROUND(AVG(attempts), 2)
FROM campaign
WHERE contact = 'cellular' AND attempts <= 2;
