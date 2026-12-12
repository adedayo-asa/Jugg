# Jugg training rules (v1.2.0)

The plan engine's rules live in [`training-rules.v1.json`](training-rules.v1.json). This page is the readable version. **The JSON is the source of truth**: if they disagree, fix this page.

Every rule either cites a source (listed at the bottom) or is marked **app heuristic**: a sensible default that we expect to tune with real user data.

## How to read the numbers

- **RIR (reps in reserve):** how many more reps you could have done. RIR 2 = stopped two reps short of failure. This is the main intensity measure because most users don't know their 1RM.
- **%1RM:** reference only, for users who know their max.
- **Weekly sets per muscle:** hard working sets (within ~4 RIR of failure). Warm-ups don't count.
- Ranges are `[min, max]`. The engine starts low for new users and moves up as they progress.

---

## 1. Prescriptions: tier × goal

### Beginner
| Goal | Sessions/wk | Split | Sets × reps | RIR | Weekly sets/muscle |
|---|---|---|---|---|---|
| General fitness | 2–3 | Full body | 1–3 × 8–12 | 2–4 | 4–10 |
| Strength | 2–3 | Full body | 2–3 × 6–10 | 2–3 | 6–10 |
| Hypertrophy | 2–3 | Full body | 2–3 × 8–12 | 1–3 | 6–10 |
| Muscular endurance | 2–3 | Full body | 1–3 × 12–20 | 2–4 | 4–10 |
| Power | — | Not offered yet; falls back to Strength | | | |

No sets under 6 reps until ~8 weeks of logged training. _Sources: acsm2009, acsm2026._

### Intermediate
| Goal | Sessions/wk | Split | Sets × reps | RIR | Weekly sets/muscle |
|---|---|---|---|---|---|
| General fitness | 3–4 | Full body or upper/lower | 2–3 × 6–12 | 1–3 | 8–12 |
| Strength | 3–4 | Upper/lower | Main lifts 3–5 × 3–6 (80–90% 1RM); accessories 2–3 × 6–10 | 1–3 | 8–14 |
| Hypertrophy | 3–5 | Upper/lower or PPL | 3–4 × 6–15 | 0–2 | 10–20 |
| Muscular endurance | 3–4 | Full body or upper/lower | 2–3 × 15–25 | 1–3 | 8–12 |
| Power | 3–4 | Upper/lower | Power 3–5 × 3–6 (30–70%, max speed); strength 2–4 × 3–6 | 3–5 power, 2–3 strength | 6–12 |

Failure isn't required for hypertrophy: RIR 0 only on the last set of isolation/machine work. _Sources: acsm2026, schoenfeld2017volume, schoenfeld2016frequency, schoenfeld2017load._

### Athlete (lifts around a sport)
Off-season defaults; season modifiers below.

| Goal | Sessions/wk | Sets × reps | RIR | Weekly sets/muscle |
|---|---|---|---|---|
| General fitness | 2–3 | 2–3 × 5–10 | 2–3 | 6–10 |
| Strength | 2–3 | Main 3–5 × 3–6; accessories 2–3 × 6–10 | 2–3 | 6–12 |
| Hypertrophy | 2–3 | 3 × 6–12 | 1–3 | 8–14 |
| Power | 2–3 | Power 3–5 × 2–5 (30–70%); strength 2–4 × 3–5 | 3–5 / 2–3 | 6–10 |
| Muscular endurance | — | Not offered: the sport covers it; falls back to General fitness | | |

**Season modifiers**

| Phase | Sessions/wk | Volume | Intensity |
|---|---|---|---|
| Off-season | 2–3 | 100% | as above |
| Pre-season | 2–3 | 80% | as above |
| In-season | 1–2 (1 is the floor) | 50% | keep loads heavy, RIR +1 |

One session a week kept strength and sprint speed over 12 weeks in professional footballers. _Sources: ronnestad2011, mcmaster2013._

**Goal aliases:** "Fat loss" uses General fitness (training keeps muscle; nutrition drives fat loss). "Athletic performance" uses Strength for the athlete tier.

---

## 2. Rest periods

| Situation | Rest |
|---|---|
| Compound lift, ≤ 6 reps | 3–5 min |
| Compound lift, 7–12 reps | 2–3 min |
| Isolation, ≤ 15 reps | 1–2 min |
| Power work | 2–5 min |
| Muscular endurance goal | 30–60 s |
| **Beginners** (all but power) | 1–2 min |

Timer defaults to the midpoint; user can skip or add 30 s. _Sources: grgic2018, acsm2009._

---

## 3. Progression

- **Double progression:** when every working set reaches the top of the rep range (at or above the target RIR), add load next session and reset reps to the bottom of the range.
- **Increments:** lower-body compound +5 kg (5–10%), upper-body compound +2.5 kg (2–5%), isolation: add reps first, then the next dumbbell/stack step. Always round **down** to the gym's smallest increment.
- **Beginners:** compound lifts can go up every session while all reps are hit at RIR ≥ 2, until the first stall.
- **Stall** (missed the bottom of the range 2 sessions running): drop 10% and rebuild. Third stall in 8 weeks: swap to a variation. _App heuristic._
- **RIR input:** "How many more reps could you have done?" 0 / 1 / 2 / 3 / 4+. RIR guesses are less accurate on high-rep sets, so the engine trusts them most on sets of ≤ 12 reps. _Source: helms2016._

---

## 4. Readiness score (0–100)

| Input | Where from | Weight |
|---|---|---|
| Sleep quality (1–5) | Check-in | 25% |
| Energy (1–5) | Check-in | 25% |
| Soreness (worst muscle, 0–3) | Check-in soreness map | 15% |
| HRV: ln(rMSSD) vs 7-day mean | HealthKit | 25% |
| Resting HR vs 7-day baseline | HealthKit | 10% |

Missing inputs are dropped and the rest re-weighted, so the app works without HealthKit. HRV and resting HR are ignored until 7 days of data exist.

| Band | Score | Effect |
|---|---|---|
| Primed | 75–100 | Normal session; progression allowed |
| Ready | 55–74 | Normal session; progression allowed |
| Low | 35–54 | ~1 fewer set per exercise (×0.7), RIR +1, no load increases |
| Recover | 0–34 | Offer a light session (×0.5 volume, RIR ≥ 4, mobility) or rest; user chooses |

The user can always override. **Per-muscle soreness:** moderate → that muscle's sets × 0.67 and RIR +1; severe → no direct heavy work on it today.

_App heuristic, informed by plews2013 (HRV, from endurance athletes, so weak evidence for lifting) and helms2016. Tune the weights once there are 4+ weeks of readiness vs performance data._

---

## 5. Sport rules

> **The weekly schedule is a guess, never a fact.** Whether the user played sport today is confirmed from logged data or asked on every workout day (see [PLAN.md §4](../../PLAN.md)). "Skipped" means **unknown**, not "no".

**Which muscles each sport loads:**
- **Football:** quads, hamstrings, glutes, calves, adductors, hip flexors.
- **Hockey:** quads, glutes, adductors, hip flexors, lower back, forearms. Ask whether it's field or ice.
- **Basketball:** quads, calves, glutes, hamstrings.
- **Rugby:** quads, hamstrings, glutes, upper back, shoulders, core.
- **Running:** quads, hamstrings, calves, glutes.
- **Cycling:** quads, glutes.
- **Racket sports:** shoulders, forearms, quads, calves.
- **Swimming:** lats, shoulders, chest, triceps.
- **Other:** ask which areas it worked.

**Sport today**

| Answer | Muscles the sport loaded | Whole session |
|---|---|---|
| Hard | No heavy work (nothing < 6 reps or below RIR 3), sets × 0.5 | Volume × 0.8; focus on other muscles; no power/plyos |
| Normal | Sets × 0.7, RIR +1, no power/plyos for them | No change |
| Easy | RIR +1 on the first exercise for them | No change |
| **Unknown (skipped)** | Use the user's usual sport's muscles: no heavy work, sets × 0.7 | RIR ≥ 2; no lower-body load increases today |
| None | No change | No change |

**Recent sport** (confirmed only, never from the schedule): hard yesterday → loaded muscles RIR +1, no new or eccentric-heavy exercises; hard 2 days ago → normal but follow the soreness map. Post-match fatigue lasts ~2–3 days. _Source: nedelec2012._

**Upcoming sport** (soft, from the schedule, re-checked daily): likely hard sport within 24 h → no heavy or high-volume work on the loaded muscles; within 48 h → RIR ≥ 2, sets × 0.8. _App heuristic._

**Schedule learning:** if answers contradict the schedule on the same weekday 3 weeks running, suggest editing it. Never change it silently.

Same-session explosive work suffers most from combining with sport/endurance work, while strength and size don't. _Source: schumann2022._

---

## 6. Return after a break

| Time away | Starting load | Starting volume | Ramp back to 100% |
|---|---|---|---|
| < 14 days | No change | No change | — |
| 14–27 days | 90% | 100% | 1 week |
| 4–12 weeks | 80% | 70% | 2 weeks |
| 12+ weeks | 70% | 60% | 4 weeks; re-run welcome-back check and find working weights by RIR |

Strength is mostly kept for about 3 weeks, then drops faster. Injuries: exclude affected movements and suggest seeing a professional; never programme around pain. _Source: mcmaster2013; percentages are app defaults._

---

## 7. Deloads

- **Scheduled:** intermediate every 6 weeks; athletes at the end of off-season/pre-season blocks (not in-season); beginners only when triggered.
- **Triggered by:** stalls on 2+ main lifts in a week, or "Low"/"Recover" readiness on 3 of the last 5 check-ins, or the user asks.
- **Deload week:** 7 days, volume × 0.5, load × 0.9, RIR +2.

_Source: bell2023 (definition); numbers are app defaults._

---

## 8. Favourite exercises

**Asking.** The first time a user finishes all working sets of an exercise, the app asks during the rest timer: "First time doing Incline DB press. How did you find it?"
- Options: **Love it**, **It's fine** or **Not for me**. One tap, no typing.
- Only asked when the exercise could have been swapped for another one. If it's the only option for that slot, there's nothing to learn.
- Max 2 asks per session; any more first-timers go in the session summary.
- Skipped → counts as "fine". Asked once more next time, then never again.
- "Not for me" has an optional follow-up: felt awkward, too hard to set up, boring, or **it hurt**. "It hurt" is treated as a pain report: the exercise is excluded and the app suggests seeing a professional if pain continues.

**Remembering.** Each rating is saved with the split day it was done on (push, pull, legs, upper, lower, full body).

**Using it.** When the engine picks an exercise for a slot, candidates that pass every hard rule get a weight:

| Rating | Weight |
|---|---|
| Favourite, same split day | × 4 |
| Favourite, other split day | × 1.5 |
| Fine / not yet rated | × 1 |
| Not for me | × 0, used only if nothing else fits (and the app says why) |

**Limits.**
- **Hard rules win.** Preferences never override safety limits, sport rules, soreness, readiness, equipment or injuries. If a favourite is blocked, the app says so, e.g. "Skipping Bulgarian split squats today: legs are loaded from football."
- **Variety guard.** Favourites fill at most 60% of a session's slots, and every target muscle is still covered.
- **Stalls.** If a favourite stalls, the app offers a close variation and keeps the original as a favourite to return to.
- **User control.** Users can change any rating in the exercise library, or long-press an exercise mid-workout.

_App heuristic. Tune with completion and adherence on sessions with vs without favourites._

---

## 9. Adjustment reasons ("tells you why")

Every change the engine makes carries a one-line reason. This is what makes Jugg visibly adaptive (see [PLAN.md §1a](../../PLAN.md)).

- **Where reasons appear:**
  - The workout briefing shows up to 3 reasons, most important first.
  - Each changed exercise shows its own reason on its card.
  - Tapping a reason shows the rule and its source.
- **Style:** plain words, under ~60 characters, what changed and then why. No jargon (no "RIR"), and never guilt-tripping.
- **No changes?** Say so: "Full session today: you're good to go."

| Situation | Example |
|---|---|
| Hard sport today | Lighter legs today: you played football this morning. |
| Sport answer skipped | Playing it safe on legs: not sure if you played football today. |
| Sport tomorrow | Keeping legs fresh for football tomorrow. |
| Low readiness | One set fewer per exercise: you slept badly. |
| Sore muscle | Fewer hamstring sets: you said they're sore. |
| Back after a break | Easing back in at 80%: it's been 5 weeks. |
| Progression | +2.5 kg: you hit every rep last time. |
| Favourite | Bulgarian split squats are back: you said you love them. |
| Favourite blocked | Skipping Bulgarian split squats today: legs are loaded from football. |
| Equipment | Hack squat instead of leg press: no leg press at your gym. |

The full template list is under `adjustment_reasons` in the JSON. _App heuristic. Tune with user testing: do people notice and understand the reasons?_

---

## 10. Safety limits

- Max 20 weekly sets per muscle.
- No RIR 0 for beginners on compound free-weight lifts, or for anyone on lower-body compound free-weight lifts.
- 48 h minimum between hard sessions for the same muscle.
- Sessions default to ≤ 75 minutes.

_App heuristic._

---

## Sources

| ID | Reference |
|---|---|
| acsm2026 | ACSM position stand. Resistance training prescription for muscle function, hypertrophy, and physical performance in healthy adults: an overview of reviews. _Med Sci Sports Exerc_ 2026;58(4):851–872. [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC12965823) · _byline to confirm_ |
| acsm2009 | ACSM position stand. Progression models in resistance training for healthy adults. _Med Sci Sports Exerc_ 2009;41(3):687–708. [doi](https://doi.org/10.1249/MSS.0b013e3181915670) |
| schoenfeld2017volume | Schoenfeld, Ogborn, Krieger. Dose-response relationship between weekly resistance training volume and increases in muscle mass. _J Sports Sci_ 2017;35(11):1073–1082. [doi](https://doi.org/10.1080/02640414.2016.1210197) |
| schoenfeld2016frequency | Schoenfeld, Ogborn, Krieger. Effects of resistance training frequency on measures of muscle hypertrophy. _Sports Med_ 2016;46(11):1689–1697. [doi](https://doi.org/10.1007/s40279-016-0543-8) |
| schoenfeld2017load | Schoenfeld, Grgic, Ogborn, Krieger. Strength and hypertrophy adaptations between low- vs. high-load resistance training. _J Strength Cond Res_ 2017;31(12):3508–3523. [doi](https://doi.org/10.1519/JSC.0000000000002200) |
| grgic2018 | Grgic et al. Effects of rest interval duration in resistance training on measures of muscular strength. _Sports Med_ 2018;48(1):137–151. [doi](https://doi.org/10.1007/s40279-017-0788-x) |
| helms2016 | Helms, Cronin, Storey, Zourdos. Application of the RIR-based RPE scale for resistance training. _Strength Cond J_ 2016;38(4):42–49. [doi](https://doi.org/10.1519/SSC.0000000000000218) |
| ronnestad2011 | Rønnestad, Nymark, Raastad. Effects of in-season strength maintenance training frequency in professional soccer players. _J Strength Cond Res_ 2011;25(10):2653–2660. [PubMed](https://pubmed.ncbi.nlm.nih.gov/21873897/) |
| mcmaster2013 | McMaster, Gill, Cronin, McGuigan. Development, retention and decay rates of strength and power in elite rugby and American football. _Sports Med_ 2013;43(5):367–384. [doi](https://doi.org/10.1007/s40279-013-0031-3) |
| nedelec2012 | Nédélec et al. Recovery in soccer: part I – post-match fatigue and time course of recovery. _Sports Med_ 2012;42(12):997–1015. [doi](https://doi.org/10.1007/s40279-012-0002-0) |
| schumann2022 | Schumann et al. Compatibility of concurrent aerobic and strength training for skeletal muscle size and function. _Sports Med_ 2022;52(3):601–612. [doi](https://doi.org/10.1007/s40279-021-01587-7) |
| plews2013 | Plews et al. Training adaptation and HRV in elite endurance athletes. _Sports Med_ 2013;43(9):773–781. [doi](https://doi.org/10.1007/s40279-013-0071-8) |
| bell2023 | Bell et al. Integrating deloading into strength and physique sports training programmes: a Delphi consensus. _Sports Med Open_ 2023;9:87. [doi](https://doi.org/10.1186/s40798-023-00633-0) |

## Changing a rule

1. Edit the JSON, citing a source id or marking `app_heuristic` with `tune_with`.
2. Update this page to match.
3. Bump `rules_version` (patch: number tweak; minor: new rule; major: structure change).
4. Run `python3 content/rules/validate.py`.
