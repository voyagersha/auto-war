"""Capture a screenshot from the connected iOS device."""

import asyncio
import sys
from datetime import datetime
from pathlib import Path

from pymobiledevice3.lockdown import create_using_usbmux
from pymobiledevice3.services.screenshot import ScreenshotService

DEVICE_UDID = "00008110-000C3DC90C7A801E"
SCREENSHOTS_DIR = Path(__file__).parent.parent / "screenshots"


async def capture(output_path: Path | None = None) -> Path:
    lockdown = await create_using_usbmux(serial=DEVICE_UDID)
    png_bytes = await ScreenshotService(lockdown=lockdown).take_screenshot()

    SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)

    # Always save as latest.png
    latest = SCREENSHOTS_DIR / "latest.png"
    latest.write_bytes(png_bytes)

    # Also save timestamped copy if no specific path given
    if output_path is None:
        date_dir = SCREENSHOTS_DIR / datetime.now().strftime("%Y-%m-%d")
        date_dir.mkdir(parents=True, exist_ok=True)
        output_path = date_dir / datetime.now().strftime("%H-%M-%S.png")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(png_bytes)
    print(f"Screenshot saved: {output_path}")
    return output_path


def main():
    output = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    asyncio.run(capture(output))


if __name__ == "__main__":
    main()
