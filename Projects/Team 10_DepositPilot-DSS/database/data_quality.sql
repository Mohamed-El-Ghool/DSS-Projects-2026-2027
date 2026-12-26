-- =====================================================================
-- database/data_quality.sql
-- Lab 4 ("Finding the defects") applied to this project's own dataset.
--
-- Six defect classes, in the same order the lab uses them:
--   DQ1 validity        impossible or out-of-range values
--   DQ2 completeness    missing information, including the disguised kind
--   DQ3 consistency     two columns that describe the same fact disagree
--   DQ4 units           a value whose meaning depends on a unit nobody wrote
--   DQ5 uniqueness      the same row arriving twice
--   DQ6 leakage         a column that is only known after the outcome
-- and DQ7, the single report query that scores the whole file in one row.
--
-- Run with:  python src/data_quality.py
-- =====================================================================

-- DQ1  VALIDITY: values that cannot be true
SELECT 'DQ1.1 age outside 18-100' AS rule, COUNT(*) AS defects
FROM campaign
WHERE age < 18 OR age > 100;

SELECT 'DQ1.2 duration<=0 or attempts<1' AS rule, COUNT(*) AS defects
FROM campaign
WHERE duration <= 0 OR attempts < 1;

SELECT 'DQ1.3 pdays outside 0-999' AS rule, COUNT(*) AS defects
FROM campaign
WHERE pdays < 0 OR pdays > 999;

-- DQ2  COMPLETENESS: what is missing, including the disguised kind
SELECT 'DQ2.1 unknown: job' AS rule, COUNT(*) AS defects FROM campaign WHERE job = 'unknown'
UNION ALL SELECT 'DQ2.1 unknown: marital',   COUNT(*) FROM campaign WHERE marital = 'unknown'
UNION ALL SELECT 'DQ2.1 unknown: education', COUNT(*) FROM campaign WHERE education = 'unknown'
UNION ALL SELECT 'DQ2.1 unknown: default',   COUNT(*) FROM campaign WHERE default_flag = 'unknown'
UNION ALL SELECT 'DQ2.1 unknown: housing',   COUNT(*) FROM campaign WHERE housing = 'unknown'
UNION ALL SELECT 'DQ2.1 unknown: loan',      COUNT(*) FROM campaign WHERE loan = 'unknown';

SELECT 'DQ2.2 months never recorded' AS rule, 12 - COUNT(DISTINCT month_num) AS defects
FROM campaign;

-- DQ3  CONSISTENCY: one fact written twice, disagreeing
SELECT 'DQ3.1 pdays=999 but poutcome<>nonexistent' AS rule, COUNT(*) AS defects
FROM campaign
WHERE pdays = 999 AND poutcome <> 'nonexistent';

SELECT 'DQ3.2 poutcome=nonexistent but pdays<>999' AS rule, COUNT(*) AS defects
FROM campaign
WHERE poutcome = 'nonexistent' AND pdays <> 999;

SELECT 'DQ3.3 month_num disagrees with macro' AS rule, COUNT(*) AS defects
FROM campaign c JOIN macro m USING (month)
WHERE c.month_num <> m.month_num;

SELECT 'DQ3.4 job labels with a trailing dot' AS rule, COUNT(*) AS defects
FROM campaign
WHERE job LIKE '%.';

-- DQ4  UNITS: a number whose meaning depends on a unit nobody wrote down
SELECT 'DQ4.1 mean duration in seconds' AS rule,
       CAST(ROUND(AVG(duration)) AS BIGINT) AS defects
FROM campaign;

SELECT 'DQ4.1 calls over 30 minutes' AS rule, COUNT(*) AS defects
FROM campaign WHERE duration > 1800;

SELECT 'DQ4.2 max euribor3m x1000 (percent units)' AS rule,
       CAST(ROUND(MAX(euribor3m) * 1000) AS BIGINT) AS defects
FROM campaign;

SELECT 'DQ4.3 emp_var_rate negative rows' AS rule, COUNT(*) AS defects
FROM campaign WHERE emp_var_rate < 0;

-- DQ5  UNIQUENESS: the extract ran twice
SELECT 'DQ5.1 duplicate call_id' AS rule, COUNT(*) AS defects
FROM (SELECT call_id FROM campaign GROUP BY call_id HAVING COUNT(*) > 1);

SELECT 'DQ5.2 duplicate calls (all source columns)' AS rule, COUNT(*) AS defects
FROM (
    SELECT age, job, marital, education, default_flag, housing, loan, contact,
           month, day_of_week, duration, attempts, pdays, previous, poutcome,
           emp_var_rate, cons_price_idx, cons_conf_idx, euribor3m, nr_employed,
           subscribed
    FROM campaign
    GROUP BY ALL
    HAVING COUNT(*) > 1
);

-- DQ6  LEAKAGE: a column that only exists after the outcome is known
SELECT 'DQ6.1 mean duration, non-subscribers (s)' AS rule,
       CAST(ROUND(AVG(duration)) AS BIGINT) AS defects
FROM campaign WHERE converted = 0;

SELECT 'DQ6.1 mean duration, subscribers (s)' AS rule,
       CAST(ROUND(AVG(duration)) AS BIGINT) AS defects
FROM campaign WHERE converted = 1;

-- DQ7  ONE QUERY THAT SCORES THE WHOLE FILE
SELECT
    COUNT(*)                                                      AS total_rows,
    COUNT(CASE WHEN age < 18 OR age > 100 THEN 1 END)             AS bad_age,
    COUNT(CASE WHEN duration <= 0 THEN 1 END)                     AS zero_duration,
    COUNT(CASE WHEN job = 'unknown' THEN 1 END)                   AS unknown_job,
    COUNT(CASE WHEN education = 'unknown' THEN 1 END)             AS unknown_education,
    COUNT(CASE WHEN default_flag = 'unknown' THEN 1 END)          AS unknown_default,
    COUNT(CASE WHEN pdays = 999 AND poutcome <> 'nonexistent'
               THEN 1 END)                                        AS pdays_vs_poutcome,
    COUNT(CASE WHEN duration > 1800 THEN 1 END)                   AS over_30_minutes
FROM campaign;
