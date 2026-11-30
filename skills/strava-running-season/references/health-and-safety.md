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

## Health × training (cross the data into the plan)

Shared health data changes the plan, not only the health section. Apply what fits, state it in a finding, and point to the doctor for decisions.

| What the user shared | Training implication to write into the plan | Follow-up to suggest |
|---|---|---|
| Resting BP ≥ 130/80 (hypertension range, ACC/AHA) | Aerobic training is part of BP care (ACSM: moderate aerobic 5–7 d/wk plus resistance 2–3 d/wk). Keep it; build intensity only after the doctor has seen home readings. | Home BP on several days; review before peak or high-intensity blocks |
| Resting BP ≥ 160/100 (skill rule) | No high-intensity sessions until a doctor clears them; plan stays Z1–Z2 + strength | Medical review before continuing intensity |
| Ferritin < 30 ng/mL, or falling toward 30–50 while volume rises | Iron deficiency is common in endurance athletes and limits adaptation. Avoid big volume jumps until it is reviewed | Recheck ferritin and haemoglobin before the peak block |
| Hematocrit/haemoglobin near or above the lab's upper limit (for example with testosterone therapy) | Hydration and heat become priorities on long sessions; avoid dehydration in races | Recheck at the doctor's interval; follow-up dates before key races |
| Medication that affects HR (beta-blockers) | HR zones unreliable: plan by RPE and pace | — |
| Recent injury | Comeback rules (sports/general-health.md); progression from post-injury data | Clearance if a professional is involved |
| Echo/stress test reported normal | Note it as reassurance; no plan change | Repeat only as the doctor advises |
| Diabetes or HbA1c raised | Carbohydrate timing and long-run fuelling need the doctor's input; keep the plan, flag fuelling | Doctor or dietitian before long-run fuelling |
| Pregnancy / postpartum | Research step (research.md); conservative progression; pelvic-floor screening postpartum | Obstetric guidance |

## Never

- Diagnose, name a disease the report does not name, or estimate risk percentages.
- Tell the user to start, stop or change medication or supplements.
- Give weight-loss, calorie or restriction targets. If the user shows signs of disordered eating, leave nutrition numbers out of the whole page.
- Put race-day fuelling numbers on someone whose doctor restricted it.

## Red flags: stop building and tell the user first

Chest pain or pressure with effort, fainting or near-fainting, palpitations, breathlessness out of proportion, a resting blood pressure ≥ 180/110, a cardiac exam the report itself calls abnormal, an injury with inability to bear weight or bone tenderness. Say plainly they should see a doctor before following any plan; you can still build the page with the plan marked as pending clearance.

## Injuries reported mid-season

Mark the race or week affected, add the injury card, pause the plan (shift `plan.start` or insert recovery weeks), and state the return criteria: walk, stairs and 10 single-leg hops without pain, then short flat easy runs before trail or speed.
