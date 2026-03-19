# Auto-War: Last War Survival Bot — Specification

## 1. Overview

**Auto-War** automates playing *Last War: Survival Game* on a physical iPhone via USB. **Claude Code is the bot** — it runs in a terminal, takes screenshots, sees the game through its native vision, decides what to do based on F2P strategy, and executes taps/swipes. No separate AI service or API calls.

### Goals
- Automate repetitive daily tasks in Last War to maximize F2P progression
- Zero real money spent — strict $0 constraint enforced by Claude Code's decision-making
- Runs as a Claude Code session in a terminal window using a custom skill
- Safe by default — never act on unrecognized game states, never tap purchase buttons

### Non-Goals
- PvP combat automation (too risky — troop loss from bad decisions)
- Account creation or multi-account management
- Bypassing game anti-cheat (we simulate human-like taps, not memory hacking)
- Real money transactions of any kind

### Current Game State
- **HQ Level**: Upgrading to 10 (in progress)
- **Account age**: ~2 days
- **Spending**: $0 (strict F2P)

---

## 2. System Architecture

```
┌─────────────┐     USB      ┌───────────────────────────────┐
│   iPhone    │◄────────────►│        Mac Host                │
│  "Batman"   │              │                               │
│             │  screenshot  │   Claude Code (terminal)      │
│  Last War   │─────────────►│     │                         │
│  (running)  │              │     ├─ /play skill            │
│             │  tap/swipe   │     │   (game strategy +      │
│             │◄─────────────│     │    decision logic)      │
└─────────────┘              │     │                         │
                             │     ├─ Bash → scripts/        │
                             │     │   (device control)      │
                             │     │                         │
                             │     └─ Read → screenshot.png  │
                             │         (native vision)       │
                             └───────────────────────────────┘
```

### How It Works

**Claude Code is the AI brain.** No external API calls. No separate Python process doing vision analysis. Claude Code itself:

1. Runs `python scripts/screenshot.py` via Bash → captures PNG from device
2. Reads the PNG via its Read tool → sees the game screen natively
3. Analyzes what's on screen using its own vision + the F2P strategy in the skill
4. Decides the next action (tap, swipe, wait, navigate)
5. Runs `python scripts/tap.py x y` or `python scripts/swipe.py x1 y1 x2 y2` via Bash
6. Takes a verification screenshot to confirm the action landed
7. Reports what it did to the terminal
8. Sleeps until next tick

### Runtime Model

```
# Launch: open a terminal, cd to auto-war, start Claude Code
cd ~/Code/auto-war && claude

# Kick off the bot
/play                    # one-shot: do one sweep of tasks
/loop 5m /play           # continuous: run every 5 minutes
```

- **Claude Code session** = the entire runtime. the user leaves it open in a terminal.
- **`/play` skill** = the game-playing logic. Each invocation is one "tick."
- **`/loop`** = built-in Claude Code recurring scheduler. Calls `/play` every N minutes.
- **Phone unplugged** = scripts fail gracefully, Claude Code reports "device disconnected" and waits.
- **the user checks in** = reads the terminal output to see what happened.

---

## 3. Device Control

### Target Device
- **Name**: Batman
- **UDID**: `00008110-000C3DC90C7A801E`
- **Connection**: USB (no WiFi — more reliable)
- **OS**: iOS 17+ (assumed)

### Prerequisites
- Developer Mode enabled on device (Settings → Privacy & Security → Developer Mode)
- Developer disk image mounted via `pymobiledevice3 mounter auto-mount`
- Device trusted and paired with host Mac
- `pymobiledevice3` installed (`pip3 install pymobiledevice3`)

### Scripts (thin Python wrappers around pymobiledevice3)

| Script | Purpose | Usage |
|--------|---------|-------|
| `scripts/screenshot.py` | Capture device screen to PNG | `python scripts/screenshot.py` → saves to `screenshots/latest.png` |
| `scripts/tap.py` | Tap at coordinates | `python scripts/tap.py 500 800` |
| `scripts/swipe.py` | Swipe gesture | `python scripts/swipe.py 500 800 500 400 300` (x1 y1 x2 y2 duration_ms) |
| `scripts/device_check.py` | Verify device is connected | Exit code 0 = connected, 1 = disconnected |

These import `pymobiledevice3` directly and are intentionally simple. Claude Code calls them via Bash. All intelligence lives in Claude Code's skill, not in the scripts.

---

## 4. The `/play` Skill

This is the core of auto-war. A Claude Code skill defined at `.claude/skills/play/SKILL.md`.

### What the skill contains

1. **Game context** — what Last War is, what screens look like, what buttons do
2. **F2P strategy** — priority-ordered task list, build order, spending rules
3. **Safety rules** — what to never tap, how to handle purchase dialogs
4. **Action protocol** — step-by-step instructions for how Claude Code should play one tick

### Skill execution flow (per invocation)

```
1. Check device connection          → python scripts/device_check.py
2. Capture screenshot               → python scripts/screenshot.py
3. Read screenshot                  → Read tool (native vision)
4. Identify current screen          → Claude Code analyzes the image
5. Decide highest-priority action   → Based on F2P strategy in skill
6. Execute action                   → python scripts/tap.py or python scripts/swipe.py
7. Wait (randomized 500-2000ms)     → Human-like delay
8. Capture verification screenshot  → Confirm action landed
9. Continue or yield                → If more actions possible on this screen, continue
                                      If screen changed, re-analyze
                                      If nothing to do, report and yield
```

### Supporting reference files

The skill references detailed strategy docs that Claude Code reads as needed:

| File | Contents |
|------|----------|
| `.claude/skills/play/SKILL.md` | Main skill — action protocol, safety rules, decision flow |
| `docs/strategy/f2p-rules.md` | F2P optimization rules, diamond budget, spending priorities |
| `docs/strategy/build-order.md` | Construction and research priority by HQ level |
| `docs/strategy/daily-routine.md` | Full task list organized by frequency and priority tier |
| `docs/strategy/screen-guide.md` | Screen identification guide — what each game screen looks like and key UI elements |

---

## 5. Game Strategy — Automated Routines

### Priority Tiers

**Tier 1 — Daily Non-Negotiables** (every tick)
| Task | Frequency | Action Sequence |
|------|-----------|-----------------|
| Collect VIP Box | 1x/day | Navigate to VIP → tap collect |
| Collect free Mall chests | 1x/day | Mall → free daily chest → claim |
| 3v3 Arena Likes | 1x/day | Arena → tap Like x 3 (30 diamonds) |
| Complete Daily Tasks | Throughout day | Check task list → complete available → claim rewards |
| Claim mail rewards | 2-3x/day | Mail → claim all |
| Collect resource bubbles | Every 1-2h | Tap floating bubbles on base view |

**Tier 2 — Queue Management** (every 30 min)
| Task | Frequency | Action Sequence |
|------|-----------|-----------------|
| Construction queue | Every 30min | If idle → select next upgrade → start build |
| Research queue | Every 30min | If idle → select next research → start |
| Troop training | Every 30min | If idle → train next batch at highest available tier |
| Alliance Help | Every 30min | Alliance → Help All |
| Alliance Gifts | Every 30min | Alliance → Gifts → claim all available |
| Alliance Tech Donation | Daily | Alliance → Tech → tap recommended tech → donate until counter hits 0 |
| Alliance Center Bubbles | Every 1-2h | Tap 3 resource bubbles at Alliance Center building |

**Tier 3 — Timed Activities** (specific intervals)
| Task | Frequency | Action Sequence |
|------|-----------|-----------------|
| Coffee brew/drink | Every 8h | Barista → brew → wait → drink |
| Tavern free pull | Every 12h | Tavern → free recruit → claim hero |
| Radar missions | Every 6h | Radar → collect rewards → start new missions |
| Stamina claim | 2x/day | Claim free stamina → buy VIP store stamina (if diamonds > threshold) |
| Alliance Tech Donation (cooldown) | Every 20min after batch | 25 gold donations per batch, 20-min cooldown, ~30 total/day |

**Tier 4 — Event-Driven** (when active)
| Task | Frequency | Action Sequence |
|------|-----------|-----------------|
| Bank deposits | 3x/day (seasonal) | Bank → deposit CrystalGold |
| Event reward claims | Periodic | Events tab → claim completed milestones |
| Alliance Store (weekly) | Monday | Alliance Store → buy 5x UR hero shards (15k pts) → drone parts if points allow |
| Alliance Exercise donations | Every 2-3 days | Alliance Exercise → donate Construction Parts (up to 500 for +25% dmg bonus, +500 contribution per donation) |
| Alliance Duel Days 1-5 | Mon-Fri | Use speedups/resources matching daily theme (see Alliance Duel section below) |

> **Note — High Noon**: Real-time side-scrolling zombie shooter minigame. Deferred — needs investigation.

**Tier 5 — NOT Automated** (too risky or complex)
| Task | Reason |
|------|--------|
| PvP attacks | Risk of troop loss from bad matchups |
| Alliance Duel Day 6 (Enemy Buster) | Saturday PvP — troop loss, target selection needs judgment |
| Diamond spending beyond stamina | F2P budget discipline |
| Zombie Siege wave strategy | Real-time coordination, reinforcement decisions |
| Squad/hero formation changes | Strategic decisions for the player |
| Gear crafting decisions | Resource allocation judgment call |
| Capitol Conquest | PvP alliance warfare — needs human coordination |

### Alliance System — Detailed Breakdown

**Alliance Help**
- Each help reduces the greater of 0.5% remaining time or 1 minute
- "Help All" button handles all pending requests in one tap
- Also request help after starting any timer (tap handshake icon)

**Alliance Gifts**
- **Regular**: generated when alliance members kill Doom Elites (free for all to claim)
- **Premium**: generated when someone buys a real-money pack (free for all to claim)
- Gifts expire — must be claimed regularly
- "Receive All" button available at Alliance Gift Level 15

**Alliance Tech Donation**
- 25 gold donations per batch → 20-min cooldown → repeat (~30 gold donations/day)
- Always donate to the **Recommended** tech (marked by leader) for +20% contribution bonus
- Earns Alliance Contribution Points → spendable in Alliance Store
- Tech priority: Construction Speed → Resource Production → Gathering Speed → War techs
- Diamond donations exist (up to 50/day) but skip for F2P — escalating cost not worth it

**Alliance Store (Weekly Reset — Monday)**
- **#1 Priority**: 5x Universal UR Hero the userrds (15,000 pts) — buy every week without exception
- **#2 Priority**: Drone Parts + Component Chests (30,000 pts) — once drone system unlocks
- **AVOID**: Resource chests (terrible ROI), speedups (bad trade)
- Shields and teleporters only when situationally needed

**Alliance Exercise (Marshal's Guard) — Every 2-3 Days**
- Donation phase: donate Construction Parts for damage bonus and contribution points
- Battle phase: auto-rally fills open spots after 30 seconds with strongest squad
- Keep auto-rally enabled at all times (Alliance Tech unlock)

**Alliance Duel (Mon-Sat, Sunday off)**

| Day | Theme | Automatable Actions |
|-----|-------|-------------------|
| Mon (Day 1) | Radar Training | Spend stamina, run radar missions, spend Hero EXP |
| Tue (Day 2) | Building & Construction | Use construction speedups, finalize staged buildings |
| Wed (Day 3) | Technology Research | Use research speedups, open Valor Badge chests |
| Thu (Day 4) | Hero Progression | Use hero shards, spend EXP, recruitment pulls |
| Fri (Day 5) | Total Mobilization | ALL speedups count, **4x training multiplier** — dump training speedups, use Assembly Line method (train T6 → promote through tiers) |
| Sat (Day 6) | Enemy Buster (PvP) | **NOT automated** — requires target selection, troop risk assessment, shield management |

- 5-minute countdown after daily reset before scoring begins
- Hold speedups/resources for matching duel days — never use outside event windows

### Safety Rules (enforced by skill instructions)

These are instructions baked into the `/play` skill that Claude Code must always follow:

- **NEVER** tap any button that triggers a real-money purchase (any "$" amount, "Buy", "Purchase", App Store prompts)
- **ALWAYS** dismiss IAP dialogs immediately (tap "X", "Cancel", or outside the dialog)
- **MAX** 300 diamonds/day spending (only on stamina from VIP store)
- **NEVER** use speedups outside active events (Arms Race, Alliance Duel) — hold for matching duel day themes
- **NEVER** do diamond donations for Alliance Tech — gold donations only
- **ALWAYS** donate to the Recommended alliance tech (marked by leader)
- **ALWAYS** buy 5x UR hero shards from Alliance Store on Mondays (if points available)
- **PAUSE** after 3 consecutive unrecognized screens — report to terminal and wait
- **RANDOMIZE** tap delays between 500-2000ms
- **VERIFY** every action with a follow-up screenshot

### Build Priority Order (HQ 10+)
1. Headquarters (always #1)
2. Barracks (troop capacity)
3. Tech Center (unlock research)
4. Hospital (troop preservation)
5. Drill Ground (troop housing)
6. Material Workshop (up to 5)
7. Resource buildings (Farmland, Iron Mine, Gold Mine)
8. Alliance Center
9. Everything else

### Research Priority Order
1. Construction Speed nodes
2. Research Speed nodes
3. Troop training speed
4. Resource production
5. Combat stats (when needed for progression gates)

---

## 6. Project Structure

```
auto-war/
├── .claude/
│   └── skills/
│       └── play/
│           └── SKILL.md           # The game-playing skill (core of the bot)
├── docs/
│   ├── SPEC.md                    # This file
│   └── strategy/
│       ├── f2p-rules.md           # F2P optimization rules and diamond budget
│       ├── build-order.md         # Construction/research priority by HQ level
│       ├── daily-routine.md       # Full task list by frequency/priority
│       └── screen-guide.md        # Screen identification reference
├── scripts/
│   ├── screenshot.py              # Capture screenshot from device
│   ├── tap.py                     # Send tap at x,y
│   ├── swipe.py                   # Send swipe gesture
│   └── device_check.py            # Check device connectivity
├── screenshots/                   # Working dir for screenshots (gitignored)
├── logs/                          # Action logs (gitignored)
├── .gitignore
├── pyproject.toml                 # Project config + dependencies
└── uv.lock                       # Locked dependencies (committed)
```

### Setup

```bash
cd ~/Code/auto-war
uv sync                    # Install dependencies from pyproject.toml
```

### What's NOT in the project
- No `vision.py` — Claude Code sees images natively
- No `strategy.py` — strategy lives in skill + docs, not Python
- No `actions.py` — Claude Code decides and executes actions itself
- No `.env` or API keys — Claude Code uses its own model

---

## 7. Logging & Observability

All output goes to the Claude Code terminal. the user reads it when he checks in.

### What Claude Code reports

| Event | Output |
|-------|--------|
| Tick starting | `--- Tick at 14:32 ---` |
| Screen identified | `Screen: base_view` |
| Action taken | `Tapped "Collect" on VIP box (340, 890)` |
| Action verified | `Verified: VIP box collected` |
| Nothing to do | `All queues running, no actions needed. Next check in 5 min.` |
| Purchase detected | `WARNING: Purchase dialog detected! Dismissing immediately.` |
| Unknown screen | `WARNING: Unrecognized screen (3/3). Pausing — please check.` |
| Device disconnected | `Device disconnected. Waiting for reconnection...` |

### Screenshot Retention
- `screenshots/latest.png` — always the most recent capture
- `screenshots/YYYY-MM-DD/HH-MM-SS.png` — archived per tick
- Auto-purge archives older than 7 days

---

## 8. Safety & Risk Mitigation

| Risk | Mitigation |
|------|-----------|
| **Accidental purchase** | Skill instructions forbid tapping purchase buttons. Claude Code's own judgment + explicit rules. |
| **Troop loss from bad PvP** | PvP not in scope. Skill explicitly says "never attack other players." |
| **Anti-bot detection** | Randomized delays (500-2000ms), coordinate jitter (+-5px), natural pauses between ticks. Phone not running 24/7 — only when plugged in. |
| **Device overheating** | 5 min tick interval = phone is mostly idle. Not continuous rapid interaction. |
| **Wrong game state** | Verification screenshot after every action. Pause after 3 unknowns. |
| **Context window** | `/loop` invokes `/play` as fresh ticks. Skill uses `context: fork` to isolate each invocation. No context accumulation across ticks. |
| **Device disconnect** | `device_check.py` at tick start. Graceful message if not connected. |
| **Game update changes UI** | Vision-based, not coordinate-hardcoded. Claude Code adapts to visual changes. Fundamental UI redesigns would need screen-guide.md updates. |

---

## 9. Phased Implementation Plan

### Phase 1: Foundation
- [ ] Install pymobiledevice3, enable Developer Mode, mount disk image
- [ ] Write device control scripts (screenshot, tap, swipe, device-check)
- [ ] Verify: take first screenshot, read it in Claude Code, send first tap
- [ ] Create skeleton `/play` skill

### Phase 2: Vision + First Actions
- [ ] Write screen-guide.md with screen identification reference
- [ ] Claude Code can reliably identify base view, building menus, dialogs
- [ ] Implement Tier 1 tasks: VIP box, mall chests, arena likes, mail
- [ ] Safety: purchase dialog detection and dismissal working

### Phase 3: Queue Management
- [ ] Tier 2: construction, research, training queue checks
- [ ] Build priority logic in skill
- [ ] Alliance help automation

### Phase 4: Full Daily Routine
- [ ] Tier 3: coffee, tavern, radar, stamina
- [ ] Tier 4: event participation (bank deposits, event rewards)
- [ ] `/loop` integration — continuous operation validated
- [ ] Comprehensive screen-guide.md with all game screens

### Phase 5: Polish
- [ ] Error recovery (app crashes, unexpected dialogs, device sleep)
- [ ] Screenshot archival and cleanup
- [ ] Tune tick frequency and action timing
- [ ] Investigate High Noon automation feasibility

---

## 10. Design Decisions

| Question | Decision | Rationale |
|----------|----------|-----------|
| **Who is the bot?** | Claude Code itself | No separate process, no API calls, no extra cost. Claude Code has native vision, decision-making, and tool execution. |
| **How does it run?** | `/play` skill + `/loop` | Skill defines one tick. Loop schedules recurring ticks. Standard Claude Code patterns. |
| **Vision system** | Claude Code's native Read tool | Reads PNGs directly. No separate vision API. No Anthropic SDK needed. |
| **Strategy storage** | Markdown docs in repo | Easy to read, edit, version. Claude Code reads them as needed. |
| **Device control** | Python scripts using pymobiledevice3 | Thin, debuggable, callable from Bash tool via `python scripts/X.py`. |
| **High Noon** | Deferred | Real-time minigame — too complex for v1. |
| **Coordinate system** | Absolute pixels | One device (Batman). Simpler to debug. |
| **Offline hours** | Phone-presence-based | Runs when USB connected. Natural quiet hours when the user takes phone. |
| **Notifications** | Claude Code terminal | the user reads the session output. No external notification system. |
| **Context management** | `context: fork` on skill | Each tick is isolated. No context blowup over long runs. |

## 11. Open Questions (Remaining)

- [ ] Does pymobiledevice3 support long-press? (needed for some game interactions)
- [ ] Can we query screen dimensions programmatically?
- [ ] What happens if the device locks? Auto-unlock?
- [ ] What resolution do screenshots come out at on Batman?
- [ ] Battery level detection — pause if low?
- [ ] High Noon — automatable with simple tap patterns? (future)
- [ ] `/loop` task expiry — built-in limit is 3 days. Need restart strategy for longer runs.
