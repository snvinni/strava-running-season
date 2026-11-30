---
name: strava-running-season
description: Builds an evidence-based personal running-season web page from the user's full Strava history (Strava MCP connector, Strava subscription) crossed with the health data they share, after an interview and data-driven follow-up questions. Covers road, trail, Hyrox and running with strength or CrossFit. Use when a runner asks for a training plan, season overview, race preparation, shoe rotation or a running report from Strava.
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
- [ ] 2. Pull all Strava data, run analyze_strava.py
- [ ] 3. Interview, round 1 (goals and constraints)
- [ ] 4. Data-driven questions, research the sport, design the plan (Strava × health)
- [ ] 5. Write data.json
- [ ] 6. Build, lint, visual check
- [ ] 7. Deliver
```

### 1. Check Strava access

Call the Strava connector's `eligibility` (or `get_athlete_profile`). If the Strava tools are missing, stop and explain: connect Strava in the app's connector settings, and note Strava's MCP needs an active Strava subscription. You cannot connect it for them. Do not continue on invented data.

### 2. Pull the data and run the analysis

Read `references/strava-data.md`. Fetch **everything**, not only runs: 26 weeks of all activities (every page), average HR for recent runs (`get_activity_performance`), streams for recent long runs, strength-set details, zones, best efforts, gear and profile. Save each raw response into a dump folder, then:

```bash
python scripts/analyze_strava.py dump/ analysis.json
```

`analysis.json` holds every number you will quote: weekly volume by sport, fitness/fatigue/form, monotony, single-run spikes, time in zones, decoupling, efficiency trend, VDOT predictions and paces, cross-training, shoes, and the data triggers that fired. Do not recompute these by eye.

### 3. Interview, round 1

Read `references/interview.md`. Ask at most 4 questions per round with the question tool when available (multiple choice, the user can always type). Skip any question the data or the conversation already answers. The first question is always the goal:

- a race on the calendar
- wants to plan a race (help choose)
- keep running about X km a week
- keep doing what they already do, just track it
- coming back from an injury or a break

Then: race details, days available, **other training they do and whether they log it (strength, CrossFit, Hyrox, cycling…)**, and health they want to share (injuries, exams, conditions, medication that affects training). Accept exam PDFs or photos.

### 4. Analyse, then interview round 2

Run the triggers in `references/data-triggers.md` against the computed metrics. Each trigger that fires becomes a question that quotes the number, for example "Your daily trainer is at 540 km. Want options for a replacement?" Ask the 2–4 most important ones. Their answers decide which page sections exist.

Then design the plan:

1. Pick the playbook in `references/sports/` (road, trail, hyrox, hybrid-strength, general-health). If the sport, distance or condition is not covered, **research it first** with `references/research.md` (position stands, systematic reviews, recognised coaches) and cite what you used.
2. Apply `references/training.md` with the evidence in `references/training-science.md`: start from the real 4-week average, follow the single-run spike rule, keep ~80% easy, fit strength and CrossFit/Hyrox around the key runs (`extra` per week).
3. **Cross health with training** using the "Health × training" table in `references/health-and-safety.md`: blood pressure, iron, hematocrit, medication and injuries change intensity, progression and follow-up dates, not just the health cards.
4. Use the athlete's own data to set paces (VDOT paces from `analysis.json`) and to judge readiness (decoupling < 5% on long runs, efficiency trend).
5. Plan the shoe rotation with `references/shoes.md`. If the user wants shoe options with prices, search the web and date the prices.

### 5. Write data.json

Follow `references/data-schema.md` exactly; `assets/example.json` is a complete example. Sections appear only when their data exists:

Load and performance sections come from `analysis.json` → `page` whenever there is data; the plan, health and shoe sections depend on the goal:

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
- `references/training-science.md`: the evidence behind every rule, with citations
- `references/research.md`: how to research a sport or condition not covered
- `references/sports/`: playbooks (road, trail, hyrox, hybrid-strength, general-health)
- `references/shoes.md`: rotation roles, wear limits, buying criteria
- `references/health-and-safety.md`: what to show, what never to say, red flags
- `references/wording.md`: voice, sentence patterns, glossary, translation
- `references/data-schema.md`: every field of data.json and its labels
- `references/design-system.md`: the visual system, for reference only
- `references/publishing.md`: artifact capabilities, file delivery, privacy
- `assets/template.html`, `assets/example.json`, `assets/example.html`
- `scripts/analyze_strava.py`, `scripts/build_page.py`, `scripts/lint_tokens.py`, `scripts/screenshot.py`
