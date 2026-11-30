---
name: strava-running-season
description: Builds a personal running-season web page from the user's Strava data (Strava MCP connector, Strava subscription), after asking about goals, races and health, and asking follow-ups prompted by the data such as shoe mileage or rising volume. Use when a runner asks for a training plan, season overview, race preparation, shoe rotation or a running report from Strava.
---

# Strava running season

Produce one self-contained HTML page that reads like an analyst's season report for one runner: what their Strava history shows, what they want, and a week-by-week path to it. The look is fixed; the content is personal.

The user writes in their language; the page is written in that language too. These instructions are in English only so they can be shared.

## Non-negotiables

1. **Never write page HTML or CSS.** Fill `data.json` and build it with `scripts/build_page.py` into `assets/template.html`. All personalisation is data. The template already handles every section, both themes, phone layout and live Strava refresh.
2. **Every number says where it came from**: Strava (measured), the user (told), or you (estimated). Estimates are labelled as estimates in the page text.
3. **Ask before you plan, and ask from the data.** Generic questions only for what Strava cannot show (goals, races, constraints). Everything else comes from the data first.
4. **No diagnosis, no prescription.** Health content is what the user shared, read against reference ranges, with "talk to your doctor" where it matters. See `references/health-and-safety.md`.
5. **Write like an analyst**, not a coach or a brand: short declarative sentences, the number first, no hype, no exclamation marks. See `references/wording.md`.

## Workflow

Copy this checklist into your task list and tick it as you go:

```
- [ ] 1. Check Strava access
- [ ] 2. Pull the data
- [ ] 3. Interview, round 1 (goals and constraints)
- [ ] 4. Analyse, then interview round 2 (data-driven questions)
- [ ] 5. Write data.json
- [ ] 6. Build, lint, visual check
- [ ] 7. Deliver
```

### 1. Check Strava access

Call the Strava connector's `eligibility` (or `get_athlete_profile`). If the Strava tools are missing, stop and explain: connect Strava in the app's connector settings, and note Strava's MCP needs an active Strava subscription. You cannot connect it for them. Do not continue on invented data.

### 2. Pull the data

Read `references/strava-data.md` for the calls, the unit handling and what to compute. In short: 16–26 weeks of `list_activities` (paginate), `get_gear` for shoes, `get_athlete_zones`, `get_athlete_best_efforts`, and profile for units and weight. Compute weekly volume, long-run trend, climbing, consistency, pace drift in easy runs and shoe mileage before asking anything.

### 3. Interview, round 1

Read `references/interview.md`. Ask at most 4 questions per round with the question tool when available (multiple choice, the user can always type). Skip any question the data or the conversation already answers. The first question is always the goal:

- a race on the calendar
- wants to plan a race (help choose)
- keep running about X km a week
- keep doing what they already do, just track it
- coming back from an injury or a break

Then: race details, days available, strength training, and health they want to share (injuries, exams, conditions, medication that affects training). Accept exam PDFs or photos.

### 4. Analyse, then interview round 2

Run the triggers in `references/data-triggers.md` against the computed metrics. Each trigger that fires becomes a question that quotes the number, for example "Your daily trainer is at 540 km. Want options for a replacement?" Ask the 2–4 most important ones. Their answers decide which page sections exist.

Then design the plan with `references/training.md` and the shoe rotation with `references/shoes.md`. If the user wants shoe options with prices, search the web and date the prices.

### 5. Write data.json

Follow `references/data-schema.md` exactly; `assets/example.json` is a complete example. Sections appear only when their data exists:

| Goal | Races | Plan | Shoes | Health |
|---|---|---|---|---|
| Race on the calendar | yes | to race day, then recovery | yes | if shared |
| Keep X km/week | optional | 8–12 weeks to reach and hold X | yes | if shared |
| Keep doing what I do | optional | omit; page tracks trends | yes | if shared |
| Comeback | optional | return-to-run block first | yes | yes |

Translate every label in `labels` into the user's language (see the schema for the full list) and set `meta.lang`.

### 6. Build, lint, visual check

```bash
python scripts/build_page.py data.json season.html   # validates, then injects the data
python scripts/lint_tokens.py season.html            # fails if the design drifted
python scripts/screenshot.py season.html shots/      # optional; needs Playwright
```

Fix every validation error in the data, never in the template. If screenshots run, look at them only for defects (overflow, overlap, clipping, unreadable contrast, empty chart) and fix those; do not restyle. Read `references/design-system.md` only if a defect seems to need a template change, and explain it to the user instead of editing.

### 7. Deliver

Read `references/publishing.md`. On claude.ai, publish as an artifact that declares the Strava connector so the page refreshes itself; elsewhere hand over the HTML file (it renders the snapshot without the connector). End with a two-line summary in the user's language: the main finding and the next step in the plan. Offer to save `data.json` so the next update starts from it.

## Updating an existing page

When the user reports a run, a race result, an injury or new exams: re-pull Strava, update `data.json` (results go into the race's `points`, injuries into health and the plan), rebuild, republish to the same artifact. Shift plan dates rather than squeezing weeks after a break.

## Files

- `references/interview.md`: round-1 questions, skip rules, how to ask
- `references/data-triggers.md`: metric thresholds and the question each one asks
- `references/strava-data.md`: tool calls, units, metric formulas
- `references/training.md`: phases, progression limits, sessions, zones
- `references/shoes.md`: rotation roles, wear limits, buying criteria
- `references/health-and-safety.md`: what to show, what never to say, red flags
- `references/wording.md`: voice, sentence patterns, glossary, translation
- `references/data-schema.md`: every field of data.json and its labels
- `references/design-system.md`: the visual system, for reference only
- `references/publishing.md`: artifact capabilities, file delivery, privacy
- `assets/template.html`, `assets/example.json`, `assets/example.html`
- `scripts/build_page.py`, `scripts/lint_tokens.py`, `scripts/screenshot.py`
