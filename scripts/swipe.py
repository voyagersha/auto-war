"""Send a swipe gesture to the connected iOS device.

Requires WebDriverAgent (WDA) running on the device.
"""

import asyncio
import sys

from pymobiledevice3.lockdown import create_using_usbmux
from pymobiledevice3.services.wda import WdaServiceClient

DEVICE_UDID = "00008110-000C3DC90C7A801E"


async def swipe(x1: int, y1: int, x2: int, y2: int, duration: float = 0.3):
    lockdown = await create_using_usbmux(serial=DEVICE_UDID)
    wda = WdaServiceClient(service_provider=lockdown)
    session_id = await wda.start_session()
    await wda.swipe(
        start_x=x1, start_y=y1,
        end_x=x2, end_y=y2,
        duration=duration,
        session_id=session_id,
    )
    print(f"Swiped ({x1},{y1}) -> ({x2},{y2}) over {duration}s")


def main():
    if len(sys.argv) < 5:
        print("Usage: python scripts/swipe.py <x1> <y1> <x2> <y2> [duration_secs]")
        sys.exit(1)
    x1, y1, x2, y2 = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    duration = float(sys.argv[5]) if len(sys.argv) > 5 else 0.3
    asyncio.run(swipe(x1, y1, x2, y2, duration))


if __name__ == "__main__":
    main()
