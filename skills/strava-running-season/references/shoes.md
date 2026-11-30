# Shoes: rotation, wear, buying

## Rotation

Give each shoe one job, up to 5 shoes, one colour each (`ink`, `red`, `olive`, `amber`, `mute`):

| Role | Typical shoe | Slot(s) |
|---|---|---|
| Easy / daily | cushioned daily trainer | `easy`, early `long` |
| Quality | lighter, firmer or plated | `quality` |
| Long run and race | high-stack, stable; plated only if the goal is a time and the runner is used to it | `long`, race-pace `quality`, race day |
| Trail | lugged outsole, protection | trail `long`, hill `quality`, trail race |
| New / to buy | the replacement or race shoe | from its debut week |

Map each Strava shoe by `stravaId` (= `gear_id.id`) so live km replace `baseKm`. A shoe the user does not log in Strava gets `baseKm` from what they told you.

Assign `shoes: {easy, quality, long}` on every plan week. The template derives the "which shoe for each session" table and projects each shoe's km from these assignments.

## Wear

- Replacement window 600–800 km (`replaceAt: [600, 800]`); start of the window for heavier runners (≥ 85 kg), high volume, or visible midsole creasing and outsole wear.
- Set `retireWeek` on a shoe when the projection crosses ~650 km, and move its slots to the next shoe from the following week.
- A race shoe should have 50–150 km before race day: enough to be tested on the longest run, not worn out.

## Buying

Only when the user asked (trigger T1 or a direct request):

- State the job the shoe does in their rotation, then the criteria (cushioning, stability, weight, drop, plate or not) from their weight, pace and goal.
- 2–3 options. If you search prices, quote the shop and the date ("prices seen at {shop} on {date}, may change"). Otherwise write "prices not checked".
- Buy-by date = the debut week minus 1–2 weeks. Break-in steps go in `shoes.breakin`.
- Fit advice: try late in the day, with running socks, a thumb's width at the toe.
