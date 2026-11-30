# Strava running season

An Agent Skill that turns your Strava history into a personal running-season page: a short interview, questions prompted by your own data, a week-by-week plan, a shoe rotation and the health information you choose to share, all in one consistent design.

![Season page, cover and findings](docs/preview-cover.png)

## What it does

1. **Checks your Strava connection.** It reads your Strava data through the Strava connector, which needs an active Strava subscription.
2. **Reads your whole Strava history, not just runs.** That means strength, CrossFit, Hyrox and rides, plus heart rate, streams, best efforts, zones and shoes. `analyze_strava.py` turns it into training load (fitness, fatigue, form, monotony), single-run spikes, time in zones, aerobic decoupling, an efficiency trend, VDOT race predictions and training paces.
3. **Asks what Strava cannot show**: your goal (a race, a target volume, just keep going, or a comeback), race details, available days, the other training you do and whether you log it, and anything about your health.
4. **Asks about what it noticed**, quoting the numbers. For example: "Your daily trainer is at 540 km. Want options for a replacement?" or "You went from 14 to 21 km a week in a month. Longer races, or faster at your current distance?"
5. **Plans from the evidence.** Per-sport playbooks (road, trail, Hyrox, running plus strength or CrossFit, comeback) rest on current research: single-run spikes and injury (BJSM 2025), intensity distribution, strength for running economy, concurrent training, load monitoring and prediction models. For anything not covered, the skill researches position stands and systematic reviews first. Your health data changes the plan itself; blood pressure, iron and medication adjust intensity and follow-ups.
6. **Builds the page in your language**: overview, races with countdowns, plan against actual, training load across every activity, performance (predictions, paces, decoupling), a week-by-week plan with other training with the shoe for every session, health cards and trends, and shoe wear projected to race day.

On claude.ai the page is published as an artifact that refreshes from Strava when you open it. In other agents you get a single HTML file that works offline.

| Training load across every activity | Phone |
|---|---|
| ![Load](docs/preview-load.png) | ![Phone](docs/preview-phone.png) |

*Screenshots use a fictional athlete.*

## Requirements

- Claude with skills enabled (claude.ai, the Claude app or Claude Code).
- The **Strava** connector, connected to an account with a Strava subscription.
- Python 3 to build the page. Playwright is optional and is only used for screenshot QA.

## Install

**Claude Code (plugin marketplace)**

```
/plugin marketplace add <your-github-user>/strava-running-season
/plugin install strava-running-season@strava-running-season
```

**claude.ai / Claude app**

Zip the `skills/strava-running-season` folder and upload it in Claude's skill settings.

**Other agents that support Agent Skills**

Copy `skills/strava-running-season` into your agent's skills folder (for example `~/.claude/skills/`).

Then ask, in any language: *"Build my running season from Strava"* or *"monta minha temporada de corrida com meus dados do Strava"*.

## How it keeps the look consistent

The model never writes HTML or CSS. It writes a `data.json` and runs:

```bash
python scripts/analyze_strava.py dump/ analysis.json  # every metric from the raw Strava responses
python scripts/build_page.py data.json season.html   # validates the data, progression and spike rule
python scripts/lint_tokens.py season.html            # fails if the stylesheet or tokens drifted
python scripts/screenshot.py season.html shots/      # optional visual QA, desktop/phone × light/dark
```

The template (`assets/template.html`) holds the whole design system as tokens: paper, ink, red, olive and amber; Anton, IBM Plex Mono and Inter; and one spacing, radius, motion and layer scale. It also handles light and dark mode, phone layout and live Strava refresh. Every section appears only when there is data for it.

## Repository layout

```
skills/strava-running-season/
  SKILL.md              workflow (under 500 lines; details live in references/)
  references/           interview, data triggers, Strava metrics, training rules,
                        training science (with citations), research method,
                        sports/ playbooks, shoes, health and safety, wording,
                        data schema, design, publishing
  assets/               template.html, example.json (fictional), example.html
  scripts/              analyze_strava.py, build_page.py, lint_tokens.py, screenshot.py
evals/                  test cases, fictional personas, fixtures (make_dump.py builds a fictional Strava dump)
.claude-plugin/         plugin and marketplace manifests
```

## Safety

The page is supporting analysis, not medical advice. The skill shows only the health information you share, compares values with the lab's own reference ranges, never diagnoses or changes medication, and stops to point you to a doctor on red-flag symptoms. Your page is private until you share it, and it may contain health data, so check before you share it.

## Testing

`evals/evals.json` lists behaviour cases: a half marathon with a worn shoe in Portuguese, a steady runner with no goal in English, a comeback from injury in Spanish, shared blood tests, a missing Strava connection and a red-flag symptom. Each case has pass/fail expectations. The static checks at the end of that file should pass before every release.
