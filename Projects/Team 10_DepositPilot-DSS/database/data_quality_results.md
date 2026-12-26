# Lab 4 - Data-quality report on our own dataset

Source: `database/bank_dss.duckdb`, table `campaign`, 41,188 rows. Every count below is returned by `database/data_quality.sql`; run `python src/data_quality.py` to reproduce.

| defect class and rule | rows affected |
|---|---:|
| DQ1.1 age outside 18-100 | 5 |
| DQ1.2 duration<=0 or attempts<1 | 4 |
| DQ1.3 pdays outside 0-999 | 0 |
| DQ2.1 unknown: job | 330 |
| DQ2.1 unknown: marital | 80 |
| DQ2.1 unknown: education | 1,731 |
| DQ2.1 unknown: default | 8,597 |
| DQ2.1 unknown: housing | 990 |
| DQ2.1 unknown: loan | 990 |
| DQ2.2 months never recorded | 2 |
| DQ3.1 pdays=999 but poutcome<>nonexistent | 4,110 |
| DQ3.2 poutcome=nonexistent but pdays<>999 | 0 |
| DQ3.3 month_num disagrees with macro | 0 |
| DQ3.4 job labels with a trailing dot | 10,422 |
| DQ4.1 mean duration in seconds | 258 |
| DQ4.1 calls over 30 minutes | 101 |
| DQ4.2 max euribor3m x1000 (percent units) | 5,045 |
| DQ4.3 emp_var_rate negative rows | 17,191 |
| DQ5.1 duplicate call_id | 0 |
| DQ5.2 duplicate calls (all source columns) | 12 |
| DQ6.1 mean duration, non-subscribers (s) | 221 |
| DQ6.1 mean duration, subscribers (s) | 553 |

## DQ7 - one query that scores the whole file

| column | count |
|---|---:|
| total_rows | 41,188 |
| bad_age | 5 |
| zero_duration | 4 |
| unknown_job | 330 |
| unknown_education | 1,731 |
| unknown_default | 8,597 |
| pdays_vs_poutcome | 4,110 |
| over_30_minutes | 101 |
