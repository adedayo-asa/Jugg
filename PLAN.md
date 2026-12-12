# Jugg — Product & Build Plan

_Draft 2 · 11 Dec 2026 · built from initial notes, refined with decisions below_

## 0. Decisions so far

| Question | Decision | What it means for the plan |
|---|---|---|
| What is Jugg for? | **A product to launch on the App Store** | v1 must be small, polished and compliant. Experimental features stay behind flags until they're proven. |
| Who is it for? | **All levels**: beginners, intermediate lifters, and athletes who lift around a sport | Onboarding sorts users into experience tiers; the same engine serves all of them with different defaults (§2a). |
| How are plans generated? | **Rules first, AI later** | Phase 1 engine is deterministic and testable; AI adjusts plans only once there's real user data. |
| Visual direction | **Sci-fi HUD** | Dark UI, glow accents, dense live readouts (§6a). |

## 1. Problem statement

Training plans today are generic: they ignore what you did yesterday, what equipment your gym actually has, and how your body is responding. They also feel flat to use.

**Jugg's bet:** a training app that knows your context (your day, your sport schedule, your gym, your recovery data) and adapts each session to it, wrapped in a futuristic, motivating interface.

**What success looks like for v1:** a user opens Jugg before a session, answers a 10-second check-in, and gets a workout that fits their gym, their recovery and their goal, then logs it with as little effort as possible.

---

## 1a. Positioning

**Category:** adaptive gym assistant. Use "adaptive" rather than "dynamic": it says what the app does. Don't lead with "AI-powered": v1 is rules-based, and "adaptive" stays true when AI arrives.

**One line:**
> Jugg is an adaptive gym assistant that rebuilds every workout around your life: what you played, how you slept, what's sore, what your gym has, and what you enjoy.

**Tagline:** _Your life changes daily. So does your plan._
Alternatives: "The training plan that moves with you." · "Built around your week. Rebuilt every day." · "A gym plan that reacts to your life."

**Positioning statement (pitch / App Store):**
> For people who lift around busy, unpredictable lives, Jugg is an adaptive gym assistant that adjusts each session to what actually happened today. Fixed plans assume every week goes to schedule. Jugg checks in, notices, and adapts, and always tells you why.

**Proof points: every "reacts to your life" claim maps to a feature**

| Your life | How Jugg reacts | Where it's built |
|---|---|---|
| Played football this morning | Lighter legs, more upper body | Sport rules (§4; [rules §5](content/rules/README.md)) |
| Slept badly, low energy | Fewer sets, no load increases | Readiness score ([rules §4](content/rules/README.md)) |
| Sore hamstrings | Works around them | Soreness map ([rules §4](content/rules/README.md)) |
| Back after 3 weeks off | Eases you back in over a week | Return after a break ([rules §6](content/rules/README.md)) |
| Your gym has no leg press | Picks something it does have | Gym equipment (Phase 1 checklist, Phase 3 scanning) |
| You loved Bulgarian split squats | They come back on leg day | Favourites ([rules §8](content/rules/README.md)) |

**The "tells you why" line is what proves the positioning.** If users can't see the app adapting, it feels like any other plan. Every adjustment shows a short reason (see Phase 1), e.g. "Lighter legs today: you played football this morning."

---

## 2. Feature map

Your notes, grouped and tagged by phase and difficulty.

| Area | Feature | Phase | Difficulty | Notes |
|---|---|---|---|---|
| **Core flow** | Onboarding → generated plan → guided workout (PlanFit-style flow) | 1 | Medium | Use PlanFit as a reference for flow, not visual design. |
| | "It's been a while" re-check (weight, height, goals, fitness level) | 1 | Low | Trigger after N days inactive (e.g. 14). |
| | Favourite exercises: after the first time doing an exercise, ask "Love it / It's fine / Not for me"; favourites come back on the same split day | 1 | Low | Weighted, not guaranteed: safety, sport and soreness rules still win ([rules §8](content/rules/README.md)). |
| | Pre-workout daily check-in (sleep, soreness, energy, sport played today) | 1 | Low | Learns usual patterns, e.g. "football Tue/Thu", but treats them as a guess: always asks if it doesn't know whether you played today (§4). |
| | Motivation / philosophy quotes | 1 | Low | Use public-domain sources (Seneca, Marcus Aurelius, Epictetus, Nietzsche translations). |
| **Health data** | Apple Health sync with "confirm these are right" step | 1 | Low–Med | HealthKit. Show 1 decimal (68.1 kg), kg/lb and cm/ft toggles. |
| | Calorie estimate per session | 2 | Low | Use Apple's active energy where available; fallback to HR + MET formulas. |
| **iPhone** | Dynamic Island + Lock Screen Live Activity: rest countdown, current set, +30 s / skip buttons | 1 | Medium | Phone is usually locked in a pocket between sets, so this is how the rest timer works before the Watch app exists (§4). |
| **Apple Watch** | Track rest periods / rest timer | 2 | Low | Set-complete tap on watch starts timer; HR recovery as a signal. |
| | Rep counting | 2–3 | **High** | No Apple API for this. Needs CoreMotion data + your own model (see §4). |
| **Gym & equipment** | Pick your gym; know its equipment | 3 | Medium | Public data on gym equipment is thin; crowdsource + scanning instead (see §4). |
| | Identify machines from photos | 3 | High | Good ML project; plan adapts to what's available. |
| **Science layer** | Anatomy / physiology knowledge (fatigue, rest intervals, recovery) | 1→3 | Medium | Curated, cited knowledge base, not live scraping (see §4). |
| **Premium** | AI nutrition coach (background, cuisine, timing around workouts) | 4 | Medium | LLM-backed chat with strong safety guardrails. |
| **Experimental** | Body-progress forecast visuals | 5 | **High** | Avatar-based, not photo-morphing, at first (see §5). |
| | Face-based mood/tiredness detection (beta) | 5 | Medium | Opt-in, on-device only (see §5). |

### 2a. Serving all levels: experience tiers

One plan engine, three sets of defaults chosen at onboarding (and re-checked on the inactivity flow):

| | **Beginner** | **Intermediate** | **Athlete (lifts + sport)** |
|---|---|---|---|
| Plan structure | Full-body, 2–3×/week, mostly machines + simple free weights | Splits (upper/lower, PPL), 3–5×/week | Built around usual sport days, adjusted daily to what actually happened; strength/power focus, lower volume in-season |
| Progression | Add reps, then weight; conservative | Double progression, periodised blocks | Planned around match days and season phase |
| Guidance | Machine how-tos, form cues, "what is this?" help | Minimal; focus on numbers and trends | Fatigue management, sport-day warnings |
| Check-in weight | Soreness, energy | Sleep, HRV, soreness | Sport load today/tomorrow is the biggest input |

**Risk:** "for everyone" can make messaging vague. Keep the product for all tiers, but pick one tier to lead marketing and the TestFlight cohort. Athletes-who-lift is the most distinctive, because no mainstream app plans around your football/hockey schedule.

---

## 3. Phased roadmap

### Phase 0 — Foundations (1–2 weeks)
- Decide stack (proposal below), set up repo structure, CI, TestFlight.
- Design system: the "futuristic" look. Pick a direction early (dark UI, glow/neon accents, data-dense HUD-style screens, motion) and build a few hero screens in Figma before coding.
- Data model: `User`, `Profile` (body metrics, goals), `CheckIn`, `Gym`, `Equipment`, `Exercise`, `ExercisePreference` (rating + split days), `Plan`, `Session`, `Set`.

### Phase 1 — MVP: personalised plan + logging (the App Store v1)

**In v1:**
- Onboarding: goals, experience tier, weekly schedule, usual sports days (stored as a guess, not a fixed rule), season phase for athletes (off / pre / in-season), gym access (full gym / home / limited: picked from a checklist), body metrics.
- HealthKit read (weight, height, HR, resting HR, HRV, sleep, workouts) + confirm/edit screen. App fully usable if the user declines HealthKit.
- Daily check-in → **readiness score** (simple weighted formula first: sleep, soreness, HRV vs baseline, sport done today: confirmed or asked, never assumed from the schedule).
- **Adjustment reasons:** every change the engine makes to a session shows a one-line reason on the workout briefing and on the affected exercise ("Lighter legs today: you played football this morning"). Required for v1: it's what makes the app visibly adaptive (§1a). Templates live in the rules file.
- Plan generator v1: **rules-based**, driven by goal, tier, confirmed sport today, likely sport in the next days, readiness and available equipment. Rules come from the curated science base: [content/rules](content/rules/README.md) (sets/reps/rest per tier and goal, progression, readiness, sport, return-after-break and deload rules). Unit-tested.
- Workout player: exercise cards with how-to guidance, set logging, rest timer, progression (add weight/reps when targets are hit), and a one-tap rating the first time you do an exercise. Favourites are more likely to come back on the same split day.
- **Live Activity:** the workout appears in the Dynamic Island and on the Lock Screen. While resting it shows a countdown and the next set; while lifting it shows the current set target. Buttons for +30 s and skip rest.
- Progress screen: volume, strength trends, body-metric history.
- Inactivity re-check flow. Quote of the day.
- Account, sync and data export/delete.

**Not in v1 (on purpose):** Watch app, photo equipment scanning, rep counting, AI chat, body forecast, face mood. Each ships later only if v1 retains users.

**Launch requirements:**
- **App Store review:** HealthKit purpose strings and a privacy policy; no medical/diagnostic claims; HealthKit data never used for ads or sold; fitness disclaimer ("consult a professional…").
- **Privacy:** UK GDPR consent flow for health data, privacy policy, data deletion in-app (Apple requires account deletion if accounts exist).
- **Quality:** crash reporting, analytics on the core funnel (onboarding → first workout → week-2 return), offline logging.
- **Beta:** TestFlight with 20–50 real users across all three tiers before launch.

**v1 success metric:** % of users who complete 3+ workouts in their first 2 weeks.

### Phase 2 — Apple Watch
- watchOS companion: current exercise, log set, rest timer, live HR.
- Calories per session.
- Start collecting labelled motion data (with consent) to train rep counting later.

### Phase 3 — Gym awareness + ML
- Gym search (Google Places / MapKit for locations).
- Equipment list per gym: user-tagged + photo scanning. Plan only uses what's there.
- Equipment recognition model (on-device, Core ML).
- Rep counting model from Phase 2 data.
- Plan generator v2: rules + learned adjustments from the user's history.

### Phase 4 — Premium
- AI nutrition coach chat (subscription via StoreKit).
- Meal suggestions timed around sessions, based on cuisine/background, budget, allergies.

### Phase 5 — Experimental / beta
- Body-forecast visualisation.
- Mood/tiredness from face, opt-in beta, with a feedback loop.

---

## 4. How to tackle the hard parts

### Equipment recognition (and your NN learning goal)
Split this into two tracks so the learning doesn't block the product:
- **Learning track:** build a small CNN from scratch (PyTorch) on a few equipment classes. Great for understanding; unlikely to beat pretrained models.
- **Product track:** fine-tune a pretrained detector (e.g. YOLO family, or Apple Create ML object detection) and export to Core ML for on-device use. Start with existing gym-equipment datasets (Roboflow Universe has several) plus your own photos from local gyms.
- Start with ~15–20 common classes (squat rack, bench, cable stack, leg press, smith machine, dumbbells, etc.).

### Gym data from "public sources"
There is no reliable public dataset of which machines are in which gym. Realistic approach:
1. Gym locations from Google Places / MapKit.
2. Equipment from (a) users tagging it, (b) photo scanning, (c) gym websites where available (manually or with permission; check each site's terms before scraping).
3. Crowdsourced data improves as more users join the same gym.

### Anatomy / physiology knowledge
- Don't pull live from the web at runtime. Build a **curated, versioned knowledge base** from reputable sources (ACSM / NSCA position stands, review papers on rest intervals, training volume, recovery, hydration).
- Every rule the app uses should link to its source. Mark claims with weak evidence as such (e.g. "water retention" effects are often overstated).
- Later, an LLM can answer "why?" questions using retrieval over this base, with citations.

### Daily context
- Check-in is a few taps: sleep quality, soreness map (tap muscle groups), energy 1–5, and whether you played sport today.
- Combine with HealthKit (HRV, resting HR, sleep, logged workouts) to adjust volume/intensity and suggest which muscle groups to avoid (e.g. heavy legs after football).

### The sport schedule is a guess, not a fact
Real weeks don't follow the template: matches get cancelled, training moves, people pick up an extra game. So the weekly schedule from onboarding is **never treated as deterministic**. It's a prior: a starting guess that the app always confirms.

**Rule: on every workout day, if Jugg doesn't already know whether you played sport today, it asks before building the session.**

| What Jugg knows | What it does |
|---|---|
| A sport workout is already logged today (HealthKit, or Watch) | Confirms it instead of asking: "Looks like you played football today (70 min). Right?" with an edit option for duration/intensity. |
| You already answered today (earlier check-in) | Uses that answer; doesn't ask again. |
| Nothing logged and no answer yet | **Asks:** "Did you play any sport today?" → if yes: which sport, roughly how long, how hard (easy / normal / hard). |
| You skip the question | Plan treats sport today as **unknown**, not "no": picks a moderate session and avoids heavy work on the muscle groups that sport usually loads. |

How the schedule is still used:
- **Ordering, not answering.** On a usual football day, the sport question appears first and the football option is at the top of the list. The answer is still never pre-filled.
- **Planning ahead stays soft.** "Probably football tomorrow" can shift heavy leg work earlier in the week, but it's re-checked each day and never locks the plan.
- **The schedule learns from answers.** If you keep saying "no football" on Tuesdays, Jugg suggests updating your schedule instead of silently assuming. The schedule is always editable in settings.
- **Sport on non-scheduled days counts too.** The question is asked on every workout day, not only the days in your schedule.

### Dynamic Island rest timer (Live Activity)
**How it works under the hood:**
- Dynamic Island and Lock Screen content is a **Live Activity** (ActivityKit). Its UI lives in a separate **widget extension** (WidgetKit + SwiftUI). It isn't your app running in the background.
- iOS shows a snapshot of that SwiftUI view. Once the phone locks, your app is suspended and **can't tick a timer every second**.
- So the app sends the rest *end time* once, and the countdown is drawn with SwiftUI's timer text. The system animates it without waking your app. This is the key idea: send data, not ticks.
- Buttons (+30 s, skip rest) are **App Intents** (iOS 17+). Tapping one runs a small piece of your code, which updates the activity.
- When rest ends, a **local notification** scheduled for that time gives the sound/haptic, because the app may be asleep.

**What it shows:**

| Presentation | During rest | During a set |
|---|---|---|
| Compact (pill) | Set 3/4 · countdown | Exercise icon · target "60 kg × 8" |
| Minimal (shared with another app) | Countdown ring | Set number |
| Expanded (long-press) | Next set + reason line + countdown + **+30 s** / **Skip** | Exercise, target, workout time |
| Lock Screen | Same as expanded, HUD style | Same as expanded |

**Limits to design around:**
- Dynamic Island needs iPhone 14 Pro or later (all iPhone 15 models onward). Older iPhones still get the Lock Screen version.
- A Live Activity can stay active for up to 8 hours, which is plenty for a workout.
- Its state payload is small (about 4 KB), so send IDs and numbers, not exercise lists.
- Updates from the app only happen while it's running or via an App Intent. Push updates (APNs) aren't needed for v1, because the engine runs on device.

### Rep counting on Apple Watch
- Apple doesn't expose rep counts. Use CoreMotion (accelerometer + gyroscope) at ~50–100 Hz.
- v1: peak detection per exercise type. v2: small classifier/sequence model trained on your own labelled data.
- Only works well for wrist-moving exercises; let the user correct counts quickly.

---

## 5. Ethics, privacy and safety

This app handles health data, and possibly face images. Under UK GDPR, health data is special-category data. Treat this as a design requirement, not an afterthought.

- **Health data:** explicit consent, clear purpose, minimal collection, easy export/delete. Keep HealthKit data on-device where possible.
- **Face mood detection (beta):**
  - Opt-in only, processed **on-device**, images never stored or uploaded.
  - Emotion recognition from faces is scientifically unreliable. Present it as a playful guess, never as fact, and always let the user override.
  - Compare against a simple self-reported mood slider. If the slider is just as useful, that's a valid finding.
- **Body forecast visuals:** risk of body-image harm and false promises.
  - Start with a stylised 3D avatar (parametric body model) that changes with projected weight/body-fat ranges, not edits of the user's photo.
  - Show ranges and uncertainty, not a single "this is you in 12 weeks".
  - Avoid in-app extreme deficit or extreme leanness targets.
- **AI nutrition coach:** not medical advice; ask about allergies and conditions; guardrails for disordered-eating signals (no very-low-calorie plans, signpost support); escalate to a professional for medical conditions.

---

## 6. Proposed tech stack

| Layer | Choice | Why |
|---|---|---|
| iOS app | Swift + SwiftUI | Needed for HealthKit, watchOS, Core ML. |
| Live Activity | ActivityKit + WidgetKit extension + App Intents (iOS 17+) | Dynamic Island and Lock Screen rest timer with buttons. |
| Watch | watchOS + WatchConnectivity + CoreMotion + HealthKit workout sessions | Rep/rest tracking, live HR. |
| On-device ML | Core ML (Create ML or PyTorch → coremltools) | Privacy, offline use. |
| Backend | Supabase (Postgres + auth + storage) to start | Quick to stand up; move to a custom API (e.g. FastAPI) when needed. |
| ML training | Python, PyTorch, Jupyter | Your NN learning track and model training. |
| AI chat | Hosted LLM API (e.g. Claude) behind your backend | Keep API keys server-side; log prompts safely. |
| Payments | StoreKit 2 | Premium subscription. |

### 6a. Visual direction: sci-fi HUD

- **Palette:** near-black background (#07090C-ish), one primary glow accent (electric cyan) plus one warning accent (amber/red) for fatigue and readiness alerts. Avoid rainbow neon: one accent reads as premium, five reads as a toy.
- **Type:** a condensed or monospace display face for numbers (weights, reps, HR, timers) and a clean sans for body text. Numbers are the hero.
- **Components:** thin-line panels with corner brackets, segmented ring gauges (readiness, rest timer), live sparklines (HR), scan-line or grid textures used sparingly.
- **Motion:** boot-up/scan animations on check-in and workout start; counters that tick up; haptics on set complete. Respect Reduce Motion.
- **Body map:** a wireframe muscle model for the soreness check-in and muscle-group targeting. It becomes the base for the Phase 5 avatar forecast.
- **Legibility in the gym:** high contrast, large tap targets, readable mid-set with sweaty hands and from arm's length. The HUD look must never cost readability.
- **References to collect:** game HUDs, Iron Man / sci-fi film UI, F1 telemetry overlays. Build a moodboard before Figma.

---

## 7. Open questions

1. **Lead tier for launch marketing:** recommendation is athletes who lift (§2a). Agree?
2. **Monetisation timing:** free v1 with premium from Phase 4, or a paid tier (e.g. advanced analytics) at launch?
3. **Android:** out of scope until iOS proves retention?
4. **Exercise content:** film your own how-to clips, license a library, or use animated 3D/wireframe models (fits the HUD style)?
5. **Launch target date:** this sets how big Phase 1 can be.

---

## 7a. Build approach: learning-first

Jugg is also a learning project. The build follows the rules in [CLAUDE.md](CLAUDE.md):
- **You write the code.** Claude explains the "why" (how a framework works under the hood), breaks work into small milestones, reviews your code and guides debugging with questions. Claude doesn't write full functions or fixes.
- **One milestone at a time.** Each roadmap step becomes a chain of small milestones (e.g. "model a `Set` in SwiftData" → "log one set" → "start a rest timer" → "show it in a Live Activity"). Finish and understand one before moving on.
- **Swift is new ground.** Your background is Python, SQL, JS and React; Jugg's app is Swift and SwiftUI. Useful bridges: SwiftUI views ≈ React components, `@State` ≈ `useState`, SwiftData models ≈ ORM classes, Swift optionals ≈ explicit null handling. Expect the first milestones to be slower, and that's the point.
- **Planning docs are the exception.** Docs like this plan, the architecture and the rules content can still be drafted together; the "you write it" rule is for code.

---

## 8. Suggested next steps

1. Answer the open questions above.
2. Moodboard + sketch the 5 hero screens in the HUD style: onboarding, check-in, today's workout, workout player, progress.
3. ~~Rules table with sources~~ done: [content/rules](content/rules/README.md). Next: the exercise library (each exercise's class, muscles, equipment, how-to).
4. Scaffold the SwiftUI app + Supabase project (see [ARCHITECTURE.md](ARCHITECTURE.md)), following the build approach below.
5. Draft the privacy policy and HealthKit consent copy early; they shape onboarding.
6. In parallel, start the NN learning track in a separate `ml/` folder.
