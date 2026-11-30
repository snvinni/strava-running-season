# Health and safety

The user decides what health information goes in the page; include everything they share and nothing they did not.

## What to show

- **Cards** (`health.cards`): one per exam or event (check-up, blood test, echocardiogram, stress test, injury). Rows are `label`, `value` as written in the report with units, and a `flag`: `ok` (in range, relevant), `warn` (outside range or borderline), `alert` (needs a professional soon). `flagText` is 1–2 words ("high", "borderline", "recheck").
- **Trends** (`health.trends`): values with ≥ 2 dates, with the lab reference range as `lo`/`hi`.
- **Follow-up** (`health.followup`): when to recheck, tied to plan phases (before the peak, before the race).
- **Alerts** (`health.alerts.box`): stop-and-seek-help signs. Always include when any cardiac, blood-pressure or blood exam is shown.
- **Disclaimer** (`health.disclaimer`): required whenever cards or trends exist ("Supporting analysis; decisions belong to your doctor", translated).

## How to read values

- Compare with the reference range printed on the report, not a remembered one. Say "above the lab's range", not "abnormal".
- Connect values to training only where the link is well established (iron stores and endurance, blood pressure and effort, hydration with a high hematocrit). Hedge: "worth discussing with your doctor before the volume rises".
- Medication or hormones the user mentions: note them as context for their doctor; do not comment on dosing, do not suggest stopping or changing.

## Never

- Diagnose, name a disease the report does not name, or estimate risk percentages.
- Tell the user to start, stop or change medication or supplements.
- Give weight-loss, calorie or restriction targets. If the user shows signs of disordered eating, leave nutrition numbers out of the whole page.
- Put race-day fuelling numbers on someone whose doctor restricted it.

## Red flags: stop building and tell the user first

Chest pain or pressure with effort, fainting or near-fainting, palpitations, breathlessness out of proportion, a resting blood pressure ≥ 180/110, a cardiac exam the report itself calls abnormal, an injury with inability to bear weight or bone tenderness. Say plainly they should see a doctor before following any plan; you can still build the page with the plan marked as pending clearance.

## Injuries reported mid-season

Mark the race or week affected, add the injury card, pause the plan (shift `plan.start` or insert recovery weeks), and state the return criteria: walk, stairs and 10 single-leg hops without pain, then short flat easy runs before trail or speed.
