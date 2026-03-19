# Auto-War

Automation bot for Last War: Survival Game on iOS. Claude Code is the bot — it takes screenshots, analyzes the game via native vision, and plays through touch injection.

## How it works

1. Claude Code runs in a terminal with the `/play` skill
2. Python scripts call `pymobiledevice3` for device control (screenshot, tap, swipe)
3. Claude Code reads the screenshot, decides the next action, executes it
4. `/loop 5m /play` runs this continuously

## Setup

```bash
uv sync                    # Install dependencies
```

### Prerequisites

- iPhone connected via USB with Developer Mode enabled
- `pymobiledevice3` developer disk image mounted
- Device trusted and paired

## Usage

```bash
claude                     # Start Claude Code in this project
/play                      # Run one tick
/loop 5m /play             # Run continuously every 5 minutes
```

## Project structure

```
scripts/          Python wrappers around pymobiledevice3
.claude/skills/   Claude Code skill defining game strategy
docs/             Spec and strategy reference docs
```
