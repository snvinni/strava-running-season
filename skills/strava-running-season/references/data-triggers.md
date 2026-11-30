# Data triggers: round-2 questions

After computing the metrics in strava-data.md, check every trigger. Each one that fires is a candidate question. Rank by the priority column, ask the top 2–4, and turn the rest into findings on the page.

Quote the number in the question. Offer concrete options. Write in the user's language.

| # | Trigger (metric) | Priority | Question | Options | What the answer changes |
|---|---|---|---|---|---|
| T1 | A shoe in use ≥ 500 km (≥ 450 km if body weight ≥ 85 kg) | high | "Your {shoe} is at {km} km. Want options for a replacement?" | Yes, same use / Yes, and a separate race shoe / Not now | `shoes.buy` section, rotation, `retireWeek` |
| T2 | Weekly volume up > 10% per week on average over the last 4 weeks | high | "You went from {a} to {b} km a week in a month. Do you want to go longer, or get better at what you run now?" | Longer races / Faster at current distances / Hold here | goal, plan shape |
| T3 | Any single week > 30% above the previous 4-week average | high | "Week of {date} was {km} km, well above your usual {avg}. Planned, or a one-off?" | Planned / One-off (event, trip) / Not sure | baseline for the plan; injury-risk finding |
| T4 | Longest run in 8 weeks grows ≥ 3 km | medium | "Your long run went from {a} to {b} km. Are you aiming at a half or a full marathon?" | Half / Full / Neither | race suggestion |
| T5 | ≥ 25% of runs have > 25 m D+/km, or TrailRun activities present | medium | "A lot of your running climbs ({m} m a week). Want a trail block or a trail race?" | Yes / Only as strength / No | trail block, trail shoe |
| T6 | Gap of ≥ 14 days without runs in the last 26 weeks | high | "No runs between {d1} and {d2}. Injury, travel or rest?" | Injury / Travel or life / Planned rest | health section, comeback block |
| T7 | Easy runs (Z1–Z2 or slowest third) getting faster at the same heart rate by ≥ 10 s/km over 8 weeks | low | "Your easy pace improved by {s} s/km at the same heart rate. Want a 5 or 10 km test to recalibrate zones?" | Yes, 5 km / Yes, 10 km / No | test week in the plan |
| T8 | > 40% of moving time above Z3 in the last 4 weeks (needs HR) | medium | "Most of your runs are hard: {pct}% of time above Z3. Open to slowing the easy days down?" | Yes / Prefer to keep it / Explain why | plan intensity, finding |
| T9 | One activity has relative effort ≥ 2× the user's median, or is named like a race | low | "Was {name} on {date} a race?" | Yes / No | race history, best efforts |
| T10 | Only one shoe logged for ≥ 90% of runs and total volume ≥ 20 km/week | medium | "Every run is in the {shoe}. Want a rotation (easy / quality / long)?" | Yes / Keep one shoe | rotation |
| T11 | No gear logged on runs | low | "Your runs have no shoe attached in Strava. Which shoes do you run in, and roughly how many km each?" | free text | rotation with `baseKm` from the user |
| T12 | Runs concentrated on 1–2 days with ≥ 4 days between | low | "Your runs bunch on {days}. Could one move mid-week?" | Yes / No | week structure |
| T13 | Weekly volume dropped > 30% in the last 4 weeks vs the 8 before | high | "Volume dropped from {a} to {b} km a week recently. What happened?" | Injury or pain / Busy / On purpose | comeback, health |

## Rules

- Health-related triggers (T3, T6, T13 with "injury") always outrank shoes and goals.
- Never ask more than one question about the same thing. If T2 and T4 both fire, ask T2 and mention the long run inside it.
- A trigger that cannot be computed (no HR, no gear) is skipped silently, except T11.
- Every fired trigger that was not asked becomes a finding (title + one sentence with the number).
