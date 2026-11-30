# data.json schema

One JSON object. All text is plain text (no HTML). Dates are `YYYY-MM-DD`. `assets/example.json` is a complete, valid example. `scripts/build_page.py` validates everything below and prints what to fix.

## Top level

| Key | Required | Drives |
|---|---|---|
| `meta` | yes | language, tab title, nav brand |
| `labels` | yes unless `meta.lang` is English | every fixed UI string |
| `cover` | yes | red cover band |
| `findingsHead`, `findings`, `asked` | recommended | "Reading" section |
| `racesHead`, `races` | if any race | countdown bibs, timeline, race cards, chart flags |
| `volume` | yes | night chart heading |
| `load` | yes when analysis ran | load KPIs, hours by activity, intensity, spikes |
| `performance` | if best efforts exist | predictions, best efforts, paces, decoupling |
| `plan` | if the goal has a plan | phases, week tables, structure, zones, chart ridge |
| `health` | if the user shared any | cards, trends, follow-up, alerts |
| `shoes` | if any shoe data | rotation cards, session table, buying, break-in, gear |
| `snapshot` | yes | Strava runs and gear at build time (page works offline) |
| `live` | yes | `{"enabled": true, "rangeStart": "YYYY-MM-DD"}` to refresh from Strava on claude.ai; `false` elsewhere |
| `sources` | yes | footer: `[{text, url?}]`, urls must be https |

## meta

```json
{"lang": "pt-BR", "title": "Temporada 2027 · Ana", "brand": "Temporada 2027"}
```

## cover

`eyebrow`, `title`, `lead`. Without a plan, also `focus` (big text in the 4th KPI, e.g. "20 km") and `focusLabel` ("weekly target").

## findings / asked

- `findingsHead`: `{eyebrow, title}`
- `findings`: 3–6 × `{tone: ""|"ok"|"warn"|"alert", title, text}`
- `asked`: `[{q, a}]` the interview answers the page was built on

## races

`racesHead: {eyebrow, title}` and a list of:

```json
{"name": "Meia da Cidade", "short": "Meia", "date": "2027-05-16", "distance": "21,1 km",
 "kind": "Asfalto", "status": "Em avaliação", "statusTone": "tbd",
 "note": "Objetivo: completar", "shoe": "new", "points": ["…", "…"]}
```

`statusTone`: `confirmed` (red chip), `tbd` (amber, hollow pin), `done` (olive), `dnf` (amber). `shoe` must be a rotation key. Past races stay, with the result in `points`.

## volume

`{eyebrow, title, lead}`. The chart range is computed: from up to 26 weeks before today to two weeks after the last race.

## plan

```json
{"eyebrow": "Plano //", "title": "Semana a semana", "lead": "…",
 "start": "2026-11-30",
 "phases": [{"name": "Base", "from": 1, "to": 8}],
 "weeks": [{"km": 15, "long": "7 km", "longKm": 7, "quality": "6 km + 4 acelerações", "qualityKm": 6,
            "tone": "", "note": "", "climb": 0, "extra": "2× musculação · nada pesado de pernas 48 h antes do longão",
            "shoes": {"easy": "daily", "quality": "speed", "long": "daily"}}],
 "structureTitle": "Estrutura da semana",
 "structure": [{"day": "Terça", "text": "…"}],
 "rule": "Treino perdido não é compensado; semana perdida é repetida.",
 "zones": {"title": "Zonas de FC", "source": "…", "items": [{"zone": "Z2", "range": "130–152", "text": "…", "highlight": true}]}}
```

- `start` is a Monday. Week n starts `start + 7(n−1)` days.
- `phases` cover every week once, in order.
- `tone`: `""`, `easy`, `recovery`, `taper` (olive ridge, olive tag), `test`, `peak` (amber tag), `race` (red tag, bold row).
- `longKm + qualityKm ≤ km`. The rest is easy km.
- `extra`: other training that week (strength, CrossFit, Hyrox, cycling), shown as its own column.
- Long run ≤ max(110%, +1.5 km) of the longest long run in the prior 4 weeks, except race and test weeks.
- Week-to-week growth > 20% is rejected unless the week is a race or test or follows an easy week.

## load

Numbers come from `analysis.json` → `page.load`; you add the text.

```json
{"eyebrow": "Carga //", "title": "…", "lead": "…",
 "fitness": 29, "fatigue": 26, "form": -1, "monotony": 0.8,
 "weeks": [{"start": "2026-11-23", "hours": {"run": 2.3, "strength": 0.8, "hiit": 0.9}}],
 "intensity": [0, 53, 47, 0, 0],
 "spikes": [{"date": "2026-11-08", "name": "Longão", "km": 16.5, "refKm": 11.3, "pct": 46}],
 "hoursTitle": "…", "hoursNote": "…", "intensityTitle": "…", "intensityNote": "…",
 "spikesTitle": "…", "spikesNote": "…", "notes": ["…"]}
```

Hour categories: `run`, `trail`, `strength`, `hiit`, `hyrox`, `ride`, `swim`, `row`, `walk`, `mobility`, `other`. `intensity` is Z1–Z5 % (omit if no HR). Say in `intensityNote` how it was measured (`intensity.method` in analysis.json).

## performance

```json
{"eyebrow": "Desempenho //", "title": "…", "lead": "…", "vdot": 38.2,
 "predictions": [{"label": "21,1 km", "vdot": "1:55:27", "riegel": "1:55:23"}],
 "efforts": [{"label": "5 km", "time": "25:05", "date": "2026-10-11"}],
 "paces": [{"zone": "E", "pace": "6:04–7:15 /km", "text": "rodagens e longões"}],
 "decoupling": [{"date": "2026-11-29", "name": "Longão", "km": 12.3, "pct": 3.3, "hilly": false}],
 "predictionsTitle": "…", "predictionsNote": "…", "effortsTitle": "…", "pacesTitle": "…", "pacesNote": "…",
 "decouplingTitle": "…", "decouplingNote": "…", "notes": ["…"]}
```

Translate effort labels (`Fastest5k` → "5 km"). For the marathon, explain in `predictionsNote` that Riegel is optimistic (training-science.md §6).

## health

```json
{"eyebrow": "Saúde //", "title": "…", "lead": "…",
 "cards": [{"date": "15/10/2026", "title": "Sangue", "verdict": "…",
            "rows": [{"label": "Ferritina", "value": "28 ng/mL", "flag": "warn", "flagText": "baixa"}]}],
 "trendsTitle": "Tendências", "trendsNote": "…",
 "trends": [{"label": "Ferritina", "unit": "ng/mL", "lo": 30, "hi": 400, "points": [["02/25", 61], ["10/26", 28]]}],
 "followupTitle": "…", "followup": [{"when": "Fev", "text": "…"}],
 "alerts": {"title": "…", "text": "…", "box": "…"},
 "disclaimer": "…"}
```

`flag`: `""`, `ok`, `warn`, `alert`. `disclaimer` is required when cards or trends exist.

## shoes

```json
{"eyebrow": "Tênis //", "title": "Rodízio da temporada", "lead": "…", "note": "…",
 "baseDate": "2026-11-28", "replaceAt": [600, 800],
 "rotation": [{"key": "daily", "name": "Diário", "fullName": "Daily trainer", "stravaId": "12345678",
               "baseKm": 410, "extraKm": 0, "color": "ink", "role": "Fácil", "use": "…",
               "retireWeek": 20, "note": "…"}],
 "rulesTitle": "Qual tênis em cada treino",
 "buy": {"eyebrow": "Compra //", "title": "…", "text": "…", "options": [{"name": "…", "price": "R$ 999,99", "text": "…"}], "note": "…"},
 "breakin": {"eyebrow": "Amaciamento //", "title": "…", "steps": [{"when": "Sem 9", "text": "…"}], "note": "…"},
 "gearTitle": "No Strava agora", "gearNote": "…", "runsTitle": "Últimas corridas"}
```

- `key`: short id used in weeks and races. `color`: `ink`, `red`, `olive`, `amber`, `mute`, each used once.
- `stravaId` links live km; omit for a shoe to buy (`baseKm` 0 → shows "to buy").
- `extraKm`: known km not yet in Strava.

## snapshot

```json
{"takenAt": "2026-11-30",
 "runs": [{"date": "2026-11-27", "name": "Corrida", "km": 7.1, "climb": 42, "pace": "6:05 /km", "gear": "23456789"}],
 "gear": [{"id": "23456789", "name": "Tênis de treino", "km": 180.4}]}
```

## labels

Merged over English defaults. Translate every key for non-English pages:

```json
{"nav": {"overview": "", "races": "", "volume": "", "load": "", "performance": "", "plan": "", "health": "", "shoes": ""},
 "load": {"fitness": "", "fatigue": "", "form": "", "monotony": "", "acwr": "", "hoursUnit": "h", "cats": {"run": "", "trail": "", "strength": "", "hiit": "", "hyrox": "", "ride": "", "swim": "", "row": "", "walk": "", "mobility": "", "other": ""}, "spike": "{km} km · +{pct}% over {ref} km"},
 "perf": {"race": "", "vdot": "", "riegel": "", "effort": "", "time": "", "date": "", "zone": "", "decoupling": "{pct}% drift"},
 "kWeek": "this week · actual / plan", "kAvg": "", "kLong": "", "kPhase": "", "kPhaseStart": "", "kPhaseEnd": "", "kNoPlan": "", "week": "Week",
 "days": "", "day": "", "today": "", "tomorrow": "", "inDays": "in {n} days", "done": "",
 "legendReal": "", "legendPlan": "", "legendEasy": "", "km": "km", "kmWeek": "km/wk",
 "cols": {"week": "", "start": "", "total": "", "long": "", "quality": "", "extra": "", "shoes": "", "climb": "", "done": ""},
 "slots": {"easy": "", "quality": "", "long": ""},
 "slotsFull": {"phase": "", "easy": "", "quality": "", "long": ""},
 "inProgress": "",
 "shoeNow": "", "shoeAt": "Strava on {d}", "shoeToBuy": "", "shoeAtRace": "At {r} · {d}", "shoeRetire": "Retire · wk {w}",
 "gearWarn": "", "gearEmpty": "", "runsEmpty": "",
 "status": {"connecting": "", "updating": "", "retry": "", "live": "Strava live · {t}", "snapshot": "Strava snapshot · {t}", "offline": "",
            "refresh": "", "tryAgain": "", "approve": "", "approval": "", "notConnected": "", "selection": "", "reauth": "",
            "notInManifest": "", "policy": "", "toolError": "", "noResponse": ""}}
```

Keep the `{n}`, `{d}`, `{r}`, `{w}`, `{t}`, `{km}`, `{pct}`, `{ref}` placeholders. `slots` are short (≤ 5 characters) because they sit beside each shoe in the week table.
