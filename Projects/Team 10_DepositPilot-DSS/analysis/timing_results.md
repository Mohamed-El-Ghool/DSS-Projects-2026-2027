# Lab 3 - Where did the time go (measured on this machine)

Python 3.10.12, 7 repeats per part, median reported.

Total measured for one full interaction: **0.145 s**

| part | subsystem | seconds | share of total |
|---|---|---:|---:|
| data.load | data | 0.0643 | 44.3% |
| data.sql_14_queries | data | 0.0517 | 35.6% |
| data.olap_4_ops | data | 0.0154 | 10.6% |
| dialog.filter | dialog | 0.0104 | 7.2% |
| model.sensitivity_curve | model | 0.0023 | 1.6% |
| network.serialize_payload | network | 0.0011 | 0.7% |
| model.four_criteria | model | 0.0000 | 0.0% |
| model.payoff_matrix | model | 0.0000 | 0.0% |
| **total** | | **0.1451** | **100%** |

## By subsystem (the four parts of lecture 3)

| subsystem | seconds | share |
|---|---:|---:|
| data | 0.1314 | 90.5% |
| dialog | 0.0104 | 7.2% |
| model | 0.0023 | 1.6% |
| network | 0.0011 | 0.7% |

## Amdahl ceiling for the largest part: `data.load`

p = 0.4434 of the total.

| make that part n times faster | best possible speed-up of the whole request |
|---|---:|
| n = 2 | 1.285x |
| n = 10 | 1.664x |
| n = 100 | 1.782x |
| n = 1000 | 1.795x |
| n = infinity | 1.796x |

Even an infinitely fast `data.load` leaves 55.7% of the wait untouched, so the whole request can never be faster than 1.80x by fixing that part alone.

## After the fix the ceiling points at: cache the data read

`st.cache_data` keeps the two tables in memory, so a later interaction no longer pays `data.load` again.

- before: 0.1451 s
- after:  0.0808 s
- measured speed-up: **1.80x**
- Amdahl predicted ceiling for this same change: **1.80x**

The measured gain lands on the predicted ceiling, which is the point of the law: once the cached part is free, the rest of the wait is the rest of the wait.
