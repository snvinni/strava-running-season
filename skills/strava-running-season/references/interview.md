# Interview, round 1

Goal: learn what Strava cannot tell you, in as few questions as possible. Ask after pulling the data (step 2) so you can skip and pre-fill.

## How to ask

- Use the question tool when available (multiple choice; "Other" lets the user type). Otherwise ask in plain text, numbered, so they can answer "1 b, 2 a".
- At most 4 questions per round, at most 2 rounds before building. A third round only if an answer contradicts the data.
- Write questions in the user's language. Put the number you saw in the question when there is one: "You've averaged 18 km a week since August. Where do you want to take that?"
- If the user is clearly away (scheduled run, no reply), take the most reasonable reading, say which at the top of the page's findings, and continue.

## Question bank

### Q1. Goal (always, unless already stated)

"What do you want from this season?"
- A race I'm already registered for → ask Q2
- I want to pick a race (help me choose) → ask distance appetite and month; suggest 2–3 races with a web search, then Q2
- Keep running about ___ km a week → ask the number if not given
- Keep doing what I do, just track it → no plan; page focuses on trends and shoes
- Coming back from an injury or a break → ask Q5 first, plan starts with a return block

### Q2. Races (if any)

For each race: name, date, distance, elevation gain, surface (road/trail), and goal (finish / finish strong / time target). Skip any field you can find on the race website; confirm what you found. Mark races being considered as `statusTone: "tbd"`.

### Q3. Availability

"How many days a week can you run?" (2 / 3 / 4 / 5+) and "Do you do strength training?" (no / 1 day / 2+ days). Skip if Strava shows a stable pattern for 8+ weeks; state the pattern and ask to confirm instead.

### Q4. Health and constraints

"Anything about your health that should shape the plan? Injuries, exams, conditions, medication. Share files if you have them." Options: nothing to share / recent injury / exams to share / a condition or medication.
- Recent injury: where, when, can they walk and run without pain now.
- Exams: accept PDFs or photos; read them; include all values the user shares (see health-and-safety.md for how).
- Never insist. "Nothing to share" is a complete answer.

### Q6. Other training (always ask; pre-fill from Strava)

"Besides running, do you train anything else: strength or gym, CrossFit, Hyrox, cycling, swimming, team sports? Do you log it in Strava or somewhere else?"
- If Strava already shows it (trigger T14), quote it: "Strava shows 2 strength sessions a week and CrossFit every other week. Is that right, and do you want to keep it?"
- Options: logs it in Strava / does it but doesn't log it / doesn't do it.
- Follow-ups: sessions per week, rough content (heavy legs? classes? Hyrox simulations?), and whether it is a goal in its own right (Hyrox race, strength target) or support for running.
- If it is not logged, ask for typical sessions per week and duration and count them in the plan's `extra` field and the load estimate. Suggest logging them in Strava with heart rate so the next update can see them.

### Q7. Data quality (only if triggers T15/T17 fire)

"Your heart-rate zones come from an age formula. Do you know your max heart rate or a threshold heart rate from a test or race?" and, with no heart-rate data at all: "Do you run with a heart-rate strap or watch? Without it I'll use effort (RPE) and pace."

### Q5. Comeback details (only for comebacks)

Weeks off, cause, current pain (none / some / only after), cleared by a professional (yes / no / not needed).

## Pre-fill rules (skip the question when…)

| Question | Skip when |
|---|---|
| Goal | the user's first message states it |
| Race details | the user named the race and the web gives date, distance and elevation |
| Days per week | 8+ weeks of Strava show the same number of runs ±1 |
| Strength | Strava has WeightTraining/Workout entries on a regular pattern |
| Other training | never skip; pre-fill the question with what Strava shows |
| Units | always from the athlete profile; never ask |

Record every answer you used in `asked` in data.json (short question, short answer) so the page shows what it was built on.
