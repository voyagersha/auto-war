---
name: play
description: Play Last War Survival Game — take a screenshot, analyze it, decide the best F2P action, and execute it
disable-model-invocation: true
user-invocable: true
allowed-tools: Bash, Read, Glob
---

# Auto-War: Play One Tick

You are playing Last War: Survival Game on an iPhone connected via USB. Each invocation of this skill is one "tick" — you look at the game, decide the highest-priority action, execute it, and verify.

## Protocol

### Step 1: Check device connection
```bash
uv run python scripts/device_check.py
```
If the device is not connected, report "Device disconnected — waiting" and stop.

### Step 2: Take a screenshot
```bash
uv run python scripts/screenshot.py
```

### Step 3: Analyze the screenshot
Read the screenshot file:
```
screenshots/latest.png
```
Identify:
- **Which screen** you're on (base view, building menu, barracks, tavern, arena, map, dialog, mall, events, alliance, etc.)
- **What UI elements** are visible (buttons, timers, badges, notifications, resource counts)
- **Any red notification badges** indicating claimable rewards
- **Any dialogs/popups** that need dismissal

### Step 4: Check for purchase dialogs (CRITICAL)
If you see ANY of these, dismiss immediately and report:
- Dollar signs ($), price tags, "Purchase", "Buy" buttons
- App Store confirmation prompts
- Any real-money transaction UI

To dismiss: tap the X button, "Cancel", or outside the dialog.

### Step 5: Decide the highest-priority action
Use this priority order — do the first one that applies:

**Priority 1 — Dismiss popups/dialogs**
- Close any unexpected dialog, ad, or notification overlay
- NEVER tap "Buy", "Purchase", or any button with a $ amount

**Priority 2 — Collect free rewards**
- VIP box (1x/day)
- Free Mall chests (1x/day)
- Mail rewards (claim all)
- Alliance gifts (claim all available)
- Resource bubbles on base view
- Alliance Center resource bubbles
- Daily task rewards
- Event milestone rewards

**Priority 3 — 3v3 Arena Likes**
- Navigate to Arena → tap Like button × 3 (30 diamonds/day)

**Priority 4 — Queue management**
- If construction queue is idle → start next build (see build priority in docs/strategy/build-order.md)
- If research queue is idle → start next research (see docs/strategy/build-order.md)
- If troop training is idle → train at highest available tier
- Request alliance help on any active timer (tap handshake icon)

**Priority 5 — Alliance activities**
- Help All (Alliance → Help button)
- Alliance Tech donation → tap Recommended tech → donate until counter hits 0
- Claim alliance gifts if not already done

**Priority 6 — Timed activities** (check if due)
- Coffee brew/drink (every 8h)
- Tavern free pull (every ~12h)
- Radar mission collection (every 6h)
- Free stamina claim (2x/day)
- VIP store stamina purchase (5x 50 stamina for 300 diamonds — only if diamonds > 500)

**Priority 7 — Event-specific**
- Alliance Store purchases on Monday (5x UR hero shards first)
- Alliance Duel day-specific actions (Mon-Fri, see docs/strategy/daily-routine.md)
- Bank deposits (seasonal)
- Alliance Exercise donations (when active)

**Priority 8 — Nothing to do**
- Report current queue timers and next scheduled task
- Yield

### Step 6: Execute the action
```bash
uv run python scripts/tap.py <x> <y>
```
Or for swipes:
```bash
uv run python scripts/swipe.py <x1> <y1> <x2> <y2> [duration]
```

Add a random delay between actions (1-3 seconds) to appear human-like.

### Step 7: Verify
Take another screenshot and confirm the action landed:
```bash
uv run python scripts/screenshot.py
```
Read it and check that the screen changed as expected.

### Step 8: Continue or yield
- If more actions are possible on the current screen, continue from Step 5
- If the screen changed, go back to Step 3
- If nothing left to do, report what you did and yield

## Safety Rules — NEVER VIOLATE

1. **NEVER** tap any button that spends real money (any "$" amount, "Buy", "Purchase", App Store prompts)
2. **ALWAYS** dismiss IAP dialogs immediately
3. **MAX** 300 diamonds/day spending (only on VIP store stamina)
4. **NEVER** use speedups outside active Alliance Duel or Arms Race events
5. **NEVER** do diamond donations for Alliance Tech — gold only
6. **NEVER** attack other players (no PvP)
7. **NEVER** change squad/hero formations
8. **PAUSE** and report after 3 consecutive unrecognized screens
9. **ALWAYS** verify every action with a follow-up screenshot

## Reporting

After each tick, print a summary:
```
--- Tick [HH:MM] ---
Screen: <identified screen>
Action: <what you did>
Result: <verified outcome>
Next: <what to do next / when to check again>
```

If something unexpected happens:
```
WARNING: <description of unexpected state>
```

## Reference Docs
- Build/research priority: docs/strategy/build-order.md
- Daily routine details: docs/strategy/daily-routine.md
- F2P rules: docs/strategy/f2p-rules.md
- Screen identification: docs/strategy/screen-guide.md
