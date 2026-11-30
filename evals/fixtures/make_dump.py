#!/usr/bin/env python3
"""Generate a fictional Strava dump (connector response shapes) for tests.

    python evals/fixtures/make_dump.py out_dir/ [--today 2026-11-30]

Athlete "Alex": ~20 km/week of running with a rising long run, two strength
sessions and an occasional CrossFit class each week, one 2.5-week gap, a
daily trainer near 520 km, HR on every run, streams for the long runs.
"""
import json
import math
import random
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

random.seed(11)
out = Path(sys.argv[1])
today = date.fromisoformat(sys.argv[sys.argv.index("--today") + 1]) if "--today" in sys.argv else date(2026, 11, 30)
for sub in ("activities", "performance", "streams", "strength"):
    (out / sub).mkdir(parents=True, exist_ok=True)

acts, aid = [], 30000000000
start = today - timedelta(weeks=26)
d = start - timedelta(days=start.weekday())
wk = 0
while d < today:
    gap = date(2026, 7, 13) <= d < date(2026, 7, 30)
    plan = [] if gap else [(1, "Run", "Easy run"), (3, "Run", "Tempo run"), (6, "Run", "Long run"),
                           (0, "WeightTraining", "Strength"), (4, "WeightTraining", "Strength")]
    if not gap and wk % 2 == 0:
        plan.append((2, "Crossfit", "CrossFit class"))
    if not gap and wk % 6 == 5:
        plan[2] = (6, "TrailRun", "Trail long run")
    for off, sport, name in plan:
        day = d + timedelta(days=off)
        if day >= today or random.random() < 0.08:
            continue
        aid += 1
        hour = 7 if sport != "Run" or off != 6 else 8
        dt = datetime(day.year, day.month, day.day, hour, 0, 0)
        if sport in ("Run", "TrailRun"):
            if name == "Long run" or sport == "TrailRun":
                km = 7.5 + wk * 0.17 + random.random()
                if wk == 22:
                    km *= 1.35  # a single-session spike
            elif name == "Tempo run":
                km = 5.5 + random.random() * 1.5
            else:
                km = 4.5 + random.random() * 1.5
            pace_s = (372 - wk * 0.6 + random.random() * 15) * (1.25 if sport == "TrailRun" else 1)
            mv = km * pace_s
            climb = (35 + random.random() * 50) * km / 6 if sport == "Run" else 32 * km
            hr = (152 if name == "Tempo run" else 141) - wk * 0.25 + random.random() * 6
            re = mv / 60 * (1.25 if name == "Tempo run" else 0.85) + random.random() * 6
            s = {"distance": round(km * 1000, 1), "moving_time": round(mv), "elapsed_time": round(mv * 1.05),
                 "elevation_gain": round(climb, 1), "avg_speed": 1000 / pace_s, "relative_effort": round(re)}
            gear = "s3" if sport == "TrailRun" else ("s2" if name == "Tempo run" else "s1")
            json.dump({"sport_type": sport, "has_heartrate": True, "has_device_watts": False,
                       "average_heartrate": round(hr, 1), "max_heartrate": round(hr + 22), "laps": []},
                      open(out / "performance" / f"{aid}.json", "w"))
            if name in ("Long run",) or sport == "TrailRun":
                n = 60
                t = [round(mv * i / (n - 1)) for i in range(n)]
                drift = 0.03 + max(0, 0.06 - wk * 0.002)
                json.dump({"time": t, "heart_rate": [round(hr * (1 + drift * i / n) + random.gauss(0, 2)) for i in range(n)],
                           "velocity_smooth": [round(1000 / pace_s + random.gauss(0, .08), 2) for _ in range(n)],
                           "distance": [round(km * 1000 * i / (n - 1)) for i in range(n)],
                           "grade_smooth": [round(random.gauss(0, 2 if sport == "Run" else 8), 1) for _ in range(n)],
                           "moving": [True] * n}, open(out / "streams" / f"{aid}.json", "w"))
        else:
            mv = (50 if sport == "WeightTraining" else 55) * 60
            s = {"distance": 0, "moving_time": mv, "elapsed_time": mv, "elevation_gain": 0, "avg_speed": 0,
                 "relative_effort": round(18 + random.random() * 14) if sport == "WeightTraining" else round(55 + random.random() * 20)}
            gear = None
        acts.append({"id": str(aid), "name": name, "sport_type": sport, "start_local": dt.isoformat(), "gear_id": gear, "summary": s})
    d += timedelta(weeks=1)
    wk += 1

acts.sort(key=lambda a: a["start_local"], reverse=True)
units = {"distance": "meters", "elevation_gain": "meters", "moving_time": "seconds", "elapsed_time": "seconds", "avg_speed": "meters/second"}
for i in range(0, len(acts), 100):
    json.dump({"activities": acts[i:i + 100], "has_next_page": i + 100 < len(acts), "value_units": units},
              open(out / "activities" / f"page{i // 100 + 1}.json", "w"))
strength_ids = [a["id"] for a in acts if a["sport_type"] == "WeightTraining"][:4]
json.dump([{"activity_id": x, "exercise_sets": [{"exercise": "Back squat", "muscle_groups": ["Quadriceps"], "weight": {"value": "60.0 kg"}, "reps": {"value": "5"}}]} for x in strength_ids],
          open(out / "strength" / "recent.json", "w"))
json.dump({"id": 1, "first_name": "Alex", "measurement_preference": "Metric", "gender": "Man", "weight": 78.0, "current_focus": None},
          open(out / "profile.json", "w"))
json.dump({"heart_rate_zones": [{"min": 0, "max": 124}, {"min": 125, "max": 145}, {"min": 146, "max": 162}, {"min": 163, "max": 177}, {"min": 178}],
           "heart_rate_zone_source": "MaxHeartRateFromAge"}, open(out / "zones.json", "w"))
json.dump({"sports": ["Run"], "efforts": [
    {"sport": "Run", "best_effort_type": "Fastest5k", "value": 1505, "unit": "seconds", "year": 2026, "date": "2026-10-11"},
    {"sport": "Run", "best_effort_type": "Fastest10k", "value": 3190, "unit": "seconds", "year": 2026, "date": "2026-09-20"},
    {"sport": "Run", "best_effort_type": "FastestMile", "value": 440, "unit": "seconds", "year": 2026, "date": "2026-10-11"}]},
    open(out / "best_efforts.json", "w"))
json.dump({"gear": [{"gear_id": {"id": "s1", "gear_type": "Shoe"}, "retired": False, "total_distance": 520000, "brand": "Brooks", "model_name": "Ghost 16"},
                    {"gear_id": {"id": "s2", "gear_type": "Shoe"}, "retired": False, "total_distance": 180000, "brand": "Saucony", "model_name": "Endorphin Speed 4"},
                    {"gear_id": {"id": "s3", "gear_type": "Shoe"}, "retired": False, "total_distance": 60000, "brand": "Hoka", "model_name": "Speedgoat 6"}]},
          open(out / "gear.json", "w"))
print(f"ok: {len(acts)} fictional activities in {out}")
