# Design system (reference only)

The template implements this. Read it to understand the page or to explain a defect; do not change the template per user. `scripts/lint_tokens.py` fails any page whose stylesheet differs from the template.

## Idea

A season report. A red cover band with race countdown "bibs", a black data band for the weekly volume chart, and paper pages for plan, health and shoes. Data first; decoration comes only from type, rules and the race-bib motif.

## Colour tokens

| Token | Light | Dark | Use |
|---|---|---|---|
| `--paper` | #F7F5EF | #101010 | page background |
| `--paper-2` | #EDEAE2 | #161514 | alternate bands (races, health) |
| `--ink` | #101010 | #F7F5EF | text, rules |
| `--mute` | #5B5850 | #A3A099 | secondary text, labels |
| `--line` | #D3CFC4 | #2E2C28 | hairlines |
| `--red` | #C70609 | #F45344 | eyebrows, emphasis, race marks |
| `--olive` | #6E7860 | #A9B399 | "ok", easy weeks, reference bands |
| `--amber-ink` / `--amber` | #8A5A00 / #FFB800 | #FFB800 | warnings, wear window, focus ring |
| `--hero` | #C70609 | same | cover band |
| `--night*` | fixed black palette | same | volume chart band |

Shoe colours reuse the palette: `ink`, `red`, `olive`, `amber`, `mute`.

## Type

- Display: Anton, uppercase, tight leading (`--type-brand-*`). Headings, big numbers, bib numbers.
- Labels: IBM Plex Mono 500, uppercase, tracked (`--type-eyebrow`, `--track-eyebrow`). Eyebrows end with " //".
- Body: Inter 400/500/600.

## Components

Cover (eyebrow, title, lead, Strava status dot, bibs, 4 KPIs) · findings (top rule coloured by tone) · answered questions · race timeline and race cards with chips · night chart (plan ridge, Strava bars, race pennants, today line) · phase bar and collapsible week tables · week structure and HR zones · health cards with flagged rows, small-multiple trends, follow-up checklist, alert box · shoe rotation cards with wear projection, session table, buying options, break-in checklist, gear bars, latest runs · footer sources.

## Rules the template follows

- Every value is a token in `:root` (no magic numbers), one easing, two durations, one z-index ladder.
- Light and dark from `light-dark()` and `prefers-color-scheme`, overridable with `data-theme`.
- Phone: 16 px gutters, tables become label/value stacks under 600 px, no horizontal scroll.
- Charts are hand-drawn SVG sized from their container (ResizeObserver), text drawn with a halo on the dark band.
- All data reaches the DOM escaped; links only when https.
