#!/usr/bin/env python3
"""Turn raw Strava connector responses into every metric the plan needs.

Usage:
    python scripts/analyze_strava.py dump/ analysis.json [--today YYYY-MM-DD]

dump/ layout (save each connector response as-is, JSON):
    profile.json          get_athlete_profile
    zones.json            get_athlete_zones
    best_efforts.json     get_athlete_best_efforts (sports ["Run","TrailRun"])
    gear.json             get_gear (gear_types ["Shoe"])
    activities/*.json     every page of list_activities (use_preferred_units false = SI)
    performance/<id>.json get_activity_performance, optional, for runs (adds avg HR)
    streams/<id>.json     get_activity_streams, optional (time, heart_rate,
                          velocity_smooth, distance, grade_smooth, moving)
    strength/*.json       get_strength_workout_details, optional

Output: analysis.json with
    summary, weeks, load (fitness/fatigue/form, ACWR, monotony, strain),
    spikes (single-run spikes vs longest run in prior 30 days), intensity,
    efficiency, decoupling, performance (VDOT, predictions, paces),
    cross_training, triggers (fired data triggers with numbers), and
    page.load / page.performance / page.snapshot blocks ready for data.json.
Every value is tagged measured / derived / estimated in `method` fields.
"""
import json
import math
import statistics as st
import sys
from collections import defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

# ---------------------------------------------------------------- categories
CAT = {
    "Run": "run", "VirtualRun": "run", "TrailRun": "trail",
    "WeightTraining": "strength", "Workout": "strength", "Yoga": "mobility", "Pilates": "mobility",
    "Crossfit": "hiit", "HighIntensityIntervalTraining": "hiit",
    "Ride": "ride", "VirtualRide": "ride", "MountainBikeRide": "ride", "GravelRide": "ride", "EBikeRide": "ride",
    "Swim": "swim", "Rowing": "row", "VirtualRow": "row", "Elliptical": "other", "StairStepper": "other",
    "Walk": "walk", "Hike": "walk",
}
# fallback load per minute when Strava has no Relative Effort (rough, labelled estimated)
LOAD_PER_MIN = {"run": 0.9, "trail": 1.1, "strength": 0.5, "hiit": 1.0, "hyrox": 1.2, "ride": 0.7,
                "swim": 0.8, "row": 0.9, "walk": 0.25, "mobility": 0.2, "other": 0.5}
RUNS = {"run", "trail"}


def cat_of(a):
    name = (a.get("name") or "").lower()
    if "hyrox" in name:
        return "hyrox"
    if any(k in name for k in ("crossfit", "wod", "metcon")):
        return "hiit"
    return CAT.get(a.get("sport_type"), "other")


def load_json(p):
    try:
        return json.loads(Path(p).read_text(encoding="utf-8"))
    except Exception:
        return None


def monday(d):
    return d - timedelta(days=d.weekday())


def to_km(v, unit):
    if unit in (None, "m", "meters"):
        return v / 1000.0
    if unit in ("mi", "miles"):
        return v * 1.60934
    return v  # already km


def to_m(v, unit):
    return v * 0.3048 if unit in ("ft", "feet") else v


# ---------------------------------------------------------------- Daniels / Riegel
def vo2_cost(v):  # v in m/min
    return -4.60 + 0.182258 * v + 0.000104 * v * v


def pct_max(t):  # t in minutes
    return 0.8 + 0.1894393 * math.exp(-0.012778 * t) + 0.2989558 * math.exp(-0.1932605 * t)


def vdot(dist_m, sec):
    t = sec / 60.0
    return vo2_cost(dist_m / t) / pct_max(t)


def speed_for_vo2(vo2):  # inverse of vo2_cost, m/min
    a, b, c = 0.000104, 0.182258, -4.60 - vo2
    return (-b + math.sqrt(b * b - 4 * a * c)) / (2 * a)


def time_for_vdot(dist_m, vd):
    lo, hi = 60.0, 60 * 60 * 12.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if vdot(dist_m, mid) > vd:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def hms(sec):
    sec = int(round(sec))
    h, r = divmod(sec, 3600)
    m, s = divmod(r, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def pace(sec_per_km):
    m, s = divmod(int(round(sec_per_km)), 60)
    return f"{m}:{s:02d} /km"


EFFORT_M = {"FastestMile": 1609.34, "Fastest5k": 5000, "Fastest10k": 10000, "Fastest15k": 15000,
            "FastestHalfMarathon": 21097.5, "Fastest20k": 20000, "Fastest30k": 30000, "FastestMarathon": 42195}
TARGETS = [("5 km", 5000), ("10 km", 10000), ("21.1 km", 21097.5), ("42.2 km", 42195)]


# ---------------------------------------------------------------- main
def main():
    argv = sys.argv[1:]
    today = date.today()
    if "--today" in argv:
        i = argv.index("--today")
        today = date.fromisoformat(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    if len(argv) != 2:
        print(__doc__)
        sys.exit(2)
    dump, out = Path(argv[0]), Path(argv[1])

    profile = load_json(dump / "profile.json") or {}
    zones = load_json(dump / "zones.json") or {}
    efforts = load_json(dump / "best_efforts.json") or {}
    gear = load_json(dump / "gear.json") or {}

    # ---- activities (dedupe across pages)
    acts = {}
    for f in sorted((dump / "activities").glob("*.json")):
        page = load_json(f) or {}
        u = page.get("value_units") or {}
        for a in page.get("activities") or []:
            s = a.get("summary") or {}
            if not a.get("start_local"):
                continue
            d = datetime.fromisoformat(a["start_local"][:19])
            acts[str(a["id"])] = {
                "id": str(a["id"]), "name": a.get("name") or "", "sport": a.get("sport_type"),
                "cat": cat_of(a), "dt": d, "date": d.date(),
                "km": to_km(float(s.get("distance") or 0), u.get("distance")),
                "climb": to_m(float(s.get("elevation_gain") or 0), u.get("elevation_gain")),
                "moving": float(s.get("moving_time") or 0), "elapsed": float(s.get("elapsed_time") or 0),
                "re": s.get("relative_effort"), "gear": str(a.get("gear_id") or ""),
                "pace": s.get("avg_pace_display") or "",
            }
    A = sorted(acts.values(), key=lambda x: x["dt"])
    if not A:
        print("no activities found in dump/activities/")
        sys.exit(1)

    # ---- optional per-activity detail
    perf = {p.stem: load_json(p) for p in (dump / "performance").glob("*.json")} if (dump / "performance").exists() else {}
    streams = {p.stem: load_json(p) for p in (dump / "streams").glob("*.json")} if (dump / "streams").exists() else {}
    strength = []
    if (dump / "strength").exists():
        for p in (dump / "strength").glob("*.json"):
            strength += load_json(p) or []
    for a in A:
        p = perf.get(a["id"]) or {}
        a["hr"] = p.get("average_heartrate") if p.get("has_heartrate") else None
        a["rpe"] = p.get("perceived_exertion")

    # ---- load per activity
    for a in A:
        if a["re"]:
            a["load"], a["load_method"] = float(a["re"]), "strava_relative_effort"
        else:
            a["load"], a["load_method"] = a["moving"] / 60 * LOAD_PER_MIN.get(a["cat"], 0.5), "estimated_from_duration"

    first = min(monday(A[0]["date"]), monday(today) - timedelta(weeks=26))
    days = (today - first).days + 1
    daily = [0.0] * days
    for a in A:
        i = (a["date"] - first).days
        if 0 <= i < days:
            daily[i] += a["load"]

    # Banister-style fitness (42 d) / fatigue (7 d) exponentially weighted
    ctl = atl = 0.0
    series = []
    for i, l in enumerate(daily):
        ctl += (l - ctl) / 42.0
        atl += (l - atl) / 7.0
        series.append((first + timedelta(days=i), ctl, atl))
    last7 = daily[-7:]
    last28 = daily[-28:]
    acwr = (sum(last7) / (sum(last28) / 4)) if sum(last28) else None
    mono = (st.mean(last7) / st.pstdev(last7)) if st.pstdev(last7) > 0 else None
    strain = (sum(last7) * mono) if mono else None

    # ---- weeks
    W = defaultdict(lambda: {"run_km": 0.0, "trail_km": 0.0, "climb": 0.0, "runs": 0, "long": 0.0,
                             "hours": defaultdict(float), "load": 0.0, "sessions": defaultdict(int)})
    for a in A:
        w = W[monday(a["date"])]
        w["hours"][a["cat"]] += a["moving"] / 3600
        w["sessions"][a["cat"]] += 1
        w["load"] += a["load"]
        if a["cat"] in RUNS:
            w["run_km" if a["cat"] == "run" else "trail_km"] += a["km"]
            w["climb"] += a["climb"]
            w["runs"] += 1
            w["long"] = max(w["long"], a["km"])
    weeks = []
    d = monday(first)
    while d <= monday(today):
        w = W[d]
        weeks.append({"start": d.isoformat(), "km": round(w["run_km"] + w["trail_km"], 2), "trail_km": round(w["trail_km"], 2),
                      "climb": round(w["climb"]), "runs": w["runs"], "long": round(w["long"], 2),
                      "hours": {k: round(v, 2) for k, v in w["hours"].items()},
                      "sessions": dict(w["sessions"]), "load": round(w["load"])})
        d += timedelta(weeks=1)
    full = weeks[:-1] if weeks and monday(today) == date.fromisoformat(weeks[-1]["start"]) and today.weekday() < 6 else weeks
    km = [w["km"] for w in full]
    avg4 = st.mean(km[-4:]) if len(km) >= 4 else (st.mean(km) if km else 0)
    avg12 = st.mean(km[-12:]) if km else 0
    ramps = [(km[i] - km[i - 1]) / km[i - 1] * 100 for i in range(len(km) - 4, len(km)) if i > 0 and km[i - 1] > 0]
    ramp4 = st.mean(ramps) if ramps else None

    runs = [a for a in A if a["cat"] in RUNS and a["km"] > 0.5]

    # ---- single-session spikes (Frandsen et al., BJSM 2025)
    spikes = []
    for i, a in enumerate(runs):
        prior = [b["km"] for b in runs[:i] if 0 < (a["date"] - b["date"]).days <= 30]
        if not prior:
            continue
        ref = max(prior)
        pct = (a["km"] / ref - 1) * 100
        if pct > 10:
            spikes.append({"date": a["date"].isoformat(), "name": a["name"], "km": round(a["km"], 2), "ref_km": round(ref, 2),
                           "pct": round(pct), "band": "small" if pct <= 30 else "moderate" if pct <= 100 else "large"})
    recent_spikes = [s for s in spikes if (today - date.fromisoformat(s["date"])).days <= 56]

    # ---- gaps
    gaps = []
    for x, y in zip(runs, runs[1:]):
        g = (y["date"] - x["date"]).days
        if g >= 14 and (today - y["date"]).days <= 182:
            gaps.append({"from": x["date"].isoformat(), "to": y["date"].isoformat(), "days": g})

    # ---- heart-rate zones and intensity distribution
    hrz = zones.get("heart_rate_zones") or []
    bounds = [z.get("max") for z in hrz[:-1]]

    def zone_of(hr):
        for i, b in enumerate(bounds):
            if b is not None and hr <= b:
                return i
        return len(bounds)

    zone_time = [0.0] * 5
    used = set()
    for a in runs[-60:]:
        s = streams.get(a["id"])
        if s and s.get("heart_rate") and s.get("time"):
            t, h = s["time"], s["heart_rate"]
            mv = s.get("moving") or [True] * len(t)
            for j in range(1, len(t)):
                if mv[j] and h[j]:
                    zone_time[min(4, zone_of(h[j]))] += t[j] - t[j - 1]
            used.add("streams")
        elif a["hr"] and bounds:
            zone_time[min(4, zone_of(a["hr"]))] += a["moving"]
            used.add("avg_hr_per_run")
    tot = sum(zone_time)
    method = "none" if not used else used.pop() if len(used) == 1 else "streams_and_avg_hr"
    intensity = {"method": method, "shares": [round(z / tot * 100) for z in zone_time] if tot else None,
                 "zones_source": zones.get("heart_rate_zone_source"),
                 "low_pct": round((zone_time[0] + zone_time[1]) / tot * 100) if tot else None,
                 "high_pct": round((zone_time[3] + zone_time[4]) / tot * 100) if tot else None}

    # ---- aerobic decoupling (Friel): EF first half vs second half of steady runs >= 45 min
    decoupling = []
    for a in runs[-40:]:
        s = streams.get(a["id"])
        if not (s and s.get("heart_rate") and s.get("velocity_smooth") and a["moving"] >= 2700):
            continue
        pts = [(v, h, abs(g)) for v, h, g, m in zip(s["velocity_smooth"], s["heart_rate"],
               s.get("grade_smooth") or [0] * len(s["heart_rate"]), s.get("moving") or [True] * len(s["heart_rate"])) if m and v and h]
        if len(pts) < 10:
            continue
        half = len(pts) // 2
        ef = lambda xs: st.mean(p[0] for p in xs) / st.mean(p[1] for p in xs)
        e1, e2 = ef(pts[:half]), ef(pts[half:])
        decoupling.append({"date": a["date"].isoformat(), "name": a["name"], "km": round(a["km"], 1),
                           "pct": round((e1 - e2) / e1 * 100, 1), "hilly": st.mean(p[2] for p in pts) > 3})

    # ---- efficiency trend: speed per heartbeat on easy runs (needs avg HR)
    eff = None
    easy = [a for a in runs if a["hr"] and a["moving"] > 0 and bounds and a["hr"] <= bounds[1]]
    if len(easy) >= 8:
        third = len(easy) // 3
        efv = lambda xs: st.median((a["km"] * 1000 / (a["moving"] / 60)) / a["hr"] for a in xs)
        a0, a1 = efv(easy[:third]), efv(easy[-third:])
        p0 = st.median(a["moving"] / a["km"] for a in easy[:third])
        p1 = st.median(a["moving"] / a["km"] for a in easy[-third:])
        eff = {"method": "avg_hr_per_run", "change_pct": round((a1 / a0 - 1) * 100, 1),
               "easy_pace_from": pace(p0), "easy_pace_to": pace(p1), "pace_change_s": round(p1 - p0), "n": len(easy)}

    # ---- performance: VDOT and predictions
    perf_out = {"efforts": [], "vdot": None, "predictions": [], "paces": []}
    best = None
    for e in efforts.get("efforts") or []:
        m = EFFORT_M.get(e.get("best_effort_type"))
        if not m or e.get("unit") != "seconds":
            continue
        dt = date.fromisoformat(e["date"][:10])
        v = vdot(m, e["value"])
        perf_out["efforts"].append({"type": e["best_effort_type"], "time": hms(e["value"]), "date": dt.isoformat(),
                                    "vdot": round(v, 1), "recent": (today - dt).days <= 365})
        if (today - dt).days <= 365 and m >= 5000 and (best is None or v > best[0]):
            best = (v, m, e["value"], e["best_effort_type"], dt)
    if best:
        vd, m0, t0, typ, dt = best
        perf_out["vdot"] = {"value": round(vd, 1), "from": typ, "date": dt.isoformat(), "method": "Daniels & Gilbert equations"}
        for label, dm in TARGETS:
            tv = time_for_vdot(dm, vd)
            k = 1.06 if dm <= 21097.5 else 1.07
            tr = t0 * (dm / m0) ** k
            perf_out["predictions"].append({"label": label, "vdot": hms(tv), "riegel": hms(tr),
                                            "note": "Riegel underestimates the marathon for many recreational runners (Vickers & Vertosick 2016); treat the slower figure as realistic." if dm > 21097.5 else ""})
        fr = [("E", 0.59, 0.74), ("M", 0.79, 0.79), ("T", 0.88, 0.88), ("I", 0.98, 0.98), ("R", 1.05, 1.05)]
        for name, lo, hi in fr:
            s_lo = 1000 / speed_for_vo2(vd * lo) * 60
            s_hi = 1000 / speed_for_vo2(vd * hi) * 60
            perf_out["paces"].append({"zone": name, "pace": pace(s_hi) if lo == hi else f"{pace(s_hi)[:-4]}–{pace(s_lo)}"})

    # ---- cross-training
    cross = defaultdict(lambda: {"sessions": 0, "hours": 0.0, "last": None})
    for a in A:
        if a["cat"] in RUNS or (today - a["date"]).days > 84:
            continue
        c = cross[a["cat"]]
        c["sessions"] += 1
        c["hours"] += a["moving"] / 3600
        c["last"] = a["date"].isoformat()
    cross = {k: {**v, "hours": round(v["hours"], 1), "per_week": round(v["sessions"] / 12, 1)} for k, v in cross.items()}
    logged_sets = sum(len(w.get("exercise_sets") or []) for w in strength)

    # ---- shoes
    shoes = []
    for g in gear.get("gear") or []:
        if g.get("retired"):
            continue
        gid = str((g.get("gear_id") or {}).get("id") or g.get("id") or "")
        share = sum(1 for a in runs[-40:] if a["gear"] == gid) / max(1, len(runs[-40:]))
        shoes.append({"id": gid, "name": " ".join(x for x in (g.get("brand"), g.get("model_name")) if x) or g.get("name"),
                      "km": round((g.get("total_distance") or 0) / 1000, 1), "share_recent_runs": round(share * 100)})
    no_gear = sum(1 for a in runs[-30:] if not a["gear"])

    # ---- triggers
    weight = profile.get("weight")
    T = []
    lim = 450 if (weight or 0) >= 85 else 500
    for s in shoes:
        if s["km"] >= lim:
            T.append({"id": "T1", "priority": "high", "shoe": s["name"], "km": s["km"]})
    if ramp4 is not None and ramp4 > 10:
        T.append({"id": "T2", "priority": "high", "from_km": round(km[-5], 1) if len(km) >= 5 else None, "to_km": round(km[-1], 1), "ramp_pct": round(ramp4)})
    if len(km) >= 5:
        base = st.mean(km[-5:-1])
        if base and km[-1] > base * 1.3:
            T.append({"id": "T3", "priority": "high", "week": full[-1]["start"], "km": km[-1], "avg": round(base, 1)})
    longs = [w["long"] for w in full[-8:]]
    if len(longs) >= 4 and max(longs[-3:]) - min(longs[:3]) >= 3:
        T.append({"id": "T4", "priority": "medium", "from_km": min(longs[:3]), "to_km": max(longs[-3:])})
    trail_share = sum(1 for a in runs[-40:] if a["cat"] == "trail" or (a["km"] and a["climb"] / a["km"] > 25)) / max(1, len(runs[-40:]))
    if trail_share >= 0.25:
        T.append({"id": "T5", "priority": "medium", "share_pct": round(trail_share * 100), "climb_week": round(st.mean(w["climb"] for w in full[-8:]))})
    for g in gaps:
        T.append({"id": "T6", "priority": "high", **g})
    if eff and eff["pace_change_s"] <= -10:
        T.append({"id": "T7", "priority": "low", "seconds": -eff["pace_change_s"]})
    if intensity["high_pct"] is not None and intensity["high_pct"] + (intensity["shares"][2] if intensity["shares"] else 0) > 40:
        T.append({"id": "T8", "priority": "medium", "above_z2_pct": 100 - intensity["low_pct"]})
    res = [a["load"] for a in runs if a["load_method"] == "strava_relative_effort"]
    if res:
        med = st.median(res)
        for a in runs[-20:]:
            if a["load_method"] == "strava_relative_effort" and a["load"] >= 2 * med:
                T.append({"id": "T9", "priority": "low", "date": a["date"].isoformat(), "name": a["name"], "effort": a["load"], "median": med})
    if len(shoes) and runs[-40:] and max(s["share_recent_runs"] for s in shoes) >= 90 and avg4 >= 20:
        T.append({"id": "T10", "priority": "medium", "shoe": max(shoes, key=lambda s: s["share_recent_runs"])["name"]})
    if no_gear >= 10:
        T.append({"id": "T11", "priority": "low", "runs_without_gear": no_gear})
    if len(km) >= 12 and st.mean(km[-12:-4]) and avg4 < st.mean(km[-12:-4]) * 0.7:
        T.append({"id": "T13", "priority": "high", "from_km": round(st.mean(km[-12:-4]), 1), "to_km": round(avg4, 1)})
    if cross:
        T.append({"id": "T14", "priority": "high", "types": {k: v["sessions"] for k, v in cross.items() if k not in ("walk",)},
                  "logged_sets": logged_sets})
    if intensity["method"] == "none":
        T.append({"id": "T15", "priority": "medium", "note": "no heart-rate data available for runs"})
    for s in recent_spikes:
        T.append({"id": "T16", "priority": "high" if s["band"] != "small" else "medium", **s})
    if zones.get("heart_rate_zone_source") in ("MaxHeartRateFromAge", None) and hrz:
        T.append({"id": "T17", "priority": "low", "source": zones.get("heart_rate_zone_source")})

    # ---- page-ready blocks (labels/text are written by the model; numbers come from here)
    last16 = full[-16:]
    page_load = {
        "fitness": round(ctl), "fatigue": round(atl), "form": round(series[-2][1] - series[-2][2]) if len(series) > 1 else 0,
        "acwr": round(acwr, 2) if acwr else None, "monotony": round(mono, 1) if mono else None,
        "loadMethod": "strava_relative_effort" if all(a["load_method"] == "strava_relative_effort" for a in A[-30:]) else "mixed_or_estimated",
        "weeks": [{"start": w["start"], "hours": w["hours"]} for w in last16],
        "intensity": intensity["shares"], "intensityMethod": intensity["method"],
        "spikes": [{"date": s["date"], "name": s["name"], "km": s["km"], "refKm": s["ref_km"], "pct": s["pct"]} for s in recent_spikes[-6:]],
    }
    page_perf = {
        "vdot": perf_out["vdot"]["value"] if perf_out["vdot"] else None,
        "efforts": [{"label": e["type"], "time": e["time"], "date": e["date"]} for e in perf_out["efforts"]],
        "predictions": perf_out["predictions"], "paces": perf_out["paces"],
        "decoupling": decoupling[-6:],
        "efficiency": eff,
    }
    page_snap = {"takenAt": today.isoformat(),
                 "runs": [{"date": a["date"].isoformat(), "name": a["name"], "km": round(a["km"], 2), "climb": round(a["climb"]),
                           "pace": a["pace"], "gear": a["gear"]} for a in reversed(runs[-60:])],
                 "gear": [{"id": s["id"], "name": s["name"], "km": s["km"]} for s in shoes]}

    out_obj = {
        "generated": today.isoformat(),
        "athlete": {"weight_kg": weight, "units": profile.get("measurement_preference"), "focus": profile.get("current_focus")},
        "summary": {"weeks_analysed": len(full), "avg_km_4w": round(avg4, 1), "avg_km_12w": round(avg12, 1),
                    "ramp_4w_pct": round(ramp4, 1) if ramp4 is not None else None,
                    "runs_per_week_8w": round(st.mean(w["runs"] for w in full[-8:]), 1) if full else 0,
                    "longest_4w_km": round(max((a["km"] for a in runs if (today - a["date"]).days <= 28), default=0), 2),
                    "longest_30d_km": round(max((a["km"] for a in runs if (today - a["date"]).days <= 30), default=0), 2),
                    "climb_week_8w": round(st.mean(w["climb"] for w in full[-8:])) if full else 0,
                    "zero_run_weeks_12w": sum(1 for w in full[-12:] if w["runs"] == 0)},
        "weeks": full,
        "load": {"fitness_ctl": round(ctl, 1), "fatigue_atl": round(atl, 1), "acwr_7_28": round(acwr, 2) if acwr else None,
                 "monotony_7d": round(mono, 2) if mono else None, "strain_7d": round(strain) if strain else None,
                 "methods": sorted({a["load_method"] for a in A}),
                 "note": "ACWR is shown as context only; it is not a validated injury predictor (Impellizzeri et al. 2020, 2021)."},
        "spikes": spikes[-20:], "gaps": gaps, "intensity": intensity, "efficiency": eff, "decoupling": decoupling,
        "performance": perf_out, "cross_training": cross, "shoes": shoes, "triggers": T,
        "page": {"load": page_load, "performance": page_perf, "snapshot": page_snap},
    }
    out.write_text(json.dumps(out_obj, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    print(f"ok: {out} · {len(A)} activities · {len(runs)} runs · {len(T)} triggers fired: "
          + ", ".join(sorted({t['id'] for t in T})))


if __name__ == "__main__":
    main()
