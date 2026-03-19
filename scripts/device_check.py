"""Check if target device is connected via USB."""

import asyncio
import sys

from pymobiledevice3.usbmux import list_devices

DEVICE_UDID = "00008110-000C3DC90C7A801E"
DEVICE_NAME = "Batman"


async def check() -> bool:
    devices = await list_devices()
    for d in devices:
        if d.serial == DEVICE_UDID:
            print(f"Device '{DEVICE_NAME}' connected via {d.connection_type}")
            return True
    if devices:
        print(f"Device '{DEVICE_NAME}' not found. Connected devices:")
        for d in devices:
            print(f"  - {d.serial} ({d.connection_type})")
    else:
        print("No devices connected.")
    return False


def main():
    connected = asyncio.run(check())
    sys.exit(0 if connected else 1)


if __name__ == "__main__":
    main()
