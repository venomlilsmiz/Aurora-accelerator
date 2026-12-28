"""Optional local-only Steam home companion, with a fail-closed loopback target."""
from pathlib import Path
from urllib.parse import urlsplit
import asyncio
import json

ENDPOINT = "http://127.0.0.1:8080/json/list"
VERSION = 8

def allowed_ws(url):
    try:
        u = urlsplit(url)
        return (u.scheme == "ws" and u.hostname == "127.0.0.1" and u.port == 8080
                and u.path.startswith("/devtools/page/") and not u.username
                and not u.password and not u.query and not u.fragment)
    except (ValueError, AttributeError, TypeError):
        return False

class HomeBridge:
    def __init__(self, snapshot):
        self.snapshot = snapshot
        self.script = Path(__file__).with_name("home-center.js").read_text(encoding="utf-8")
        self.task = None

    async def evaluate(self, expression):
        import aiohttp
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=4)) as session:
            async with session.get(ENDPOINT, allow_redirects=False) as response:
                response.raise_for_status()
                tabs = await response.json()
            matches = [t for t in tabs if t.get("type") == "page" and t.get("title") == "Steam Big Picture Mode"]
            if len(matches) != 1 or not allowed_ws(matches[0].get("webSocketDebuggerUrl")):
                return None
            async with session.ws_connect(matches[0]["webSocketDebuggerUrl"], max_msg_size=1_000_000) as ws:
                await ws.send_json({"id":1, "method":"Runtime.evaluate",
                                    "params":{"expression":expression,"returnByValue":True}})
                # Bounded overall timeout, including unrelated devtools events.
                async def receive():
                    while True:
                        msg = await ws.receive()
                        if msg.type != aiohttp.WSMsgType.TEXT:
                            return None
                        value = json.loads(msg.data)
                        if value.get("id") == 1:
                            result = value.get("result", {})
                            if result.get("exceptionDetails"):
                                return None
                            return result.get("result", {}).get("value")
                return await asyncio.wait_for(receive(), timeout=3)

    async def run(self):
        while True:
            delay = 8
            try:
                state = await self.evaluate("""({orbit:!!document.querySelector('[data-aurora-true-orbit]'), center:window.__auroraHomeCenter?.verify?.()??null})""")
                if isinstance(state, dict) and state.get("orbit"):
                    center = state.get("center")
                    if not isinstance(center, dict) or center.get("version") != VERSION:
                        await self.evaluate(self.script)
                        delay = 2
                    else:
                        if center.get("expanded") and not center.get("sleeping") and not center.get("userBridge"):
                            data = await asyncio.to_thread(self.snapshot)
                            # Only four values cross to the local Steam page.
                            data = {k:data.get(k) for k in ("battery_percent","memory_percent","cpu_temp","gpu_temp")}
                            await self.evaluate("window.__auroraHomeCenter?.setData?.("+json.dumps(data,allow_nan=False)+");true")
                            delay = 2
                        elif center.get("active"):
                            delay = 2
            except asyncio.CancelledError:
                raise
            except Exception:
                # No fallback to remote URLs or enabling debug services.
                pass
            await asyncio.sleep(delay)

    def start(self):
        if self.task is None:
            self.task = asyncio.create_task(self.run())

    async def stop(self):
        if self.task:
            self.task.cancel()
            await asyncio.gather(self.task, return_exceptions=True)
            self.task = None
        try:
            await self.evaluate("window.__auroraHomeCenter?.destroy?.();true")
        except Exception:
            pass
