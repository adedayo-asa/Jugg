# Jugg — Architecture

_Draft 1 · 11 Dec 2026 · companion to [PLAN.md](PLAN.md)_

Diagrams are Mermaid: they render on GitHub and in most Markdown previews.
Phase tags (**P1**–**P5**) match the roadmap in PLAN.md.

## 1. System overview

```mermaid
flowchart LR
    subgraph Devices["User devices"]
        direction TB
        subgraph iPhone["iPhone app · Swift + SwiftUI"]
            UI["HUD UI<br/>SwiftUI + Swift Charts"]
            Engine["Plan engine (rules)<br/>Swift package · P1"]
            Readiness["Readiness scorer<br/>P1"]
            Store["Local store<br/>SwiftData · offline-first"]
            HK["HealthKit bridge<br/>P1"]
            Vision["On-device ML<br/>Core ML + Vision<br/>equipment P3 · mood P5"]
            LA["Live Activity widget extension<br/>ActivityKit + WidgetKit + App Intents<br/>Dynamic Island + Lock Screen · P1"]
        end
        subgraph Watch["Apple Watch · watchOS"]
            WUI["Workout UI + rest timer<br/>P2"]
            Motion["CoreMotion<br/>rep counting P3"]
            WSession["HKWorkoutSession<br/>live HR + calories P2"]
        end
    end

    subgraph Apple["Apple services"]
        Health[("Apple Health")]
        StoreKit["StoreKit 2<br/>subscriptions P4"]
        Maps["MapKit / Places<br/>gym search P3"]
    end

    subgraph Backend["Backend · Supabase"]
        Auth["Auth<br/>Sign in with Apple"]
        DB[("Postgres<br/>users, plans, sessions,<br/>gyms, equipment")]
        Files[("Storage<br/>exercise media")]
        Edge["Edge Functions<br/>sync, AI proxy, quotes"]
    end

    subgraph External["External services"]
        LLM["LLM API<br/>nutrition coach P4"]
        Analytics["Analytics + crash reporting"]
    end

    subgraph ML["Offline ML pipeline · Python"]
        Data[("Datasets<br/>Roboflow + own photos<br/>+ consented motion data")]
        Train["PyTorch training<br/>+ from-scratch NN track"]
        Export["coremltools export"]
    end

    Knowledge[("Curated science base<br/>versioned JSON, cited")]

    UI --- Engine
    UI -->|"rest end time, set target"| LA
    LA -->|"+30 s / skip (App Intent)"| UI
    Engine --- Readiness
    Engine --- Store
    Readiness --- HK
    HK <--> Health
    WSession --> Health
    WUI <-->|"WatchConnectivity"| UI
    Motion --> WUI
    Store <-->|"sync"| Edge
    UI --> Auth
    Edge --- DB
    Edge --- Files
    Edge -->|"server-side key"| LLM
    UI --> StoreKit
    UI --> Maps
    UI --> Analytics
    Knowledge -->|"bundled rules"| Engine
    Data --> Train --> Export -->|".mlmodel"| Vision
    Export -->|".mlmodel"| Motion
    Vision --> Engine
```

**Key choices**
- **Offline-first.** Plans and logging work in a basement gym with no signal. SwiftData is the source of truth on device; Supabase syncs in the background.
- **The plan engine runs on device** as a pure Swift package. It's deterministic, unit-testable, fast, and keeps health data local.
- **Health data stays local where possible.** Only derived values the user agrees to sync (e.g. readiness score, logged sets) go to the backend. Raw HealthKit data is never uploaded for ads or analytics.
- **ML is trained offline, inferred on device.** Python/PyTorch for training, Core ML for inference. No camera images leave the phone.
- **The rest timer is data, not ticks.** The app sends the Live Activity an end time once, and iOS draws the countdown in the Dynamic Island while the app sleeps.
- **LLM calls go through an Edge Function** so the API key never ships in the app, and prompts can be filtered and rate-limited.

---

## 2. Onboarding flow (P1)

```mermaid
flowchart TD
    A["Open app"] --> B["Sign in with Apple"]
    B --> C["Consent screen<br/>health data, privacy policy"]
    C --> D["Goals + experience tier<br/>beginner / intermediate / athlete"]
    D --> E["Weekly schedule + usual sports days<br/>e.g. football Tue/Thu<br/>stored as a guess, confirmed daily"]
    E --> F["Gym access<br/>full / home / limited checklist"]
    F --> G{"Connect Apple Health?"}
    G -->|"Yes"| H["Read weight, height, HR, HRV, sleep"]
    H --> I["Confirm screen<br/>68.1 kg ✎ · units kg/lb"]
    G -->|"No"| J["Manual body metrics"]
    I --> K["Plan engine builds first block"]
    J --> K
    K --> L["HUD reveal: your plan"]
```

---

## 3. Daily session flow: check-in → plan → workout (P1, Watch in P2)

The weekly sport schedule is **not deterministic**. It only orders the options and informs planning ahead. Whether you played sport today is always confirmed from logged data or asked (see PLAN.md §4).

```mermaid
sequenceDiagram
    actor U as User
    participant App as iPhone app
    participant HK as HealthKit
    participant RE as Readiness scorer
    participant PE as Plan engine
    participant LA as Live Activity<br/>(Dynamic Island + Lock Screen)
    participant W as Apple Watch
    participant DB as Supabase

    U->>App: Open before workout
    App->>HK: Sleep, resting HR, HRV, today's workouts
    HK-->>App: Health samples
    alt Sport workout already logged today
        App->>U: Confirm "Looks like you played football (70 min). Right?"
        U-->>App: Yes / edit duration and intensity
    else Already answered today
        App->>App: Reuse today's answer
    else Not known yet
        App->>U: Ask "Did you play any sport today?"<br/>(usual sport listed first, nothing pre-filled)
        U-->>App: Sport, duration, intensity / No / Skip (= unknown)
    end
    App->>U: Rest of check-in (soreness map, energy)
    U-->>App: Answers
    App->>RE: Health data + check-in + sport today
    RE-->>App: Readiness score + fatigued muscle groups
    App->>PE: Readiness, tier, goal, confirmed sport today,<br/>likely sport next days, equipment, history
    PE-->>App: Today's workout (adjusted volume/intensity)
    App->>App: If answers keep contradicting the schedule,<br/>suggest updating it
    App->>U: Quote of the day + workout briefing
    App->>W: Start session (WatchConnectivity)
    App->>LA: Start Live Activity (exercise, set 1 target)
    loop Each set
        W->>W: HKWorkoutSession: live HR
        U->>W: Tap set complete (reps auto-counted from P3)
        W-->>App: Set data
        W->>U: Rest timer + haptic when ready
        App->>LA: Update: resting, ends at time T, next set target
        App->>App: Schedule local notification at T
        LA->>U: Countdown drawn by the system (app can sleep)
        opt User taps +30 s or Skip
            U->>LA: App Intent
            LA->>App: New end time / rest over
        end
        opt Last set of an exercise done for the first time (max 2 asks per session)
            App->>U: "First time doing this. How did you find it?"<br/>Love it / It's fine / Not for me
            U-->>App: Rating (saved with today's split day)
        end
    end
    App->>LA: End Live Activity (brief summary, then dismiss)
    W->>HK: Save workout, active calories
    App->>PE: Log results → progression update<br/>+ exercise ratings (favourites weighted ×4 on this split day)
    App->>DB: Background sync
    App->>U: Session summary (volume, PRs, calories)<br/>+ any first-time exercises not yet rated
```

---

## 4. Return-after-absence flow (P1)

```mermaid
flowchart LR
    A["App opened"] --> B{"Inactive > 14 days?"}
    B -->|"No"| C["Normal check-in"]
    B -->|"Yes"| D["Welcome back check<br/>weight, goals, fitness level, injuries"]
    D --> E["Re-read HealthKit + confirm"]
    E --> F["Plan engine: deload / re-entry block"]
    F --> C
```

---

## 5. Gym equipment flow (P3)

```mermaid
flowchart TD
    A["Search gym<br/>MapKit / Places"] --> B{"Gym already in Jugg?"}
    B -->|"Yes"| C["Load crowdsourced equipment list"]
    B -->|"No"| D["Create gym record"]
    D --> E["Scan room with camera"]
    C --> F{"List looks right?"}
    F -->|"Missing items"| E
    E --> G["Core ML detector on device<br/>squat rack, cable stack, leg press..."]
    G --> H["User confirms / corrects tags"]
    H --> I[("Supabase: gym equipment<br/>tags only, no photos")]
    F -->|"Yes"| J["Plan engine filters exercises<br/>to available equipment"]
    I --> J
    H -.->|"opt-in labelled crops"| K["ML dataset for retraining"]
```

---

## 6. AI nutrition coach (P4, premium)

```mermaid
sequenceDiagram
    actor U as User
    participant App as iPhone app
    participant SK as StoreKit 2
    participant EF as Edge Function (AI proxy)
    participant LLM as LLM API

    U->>App: Open Nutrition coach
    App->>SK: Check subscription entitlement
    SK-->>App: Active
    App->>U: Intro chat: where you're from, usual foods, allergies, budget
    U->>App: Message
    App->>EF: Message + profile summary + today's workout times
    EF->>EF: Auth, rate limit, safety filters
    EF->>LLM: System prompt (guardrails) + context
    LLM-->>EF: Reply
    EF->>EF: Check for unsafe advice (very low calorie, ED signals)
    EF-->>App: Reply (or safe fallback + support signposting)
    App->>U: Meal suggestions timed around workout
```

---

## 7. Experimental features (P5)

```mermaid
flowchart LR
    subgraph Forecast["Body forecast"]
        A1["Logged training + body metrics"] --> A2["Projection model<br/>ranges, not single value"]
        A2 --> A3["Parametric 3D avatar<br/>SceneKit / RealityKit"]
        A3 --> A4["HUD view: likely range at 12 weeks"]
    end
    subgraph Mood["Mood beta · opt-in"]
        B1["Front camera frame"] --> B2["Vision + Core ML<br/>on device only"]
        B2 --> B3["Playful guess: tired / energised"]
        B3 --> B4["User confirms or overrides"]
        B4 --> B5["Feeds readiness weight<br/>+ beta feedback"]
        B1 -.->|"never stored or uploaded"| X["Discarded"]
    end
```

---

## 8. Tech by layer

| Layer | Technology | Phase |
|---|---|---|
| iPhone UI | Swift, SwiftUI, Swift Charts | P1 |
| Local data | SwiftData | P1 |
| Plan engine + readiness | Pure Swift package, XCTest | P1 |
| Health | HealthKit | P1 |
| Auth | Sign in with Apple via Supabase Auth | P1 |
| Backend | Supabase: Postgres, Storage, Edge Functions (TypeScript/Deno) | P1 |
| Analytics / crashes | e.g. TelemetryDeck + Sentry/Crashlytics | P1 |
| Live Activity | ActivityKit, WidgetKit extension, App Intents (iOS 17+), local notifications | P1 |
| Watch | watchOS, HKWorkoutSession, WatchConnectivity | P2 |
| Rep counting | CoreMotion + Core ML (trained in PyTorch) | P3 |
| Gym search | MapKit (or Google Places API) | P3 |
| Equipment detection | YOLO-family fine-tune → coremltools → Core ML + Vision | P3 |
| Payments | StoreKit 2 | P4 |
| AI coach | LLM API (e.g. Claude) behind Edge Function | P4 |
| Avatar | RealityKit / SceneKit, parametric body model | P5 |
| ML training | Python, PyTorch, Jupyter, Roboflow datasets | P3+ |
