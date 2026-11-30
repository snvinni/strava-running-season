#!/usr/bin/env python3
"""Build the season page: validate data.json, inject it into assets/template.html.

Usage:
    python scripts/build_page.py data.json out.html

Exit code 0 = page written. Exit code 1 = validation errors (printed, nothing written).
The template is never edited per user; all personalisation lives in data.json.
"""
import json
import re
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE.parent / "assets" / "template.html"
PLACEHOLDER = "/*__SEASON_DATA__*/null"
COLORS = {"ink", "red", "olive", "amber", "mute"}
TONES_FINDING = {"", "ok", "warn", "alert"}
TONES_WEEK = {"", "easy", "recovery", "taper", "test", "peak", "race"}
TONES_RACE = {"", "confirmed", "tbd", "done", "dnf"}
FLAGS = {"", "ok", "warn", "alert"}
ISO = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def is_date(s):
    if not isinstance(s, str) or not ISO.match(s):
        return False
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def validate(d):
    e = []
    need = lambda cond, msg: cond or e.append(msg)

    meta = d.get("meta") or {}
    need(isinstance(meta.get("lang"), str) and meta["lang"], "meta.lang is required (BCP-47, e.g. 'pt-BR')")
    need(meta.get("title"), "meta.title is required")
    cover = d.get("cover") or {}
    need(cover.get("title"), "cover.title is required")
    need((d.get("volume") or {}).get("title"), "volume.title is required")

    for i, f in enumerate(d.get("findings") or []):
        need(f.get("title") and f.get("text"), f"findings[{i}] needs title and text")
        need(f.get("tone", "") in TONES_FINDING, f"findings[{i}].tone must be one of {sorted(TONES_FINDING)}")
    if len(d.get("findings") or []) > 6:
        e.append("findings: keep 3–6 findings")

    shoes = d.get("shoes") or {}
    keys = set()
    for i, s in enumerate(shoes.get("rotation") or []):
        need(s.get("key") and s.get("name"), f"shoes.rotation[{i}] needs key and name")
        need(s.get("color", "mute") in COLORS, f"shoes.rotation[{i}].color must be one of {sorted(COLORS)}")
        keys.add(s.get("key"))
    if len(keys) > 5:
        e.append("shoes.rotation: at most 5 shoes (one colour each)")
    ra = shoes.get("replaceAt")
    if ra is not None:
        need(isinstance(ra, list) and len(ra) == 2 and ra[0] < ra[1], "shoes.replaceAt must be [low, high] km")

    for i, r in enumerate(d.get("races") or []):
        need(r.get("name"), f"races[{i}].name is required")
        need(is_date(r.get("date")), f"races[{i}].date must be YYYY-MM-DD")
        need(r.get("distance"), f"races[{i}].distance is required")
        need(r.get("statusTone", "") in TONES_RACE, f"races[{i}].statusTone must be one of {sorted(TONES_RACE)}")
        if r.get("shoe"):
            need(r["shoe"] in keys, f"races[{i}].shoe '{r['shoe']}' is not a shoes.rotation key")

    p = d.get("plan")
    if p:
        weeks = p.get("weeks") or []
        need(is_date(p.get("start")), "plan.start must be YYYY-MM-DD (a Monday)")
        if is_date(p.get("start")):
            need(date.fromisoformat(p["start"]).weekday() == 0, "plan.start must be a Monday")
        need(len(weeks) > 0, "plan.weeks must not be empty")
        n = len(weeks)
        covered = []
        for i, ph in enumerate(p.get("phases") or []):
            need(ph.get("name") and isinstance(ph.get("from"), int) and isinstance(ph.get("to"), int),
                 f"plan.phases[{i}] needs name, from, to (1-based week numbers)")
            if isinstance(ph.get("from"), int) and isinstance(ph.get("to"), int):
                covered += list(range(ph["from"], ph["to"] + 1))
        if p.get("phases"):
            need(sorted(covered) == list(range(1, n + 1)), "plan.phases must cover every week exactly once")
        prev = None
        for i, w in enumerate(weeks):
            tag = f"plan.weeks[{i}] (week {i+1})"
            need(isinstance(w.get("km"), (int, float)) and w["km"] > 0, f"{tag}.km must be a positive number")
            need(w.get("long") and w.get("quality"), f"{tag} needs long and quality text")
            lk, qk = w.get("longKm", 0) or 0, w.get("qualityKm", 0) or 0
            if isinstance(w.get("km"), (int, float)):
                need(lk + qk <= w["km"] + 0.01, f"{tag}: longKm + qualityKm exceeds km")
            need(w.get("tone", "") in TONES_WEEK, f"{tag}.tone must be one of {sorted(TONES_WEEK)}")
            for slot, k in (w.get("shoes") or {}).items():
                need(slot in ("easy", "quality", "long"), f"{tag}.shoes slot '{slot}' must be easy, quality or long")
                need(k in keys, f"{tag}.shoes.{slot} '{k}' is not a shoes.rotation key")
            if prev and w.get("tone", "") not in ("race", "test") and prev.get("tone", "") not in ("easy", "recovery", "taper"):
                if isinstance(w.get("km"), (int, float)) and w["km"] > prev["km"] * 1.2 + 2:
                    e.append(f"{tag}: volume jumps more than ~20% from the previous week ({prev['km']} → {w['km']})")
            prev = w
        # single-session spike rule (Frandsen et al. 2025): long run vs longest of the prior 4 weeks
        for i, w in enumerate(weeks):
            if i == 0 or w.get("tone") in ("race", "test"):
                continue
            prior = [x.get("longKm", 0) or 0 for x in weeks[max(0, i - 4):i] if x.get("tone") != "race"]
            ref = max(prior) if prior else 0
            lk = w.get("longKm", 0) or 0
            if ref and lk > max(ref * 1.10, ref + 1.5) + 0.01:
                e.append(f"plan.weeks[{i}] (week {i+1}): long run {lk} km exceeds the longest of the prior 4 weeks "
                         f"({ref} km) by more than 10% / 1.5 km")

    cats = {"run", "trail", "strength", "hiit", "hyrox", "ride", "swim", "row", "walk", "mobility", "other"}
    ld = d.get("load")
    if ld:
        need(ld.get("title"), "load.title is required")
        it = ld.get("intensity")
        if it is not None:
            need(isinstance(it, list) and len(it) == 5 and 95 <= sum(it) <= 105, "load.intensity must be 5 percentages (Z1–Z5) summing to ~100")
        for i, w in enumerate(ld.get("weeks") or []):
            need(is_date(w.get("start")), f"load.weeks[{i}].start must be YYYY-MM-DD")
            for k in (w.get("hours") or {}):
                need(k in cats, f"load.weeks[{i}].hours key '{k}' must be one of {sorted(cats)}")
    pf = d.get("performance")
    if pf:
        need(pf.get("title"), "performance.title is required")
        for i, p in enumerate(pf.get("predictions") or []):
            need(p.get("label") and p.get("vdot") and p.get("riegel"), f"performance.predictions[{i}] needs label, vdot, riegel")

    h = d.get("health") or {}
    for i, c in enumerate(h.get("cards") or []):
        for j, r in enumerate(c.get("rows") or []):
            need(r.get("flag", "") in FLAGS, f"health.cards[{i}].rows[{j}].flag must be one of {sorted(FLAGS)}")
    for i, t in enumerate(h.get("trends") or []):
        need(t.get("label") and t.get("points"), f"health.trends[{i}] needs label and points")
        for pt in t.get("points") or []:
            need(isinstance(pt, list) and len(pt) == 2 and isinstance(pt[1], (int, float)),
                 f"health.trends[{i}].points must be [label, number] pairs")
    if (h.get("cards") or h.get("trends")):
        need(h.get("disclaimer"), "health.disclaimer is required when health cards or trends are shown")

    snap = d.get("snapshot") or {}
    if snap:
        need(is_date(snap.get("takenAt")), "snapshot.takenAt must be YYYY-MM-DD")
        for i, r in enumerate(snap.get("runs") or []):
            need(is_date(r.get("date")) and isinstance(r.get("km"), (int, float)), f"snapshot.runs[{i}] needs date and km")

    for i, s in enumerate(d.get("sources") or []):
        if s.get("url"):
            need(str(s["url"]).startswith("https://"), f"sources[{i}].url must start with https://")

    # markup never belongs in data
    def scan(o, path="$"):
        if isinstance(o, str):
            if re.search(r"<\s*/?\s*[a-zA-Z]", o):
                e.append(f"{path}: contains HTML markup; data must be plain text")
        elif isinstance(o, dict):
            for k, v in o.items():
                scan(v, f"{path}.{k}")
        elif isinstance(o, list):
            for i, v in enumerate(o):
                scan(v, f"{path}[{i}]")
    scan(d)
    return e


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    data_path, out_path = Path(sys.argv[1]), Path(sys.argv[2])
    d = json.loads(data_path.read_text(encoding="utf-8"))
    errors = validate(d)
    if errors:
        print("data.json has problems:")
        for x in errors:
            print("  -", x)
        sys.exit(1)
    tpl = TEMPLATE.read_text(encoding="utf-8")
    if PLACEHOLDER not in tpl:
        print("template.html is missing the data placeholder; restore it from the skill")
        sys.exit(1)
    blob = json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    html = tpl.replace(PLACEHOLDER, blob)
    html = re.sub(r"<title>.*?</title>", "<title>" + re.sub(r"[<>&]", "", d["meta"]["title"]) + "</title>", html, count=1)
    html = html.replace('<html lang="en">', f'<html lang="{re.sub(r"[^A-Za-z-]", "", d["meta"]["lang"])}">', 1)
    out_path.write_text(html, encoding="utf-8")
    print(f"ok: {out_path} ({len(html)//1024} KB)")


if __name__ == "__main__":
    main()
