
====================================================================================================
Q1: Requirement: "SELECT/WHERE"
====================================================================================================
 call_id  age         job   contact month  duration  attempts subscribed
   39075   43  management telephone   dec      2062         2        yes
   41165   54      admin.  cellular   nov      1868         2        yes
   34530   33      admin.  cellular   may      1723         1        yes
   38950   44      admin. telephone   nov      1628         2        yes
   37313   34  technician  cellular   aug      1416         2        yes
   40643   66     retired  cellular   sep      1394         2        yes
   39119   27  technician  cellular   dec      1370         3        yes
   28168   34 blue-collar telephone   apr      1353         2        yes
   30409   60  unemployed  cellular   apr      1260         2        yes
   39677   76     retired  cellular   may      1205         2        yes
-- 10 rows

====================================================================================================
Q2: Requirement: "JOIN"
====================================================================================================
month economic_state  euribor3m  emp_var_rate  calls  subscriptions  conversion_pct
  sep     favourable      0.835        -2.177    570          256.0           44.91
  dec     favourable      0.865        -2.846    182           89.0           48.90
  mar     favourable      1.163        -1.800    546          276.0           50.55
  oct     favourable      1.200        -2.439    718          315.0           43.87
  apr     favourable      1.361        -1.800   2632          539.0           20.48
  may        neutral      3.294        -0.165  13769          886.0            6.43
  nov        neutral      3.723        -0.419   4101          416.0           10.14
  jun        neutral      4.257         0.688   5318          559.0           10.51
  aug        neutral      4.301         0.747   6178          655.0           10.60
  jul   unfavourable      4.686         1.159   7174          649.0            9.05
-- 10 rows

====================================================================================================
Q3: Requirement: "aggregate functions"
====================================================================================================
 total_calls  distinct_jobs  total_subscriptions  conversion_pct  avg_duration_sec  min_duration_sec  max_duration_sec  avg_attempts  total_call_hours
       41188             12               4640.0           11.27             258.3                 0              4918          2.57            2955.1
-- 1 rows

====================================================================================================
Q4: Requirement: "GROUP BY and HAVING"
====================================================================================================
          job     job_class  calls  subscriptions  conversion_pct
      retired   non-working   1720          434.0           25.23
   unemployed   non-working   1014          144.0           14.20
       admin.  white-collar  10422         1352.0           12.97
   management  white-collar   2924          328.0           11.22
   technician  white-collar   6743          730.0           10.83
self-employed self-employed   1421          149.0           10.49
    housemaid   blue-collar   1060          106.0           10.00
 entrepreneur self-employed   1456          124.0            8.52
     services   blue-collar   3969          323.0            8.14
  blue-collar   blue-collar   9254          638.0            6.89
-- 10 rows

====================================================================================================
Q5: Business question: is the mobile channel really better than the landline?
====================================================================================================
  contact  calls  subscriptions  conversion_pct  avg_attempts  avg_duration_sec
 cellular  26144         3853.0           14.74          2.41             263.5
telephone  15044          787.0            5.23          2.85             249.2
-- 2 rows

====================================================================================================
Q6: Requirement: "roll-up"
====================================================================================================
quarter month  calls  conversion_pct  grouping_level
    ALL   ALL  41188           11.27               3
     Q1   ALL    546           50.55               1
     Q2   ALL  21719            9.13               1
     Q3   ALL  13922           11.21               1
     Q4   ALL   5001           16.40               1
     Q1   mar    546           50.55               0
     Q2   apr   2632           20.48               0
     Q2   jun   5318           10.51               0
     Q2   may  13769            6.43               0
     Q3   aug   6178           10.60               0
     Q3   jul   7174            9.05               0
     Q3   sep    570           44.91               0
     Q4   dec    182           48.90               0
     Q4   nov   4101           10.14               0
     Q4   oct    718           43.87               0
-- 15 rows

====================================================================================================
Q7: Requirement: "drill-down"
====================================================================================================
    job_class  calls  conversion_pct
  non-working   3609           23.64
 white-collar  20089           12.00
      unknown    330           11.21
self-employed   2877            9.49
  blue-collar  14283            7.47
-- 5 rows

====================================================================================================
Q7: Level 2 of 3: drill from job class into the individual jobs.
====================================================================================================
    job_class           job  calls  conversion_pct
  blue-collar     housemaid   1060           10.00
  blue-collar      services   3969            8.14
  blue-collar   blue-collar   9254            6.89
  non-working       student    875           31.43
  non-working       retired   1720           25.23
  non-working    unemployed   1014           14.20
self-employed self-employed   1421           10.49
self-employed  entrepreneur   1456            8.52
      unknown       unknown    330           11.21
 white-collar        admin.  10422           12.97
 white-collar    management   2924           11.22
 white-collar    technician   6743           10.83
-- 12 rows

====================================================================================================
Q7: Level 3 of 3: drill from job into education level.
====================================================================================================
  job_class     job           education  calls  conversion_pct
non-working retired             unknown     98           33.67
non-working retired            basic.4y    597           30.99
non-working retired professional.course    241           23.65
non-working retired   university.degree    285           23.16
non-working retired         high.school    276           22.46
non-working retired            basic.6y     75           13.33
non-working retired            basic.9y    145           13.10
non-working student professional.course     43           39.53
non-working student            basic.9y     99           35.35
non-working student             unknown    167           35.33
non-working student         high.school    357           31.93
non-working student   university.degree    170           20.59
-- 12 rows

====================================================================================================
Q8: Requirement: "slice"
====================================================================================================
    job_class  calls  conversion_pct  avg_attempts
  non-working   2522           29.98          2.18
      unknown    168           15.48          2.65
 white-collar  13665           15.05          2.46
self-employed   1748           12.47          2.38
  blue-collar   8041            9.90          2.39
-- 5 rows

====================================================================================================
Q9: Requirement: "dice"
====================================================================================================
month poutcome  calls  subscriptions  conversion_pct
  mar  success     81           64.0           79.01
  sep  success    148          115.0           77.70
  oct  success    136           96.0           70.59
-- 3 rows

====================================================================================================
Q10: Business question: response rate by contact channel x previous outcome.
====================================================================================================
  contact    poutcome  calls  conversion_pct  avg_attempts
 cellular     success   1270           65.20          1.80
 cellular     failure   3952           14.45          1.97
 cellular nonexistent  20922           11.73          2.52
telephone     success    103           64.08          1.96
telephone     failure    300           11.33          2.48
telephone nonexistent  14641            4.69          2.86
-- 6 rows

====================================================================================================
Q11: Business question: does calling the same customer more often help?
====================================================================================================
attempt_bucket  calls  conversion_pct
        1 call  17642           13.04
       2 calls  10570           11.46
       3 calls   5341           10.75
     4-5 calls   4250            8.68
      6+ calls   3385            5.49
-- 5 rows

====================================================================================================
Q12: A1 = everyone, A2 = past success + students + retired, A3 = cellular only
====================================================================================================
                           alternative  customers  conversion_pct  avg_attempts
                    A1 - call everyone      41188           11.27          2.57
A2 - past success + students + retired       3692           37.97          2.20
    A3 - cellular only, max 2 attempts      18436           16.10          1.36
-- 3 rows

ran 14 statement(s)
