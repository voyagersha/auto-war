"""Send a tap at x,y coordinates to the connected iOS device.

Requires WebDriverAgent (WDA) running on the device.
Uses pymobiledevice3's WDA client — tap is a zero-duration swipe.
"""

import asyncio
import sys

from pymobiledevice3.lockdown import create_using_usbmux
from pymobiledevice3.services.wda import WdaServiceClient

DEVICE_UDID = "00008110-000C3DC90C7A801E"


async def tap(x: int, y: int):
    lockdown = await create_using_usbmux(serial=DEVICE_UDID)
    wda = WdaServiceClient(service_provider=lockdown)
    session_id = await wda.start_session()
    # Tap = swipe with zero duration, same start and end point
    await wda.swipe(start_x=x, start_y=y, end_x=x, end_y=y, duration=0.0, session_id=session_id)
    print(f"Tapped ({x}, {y})")


def main():
    if len(sys.argv) != 3:
        print("Usage: python scripts/tap.py <x> <y>")
        sys.exit(1)
    x, y = int(sys.argv[1]), int(sys.argv[2])
    asyncio.run(tap(x, y))


if __name__ == "__main__":
    main()
