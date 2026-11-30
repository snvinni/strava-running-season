# Training science: what the plan rests on

The rules below are what the plan and the analysis use, with the strength of the evidence behind each. Cite the finding (not this file) in the page when a recommendation depends on it. If the user asks "why", answer from here.

## 1. Progression and injury

| Rule used | Evidence | Strength |
|---|---|---|
| **No single run more than ~10% longer than the longest run of the previous 30 days.** The validator allows 10% or 1.5 km, whichever is larger, so very short long runs can still grow. | Garmin-RUNSAFE, 5,200 runners for 18 months: single-session spikes above 10% of the 30-day longest run raised the overuse-injury rate (small spikes of 10–30% by 64%, large spikes over 100% more than doubled it). Weekly ratios and ACWR were not clear predictors. Frandsen et al., *BJSM* 2025;59:1203–10. | Strong (large prospective cohort) |
| Weekly volume grows ~5–10%, never above ~20–30% over two weeks for novices. | Novices progressing more than 30% over 2 weeks had more distance-related injuries than those under 10%. Nielsen et al., *JOSPT* 2014. A trial comparing volume- and intensity-progression schedules found no difference. Ramskov et al., *BMJ Open SEM* 2018. | Moderate |
| Easy week every 3–4 weeks. | Coaching consensus; consistent with monotony and strain findings (§4). | Practice-based |
| Marathon: aim for ≥ 30 km/week before race day. | Marathon finishers under 30 km/week had about twice the injury risk of those running 30–60 km/week. Rasmussen et al., *IJSPT* 2013. | Moderate (retrospective) |

**ACWR (acute:chronic workload ratio)** is computed and shown as context only. It has been widely used, but reanalyses show statistical artefacts and no causal support. Impellizzeri et al., *IJSPP* 2020 and *Sports Med* 2021. Never write "you are in the danger zone" from ACWR.

## 2. Intensity distribution

- Most endurance athletes train with a large share of low-intensity work (roughly 75–80% below the first threshold), whether pyramidal or polarized. Seiler 2010; Stöggl & Sperlich 2015.
- Polarized beats other distributions for VO2peak mainly in interventions under 12 weeks, with no clear advantage for other performance measures. Oliveira et al., *Sports Med* 2024. In the plan: keep about 80% of time in Z1–Z2, have one quality day at 3 runs/week, and allow a second only at 4+ runs and 30+ km/week.
- When zones come from age (`heart_rate_zone_source: MaxHeartRateFromAge`), intensity shares are approximate. Suggest a max-HR or threshold test before reading too much into them.

## 3. Strength and concurrent training

- Heavy (≥ 80% 1RM) and plyometric strength training improve running economy. Plyometrics help most at slower speeds (≤ 12 km/h), heavy loads at faster speeds, and combining both may be best. Llanos-Lagos et al., *Sports Med* 2024 (31 studies). Strength training also improves time-trial performance. Llanos-Lagos et al., *Sports Med* 2024 (second review).
- Interference: concurrent training slightly blunts lower-body strength gains in men but not in women. Endurance does not suffer. Huiberts et al., *Sports Med* 2024. In practice: 2 sessions/week, heavy legs ≥ 24–48 h away from the long run and the quality session, and strength on hard days (keep easy days easy).

## 4. Load monitoring

- Load per activity = Strava **Relative Effort** (time in HR zones, weighted toward intensity; works across sports). Strava Engineering, 2018. Without HR, use duration × a per-sport factor (`analyze_strava.py`) and label it as estimated.
- **Fitness / fatigue / form**: 42-day and 7-day exponentially weighted load, with form = fitness − fatigue (Banister impulse-response model, as used by TrainingPeaks, intervals.icu and GoldenCheetah). Use it for trends, not as a verdict.
- **Monotony** = mean daily load ÷ SD over 7 days; **strain** = weekly load × monotony. In Foster's athletes, illness clustered when strain exceeded the individual's threshold. Foster, *MSSE* 1998. Monotony > 2 means every day is the same; add an easier day.

## 5. Aerobic markers from Strava data

- **Aerobic decoupling** (Friel): drop in pace-per-heartbeat from the first to the second half of a steady run. Under 5% is good aerobic durability, 5–10% moderate, over 10% means the pace was above aerobic threshold or endurance is lacking. TrainingPeaks / Friel. Ignore hilly or interval runs (`hilly: true`).
- **Efficiency trend**: speed per heartbeat on easy runs over 12+ weeks; a rise means aerobic fitness is improving.

## 6. Performance prediction

- **VDOT** (Daniels & Gilbert): VO2 cost = −4.60 + 0.182258·v + 0.000104·v² (v in m/min), divided by the sustainable fraction 0.8 + 0.1894393·e^(−0.012778·t) + 0.2989558·e^(−0.1932605·t) (t in minutes). Training paces at fractions of VDOT: E 59–74%, M ~79%, T ~88%, I ~98%, R ~105%. These are approximations of Daniels' tables.
- **Riegel**: T₂ = T₁·(D₂/D₁)^1.06. Well calibrated up to the half marathon, but too fast for the marathon in many recreational runners (half were at least 10 min slower). Vickers & Vertosick, *BMC SSMR* 2016. For the marathon, show the slower of the two and say why.
- Predictions use a hard effort from the last 12 months of at least 5 km. Training runs make poor predictors; say so when the "best effort" was not a race.

## 7. Trail

- Uphill is mainly an aerobic demand; downhill is mainly a muscular one (eccentric quadriceps load, muscle damage). Train descents specifically; repeated small doses of downhill running protect against later muscle damage (the repeated-bout effect; reviewed by Millet and colleagues).
- Plan vertical density: race D+ per km, then bring long runs toward that density. Power-hike above ~15–20% grade. Practise with poles if racing with them.

## 8. Hybrid racing (Hyrox, CrossFit)

- Hyrox = 8 × 1 km run plus 8 fixed stations (SkiErg, sled push, sled pull, burpee broad jumps, row, farmers carry, sandbag lunges, wall balls). In the first study, recreational athletes finished in ~86 min, with ~51 min running vs ~33 min at the stations, mostly at hard to very hard heart rates. It is endurance-dominant with moderate strength demands. Brandt et al., *Front Physiol* 2025.
- So: the running engine first (aerobic base, threshold, run-under-fatigue "compromised running"), station-specific strength-endurance second, and the concurrent-training rules from §3.

## Expert systems to borrow from

Daniels' Running Formula (VDOT paces) · Pfitzinger (marathon mesocycles) · Seiler (intensity distribution) · Friel / TrainingPeaks (decoupling, fitness/fatigue) · intervals.icu and GoldenCheetah (open load models) · Uphill Athlete / Koop (mountain and ultra). When building for a sport or distance not covered in `references/sports/`, research it as described in `references/research.md`.
