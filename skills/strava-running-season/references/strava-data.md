# Strava data: calls, units, metrics

The Strava MCP is read-only and scoped to the connected athlete. Tool names below are the connector's; in some clients they carry a prefix (for example `mcp__Strava__list_activities`).

## Calls

| Need | Tool | Arguments |
|---|---|---|
| Access check | `eligibility` | none |
| Units, weight, name | `get_athlete_profile` | none |
| Runs | `list_activities` | `range_start` = 26 weeks ago (`YYYY-MM-DDT00:00:00`), `first: 100`, `use_preferred_units: true`; follow `has_next_page` with `after: end_cursor` |
| Shoes | `get_gear` | `gear_types: ["Shoe"]` |
| HR zones | `get_athlete_zones` | none |
| Best efforts | `get_athlete_best_efforts` | none |
| One run in depth | `get_activity_performance`, `get_activity_streams` | activity id; only when a question needs it |

Use `search_activities` instead of paging when the question is narrow (one race, one shoe).

## Units

- `value_units` in the response names the unit of every number. With `use_preferred_units: true` distances come in km or mi. Compute with the number, quote with the `_display` string.
- `get_gear.total_distance` is in metres. Divide by 1000.
- If the athlete is imperial, write the page in miles and change `labels.km` to "mi"; keep shoe limits in km internally and convert for display (600–800 km ≈ 375–500 mi).
- Count as runs: `Run`, `TrailRun`, `VirtualRun`. Walks and hikes are context, not volume.

## Save everything, then run the analysis script

Save each raw response to a dump folder (layout in the header of `scripts/analyze_strava.py`), then:

```bash
python scripts/analyze_strava.py dump/ analysis.json
```

It computes all metrics below plus load, single-run spikes, intensity distribution, decoupling, efficiency trend, VDOT predictions and paces, cross-training and the fired triggers. Its `page` block gives `load`, `performance` and `snapshot` ready for data.json; you add the text.

To get the most out of Strava:

| Data | How to fetch | Used for |
|---|---|---|
| All activities (not only runs) | `list_activities`, 26 weeks, all pages, `use_preferred_units: false` | load, cross-training, consistency |
| Average HR per run | `get_activity_performance` for the last ~30–40 runs (it also gives perceived exertion when logged) | intensity distribution, efficiency trend |
| Streams | `get_activity_streams` with `resolution: 200` for the 6–10 most recent long or steady runs (≥ 45 min): time, heart_rate, velocity_smooth, distance, grade_smooth, moving | decoupling, precise time in zones |
| Strength sets | `get_strength_workout_details`, batched for recent WeightTraining/Workout ids | what the gym sessions contain (heavy legs?) |
| Zones | `get_athlete_zones` (check `heart_rate_zone_source`) | zones, trigger T17 |
| Best efforts | `get_athlete_best_efforts` for Run and TrailRun, all-time and current year | VDOT, predictions |
| Gear | `get_gear` | rotation, T1/T10/T11 |
| Profile | `get_athlete_profile` | units, weight (shoe wear, health context), training focus |

`list_activities` has no average HR, so intensity needs performance or streams. Do not skip it when the user has an HR device.

## Metrics to compute (in code, not by eye)

Write a short script; do not estimate in prose.

- **Weekly volume**: sum of run km per Monday-start week. Report last-4-week average and last-12-week range.
- **Ramp**: mean week-over-week change over the last 4 weeks (%).
- **Long run**: longest run per week; trend over 8 weeks.
- **Climbing**: m D+ per week and m per km per run.
- **Consistency**: runs per week, weeks with 0 runs, gaps ≥ 14 days.
- **Intensity** (needs HR): share of moving time per zone, from streams if needed; otherwise approximate with average HR per run.
- **Easy-pace drift**: pace of the slowest third of runs, first 4 weeks vs last 4 weeks.
- **Shoes**: km per shoe from `get_gear`; runs per shoe in the window from `gear_id`.
- **Snapshot for the page**: the last ~60 runs as `{date, name, km, climb, pace, gear}` and gear as `{id, name, km}` (see data-schema.md).

## Honesty

- Say "from Strava" for measured values and "estimated" for your projections (race times, shoe km at race day, zones derived from age).
- If Strava lacks something (no HR, no gear, short history), say so in a finding instead of filling the gap.
