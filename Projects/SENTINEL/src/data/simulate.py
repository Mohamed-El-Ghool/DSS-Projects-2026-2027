"""SIMULATED demo data. NOT real emergency records.

Used so the whole pipeline (ETL, ML, decision engine, API, UI) runs and is testable without network access.
Everything produced here carries Source='SIMULATED' in the warehouse and a banner in the UI.
Area codes are 'SIM-xx' on purpose so they can never be mistaken for real ZIP codes.
Borough centroids are real; the sub-zone offsets, populations and demand rates are invented.
Deterministic for a given seed.
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
from pandas.tseries.holiday import USFederalHolidayCalendar

from src.config import DATA_RAW, DEMO_SEED

BORO_CENTROID = {"Manhattan": (40.7831, -73.9712), "Bronx": (40.8448, -73.8648), "Brooklyn": (40.6782, -73.9442),
                 "Queens": (40.7282, -73.7949), "Staten Island": (40.5795, -74.1502)}
# (code, name, borough, population, sqkm, base daily rate per 1000 residents, annual trend)
ZONES = [
    ("SIM-01", "Manhattan North", "Manhattan", 820_000, 33, 2.9, 0.00),
    ("SIM-02", "Manhattan South", "Manhattan", 790_000, 26, 2.6, -0.02),
    ("SIM-03", "Bronx West", "Bronx", 700_000, 30, 3.4, 0.08),
    ("SIM-04", "Bronx East", "Bronx", 690_000, 40, 3.1, 0.12),
    ("SIM-05", "Brooklyn North", "Brooklyn", 1_050_000, 45, 2.9, 0.03),
    ("SIM-06", "Brooklyn South", "Brooklyn", 1_200_000, 70, 2.5, 0.00),
    ("SIM-07", "Queens West", "Queens", 1_000_000, 55, 2.4, 0.05),
    ("SIM-08", "Queens East", "Queens", 1_150_000, 120, 2.0, 0.10),
    ("SIM-09", "Staten Island", "Staten Island", 490_000, 150, 2.1, 0.02),
    ("SIM-10", "Brooklyn Central", "Brooklyn", 580_000, 25, 3.0, 0.04),
    ("SIM-11", "Queens Central", "Queens", 560_000, 35, 2.3, 0.06),
    ("SIM-12", "Bronx South", "Bronx", 450_000, 20, 3.6, 0.05),
]
CALL_TYPES = {"CARDIAC": 0.12, "BREATHING": 0.15, "INJURY": 0.22, "SICK": 0.28, "UNCONSCIOUS": 0.08, "OTHER": 0.15}
HOUR_PROFILE = np.array([.6, .5, .45, .4, .4, .45, .6, .8, 1.0, 1.1, 1.15, 1.2, 1.2, 1.2, 1.2, 1.25, 1.3, 1.35, 1.3, 1.2, 1.1, 1.0, .85, .7])
HOUR_PROFILE = HOUR_PROFILE / HOUR_PROFILE.sum()
DOW = np.array([1.00, 1.01, 1.0, 1.02, 1.06, 1.05, 0.96])  # Mon..Sun


def simulate(start: str = "2022-01-01", end: str = "2023-12-31", seed: int = DEMO_SEED) -> dict:
    rng = np.random.default_rng(seed)
    days = pd.date_range(start, end, freq="D")
    n = len(days)
    doy = days.dayofyear.values
    tmax = 16 - 13 * np.cos(2 * np.pi * (doy - 15) / 365) + rng.normal(0, 4, n)
    tmin = tmax - rng.uniform(5, 10, n)
    rain = rng.random(n) < 0.28
    prcp = np.where(rain, rng.gamma(1.4, 6, n), 0.0)
    snow = np.where((tmax < 1) & rain, prcp * 0.8, 0.0)
    weather = pd.DataFrame({"date": days.strftime("%Y-%m-%d"), "tmax_c": tmax.round(1), "tmin_c": tmin.round(1),
                            "prcp_mm": prcp.round(1), "snow_mm": snow.round(1)})
    # citywide shocks: shared daily factor creates realistic low/normal/high days (drives states of nature)
    city_shock = rng.normal(0, 0.07, n)
    heat = np.clip(tmax - 29, 0, None) * 0.012
    cold = np.clip(-3 - tmax, 0, None) * 0.004
    storm = np.where(snow > 5, -0.05, 0.0)
    ar = np.zeros(n)
    for i in range(1, n):
        ar[i] = 0.4 * ar[i - 1] + city_shock[i]
    day_factor = 1 + ar + heat + cold + storm
    holidays = USFederalHolidayCalendar().holidays(start, end)
    hol = days.isin(holidays).astype(float) * -0.04
    areas_rows, hourly_parts, daily_parts = [], [], []
    for k, (code, name, boro, pop, sqkm, rate, trend) in enumerate(ZONES):
        lat0, lon0 = BORO_CENTROID[boro]
        areas_rows.append((code, name, boro, pop, sqkm, round(lat0 + rng.normal(0, 0.025), 5), round(lon0 + rng.normal(0, 0.03), 5)))
        base = pop / 1000 * rate / 6.0          # daily mean
        t = np.arange(n) / 365
        area_noise = rng.normal(0, 0.05, n)
        sens = 0.6 + 0.8 * (k % 4) / 3          # area-specific volatility
        lam_day = base * (1 + trend * t) * DOW[days.dayofweek.values] * (1 + (day_factor - 1) * sens + hol + area_noise)
        lam_day = np.clip(lam_day, 1, None)
        daily_total = rng.poisson(lam_day)
        # distribute across hours
        hourly = np.array([rng.multinomial(c, HOUR_PROFILE) for c in daily_total])
        high_p = 0.18 + 0.02 * (k % 3)
        high = rng.binomial(hourly, high_p)
        resp = 420 + 18 * (rate - 2.5) * 10 + rng.normal(0, 25, hourly.shape) + hourly * 0.8
        hh = pd.DataFrame({"hour_ts": np.repeat(days.strftime("%Y-%m-%d"), 24) + " " +
                           np.tile([f"{h:02d}:00:00" for h in range(24)], n),
                           "area_code": code, "borough": boro, "incident_count": hourly.ravel(),
                           "high_severity_count": high.ravel(), "avg_response_seconds": resp.ravel().round(1)})
        hh.loc[hh["incident_count"] == 0, "avg_response_seconds"] = np.nan
        hourly_parts.append(hh)
        # daily x incident type x severity
        probs = np.array(list(CALL_TYPES.values()))
        type_counts = np.array([rng.multinomial(c, probs) for c in daily_total])
        for ti, (ctype, _) in enumerate(CALL_TYPES.items()):
            cnt = type_counts[:, ti]
            hi = rng.binomial(cnt, high_p + (0.15 if ctype in ("CARDIAC", "UNCONSCIOUS") else 0.0))
            for grp, c in (("HIGH", hi), ("STANDARD", cnt - hi)):
                daily_parts.append(pd.DataFrame({"date": days.strftime("%Y-%m-%d"), "area_code": code, "borough": boro,
                                                 "incident_type": ctype, "severity_group": grp, "incident_count": c,
                                                 "avg_response_seconds": (resp.mean(axis=1) + (30 if grp == "STANDARD" else -40)).round(1)}))
    hourly_df = pd.concat(hourly_parts, ignore_index=True)
    daily_df = pd.concat(daily_parts, ignore_index=True)
    daily_df = daily_df[daily_df["incident_count"] > 0]
    areas = pd.DataFrame(areas_rows, columns=["area_code", "area_name", "borough", "population", "area_sqkm", "lat", "lon"])
    DATA_RAW.mkdir(parents=True, exist_ok=True)
    hourly_df.to_csv(DATA_RAW / "hourly_demand.csv", index=False)
    daily_df.to_csv(DATA_RAW / "daily_incident_type.csv", index=False)
    weather.to_csv(DATA_RAW / "weather_daily.csv", index=False)
    areas.to_csv(DATA_RAW / "areas.csv", index=False)
    info = {"source": "SIMULATED (src/data/simulate.py)", "kind": "SIMULATED", "seed": seed, "period": [start, end],
            "note": "Not real emergency records. Replace with real data via scripts/acquire_*."}
    (DATA_RAW / "source_info.json").write_text(json.dumps(info, indent=2))
    return {"hourly": len(hourly_df), "daily": len(daily_df), "areas": len(areas), "weather": len(weather)}


if __name__ == "__main__":
    print(simulate())
