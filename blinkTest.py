#  blinkTest.py
#  base code to evaluate blinkpy
# developed by Claude - completely in advance of the blinkpy quickstart
# TDR 8/12/2026

import asyncio
from pathlib import Path

from aiohttp import ClientSession
from blinkpy.blinkpy import Blink
from blinkpy.auth import BlinkTwoFARequiredError, Auth

from blinkpy.helpers.util import json_load

CREDS = Path.home() / ".blink_creds.json"

async def main():
    async with ClientSession() as session:          # closed automatically on exit
        blink = Blink(session=session)

        if CREDS.exists():
            # Reuse saved token; pass the SAME session so Auth doesn't create its own
            blink.auth = Auth(await json_load(str(CREDS)), no_prompt=True, session=session)

        # else: Blink prompts for username/password on first run

        try:
            await blink.start()
        except BlinkTwoFARequiredError:
            await blink.prompt_2fa()                # type the emailed/SMS code

        await blink.save(str(CREDS))                # refreshes stored token
        CREDS.chmod(0o600)                          # it contains your credentials

        # --- your work here ---
        for name, camera in blink.cameras.items():
            print(f"{name}: armed={camera.arm}, battery={camera.attributes.get('battery')}")

        # e.g. await blink.download_videos("/home/pi/blink", since="2026/12/01 00:00", delay=2)

if __name__ == "__main__":
    asyncio.run(main())
