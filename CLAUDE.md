# Auto-War

iOS game automation bot for Last War: Survival Game. Claude Code is the bot.

## Architecture

Claude Code plays the game by:
1. Running `uv run python scripts/screenshot.py` to capture the device screen
2. Reading the screenshot with the Read tool (native vision)
3. Deciding what to do based on the `/play` skill and strategy docs
4. Running `uv run python scripts/tap.py x y` or `uv run python scripts/swipe.py ...` to act
5. Verifying with another screenshot

## Key files

- `docs/SPEC.md` — full specification
- `.claude/skills/play/SKILL.md` — the game-playing skill
- `docs/strategy/` — F2P strategy reference docs
- `scripts/` — Python device control scripts (pymobiledevice3)

## Device

- iPhone "Batman" (UDID: 00008110-000C3DC90C7A801E)
- Connected via USB
- Requires Developer Mode + developer disk image mounted

## Rules

- **NEVER** spend real money in-game
- **NEVER** tap purchase/buy buttons
- All scripts run via `uv run python scripts/<name>.py`
