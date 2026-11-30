# Training plan rules

Read `training-science.md` for the evidence behind these rules and the playbook for the goal in `sports/` (road, trail, hyrox, hybrid-strength, general-health). For anything not covered, follow `research.md` first.

The plan is a list of weeks in data.json. The template draws it; these rules decide what goes in it. They are general endurance-training practice for recreational runners, not medical advice.

## Start point

- Week 1 volume = the athlete's real last-4-week average (from Strava), not what they say they "usually" run. If the last 4 weeks are far below the 12-week average because of a break, start at the 4-week number.
- Week 1 starts on the next Monday (`plan.start`). After an injury, start only when they can walk, hop and run without pain; shift the dates rather than compress the plan.

## Progression

- **Single-run rule:** no long run more than 10% (or 1.5 km) longer than the longest of the previous 4 weeks (Frandsen et al. 2025; build_page.py rejects it).
- Raise weekly km by about 5–10%; never more than 20% (build_page.py rejects larger jumps).
- Count cross-training: a CrossFit or Hyrox class is a hard day; heavy legs are not the day before the long run. Write other sessions in each week's `extra`.
- An easy week every 3rd or 4th week at ~70–80% of the previous week (`tone: "easy"`).
- Long run ≈ 30–40% of the week early on, ≤ 50% for low-volume runners near the peak. Grow it ~1 km per week.
- Peak long run: half marathon 18–20 km; marathon 30–32 km; trail race ≈ 70–80% of race distance or race-duration minus 1 h, with ≥ 75% of race D+ in a week.
- Taper: 1–2 weeks for 10 km to half, 2–3 for marathon; volume down 20–40% per week, keep some intensity.
- After a race: 1 recovery week (`tone: "recovery"`) per ~10 km raced, at least one.

## Phases (rename to the user's goal and language)

| Phase | Purpose | Quality session examples |
|---|---|---|
| Base | aerobic volume, habit | strides, short fartlek 6–8×1 min Z4 |
| Build | threshold | 3×8–12 min Z3, 5×1 km Z4 |
| Specific | race pace (RP) | 2×15 min RP, 8 km continuous RP |
| Trail block | climbing, descending | 6–8×1–3 min hill, controlled descents |
| Taper | freshness | short RP blocks, strides |
| Recovery | rest | easy jogging only |

For "keep X km/week": a build to X over ≥ 4 weeks, then a repeating 4-week block (3 at X, 1 easy). For "keep doing what I do": no plan.

## Week structure

- 3 runs: one easy, one quality, one long. 4+ runs: add easy runs, never a second quality session before 30 km/week.
- 80/20: about 80% of time in Z1–Z2.
- Strength 1–2×/week, 30–40 min; not the day before the long run.
- A test week (10 km or 5 km hard) before the specific phase sets race pace (`tone: "test"`).

## Zones

Prefer zones from `get_athlete_zones`. If the user has a lab or stress-test max HR, use it and say so. Else estimate (for example 208 − 0.7 × age) and label as estimated. Typical split of max HR: Z1 < 65%, Z2 65–76%, Z3 76–84%, Z4 84–92%, Z5 > 92%.

## Per-week fields

`km` total, `long` text + `longKm`, `quality` text + `qualityKm` (its total distance), `climb` m D+ target (trail only), `tone`, `note` (short tag), `shoes` per slot. Easy km = km − longKm − qualityKm; the template uses this to project shoe wear.

## Race-day notes (put in the race's `points`)

Pacing (start in Z2, walk steep climbs on trail), fuelling (half: 30–60 g carbs/h from ~30–40 min, with water; ≥ 2.5 h: ~60 g/h plus sodium, practised in long runs), nothing new on race day, estimated time labelled as an estimate.
