"""Local, reversible Steam Home customization. No external network requests."""
import asyncio
import json
import importlib.util
from pathlib import Path
from urllib.parse import urlsplit
import aiohttp
try:
    import decky as decky_api
except ImportError:
    import decky_plugin as decky_api

VERSION = 6
ENDPOINT = "http://127.0.0.1:8080/json/list"

class Plugin:
    async def _main(self):
        self.enabled = True
        self.running = True
        self.update_lock = asyncio.Lock()
        self.script = (Path(__file__).parent / "wheel.js").read_text(encoding="utf-8")
        downloads = Path(__file__).resolve().parent / "components"
        self.download_scripts = {}
        for target, name in (("SharedJSContext", "provider"), ("MainMenu", "menu"), ("Steam Big Picture Mode", "page"), ("HomeDownloads", "home")):
            try:
                self.download_scripts[target] = (downloads / ("downloads-" + name + ".js")).read_text(encoding="utf-8")
            except OSError:
                decky_api.logger.warning("Aurora downloads component missing: " + name)
        self.shader_snapshot = None
        try:
            spec = importlib.util.spec_from_file_location("aurora_shader_snapshot", downloads / "shader-snapshot.py")
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            module.STEAM = Path(__file__).resolve().parents[3] / ".local/share/Steam"
            self.shader_snapshot = module.snapshot
        except Exception:
            decky_api.logger.warning("Aurora shader status unavailable")
        self.task = asyncio.create_task(Plugin.watch(self))
        decky_api.logger.info("Aurora Orbit local companion loaded")

    async def evaluate(self, expression, target="Steam Big Picture Mode"):
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=4)) as session:
            async with session.get(ENDPOINT, allow_redirects=False) as response:
                response.raise_for_status()
                tabs = await response.json()
            tab = next((t for t in tabs if t.get("type") == "page" and
                        (t.get("title") == target or (target == "MainMenu" and t.get("title", "").startswith("MainMenu_")))), None)
            if not tab:
                return None
            url = tab.get("webSocketDebuggerUrl", "")
            parsed = urlsplit(url)
            if parsed.scheme != "ws" or parsed.hostname != "127.0.0.1" or parsed.port != 8080 or not parsed.path.startswith("/devtools/page/") or parsed.username or parsed.password:
                return None
            async with session.ws_connect(url) as ws:
                await ws.send_json({"id": 1, "method": "Runtime.evaluate", "params": {"expression": expression, "returnByValue": True}})
                while True:
                    msg = await asyncio.wait_for(ws.receive(), timeout=3)
                    if msg.type != aiohttp.WSMsgType.TEXT:
                        return None
                    payload = json.loads(msg.data)
                    if payload.get("id") != 1:
                        continue
                    result = payload.get("result", {})
                    if result.get("exceptionDetails"):
                        raise RuntimeError("Steam UI runtime evaluation failed")
                    return result.get("result", {}).get("value")
    async def update(self):
        if not self.enabled:
            return
        present = await Plugin.evaluate(self, "({orbit:window.__auroraTrueOrbit?.verify?.()?.version ?? 0,page:window.__auroraDownloadPage?.verify?.()?.version ?? 0,home:window.__auroraHomeDownloads?.verify?.()?.version ?? 0,shader:window.__auroraShaderStatus?.verify?.() ?? null})")
        if present and present.get("orbit") != VERSION:
            await Plugin.evaluate(self, self.script)
        if present and present.get("page") != 3 and self.download_scripts.get("Steam Big Picture Mode"):
            await Plugin.evaluate(self, self.download_scripts["Steam Big Picture Mode"])
        if present and present.get("home") != 2 and self.download_scripts.get("HomeDownloads"):
            await Plugin.evaluate(self, self.download_scripts["HomeDownloads"])
        shader = present.get("shader") if present else None
        if shader and self.shader_snapshot:
            try:
                if shader.get("wanted"):
                    state = await asyncio.to_thread(self.shader_snapshot)
                    await Plugin.evaluate(self, "window.__auroraShaderStatus?.setData?.(" + json.dumps(state) + ", 'decky')")
                elif shader.get("backend") != "decky":
                    await Plugin.evaluate(self, "window.__auroraShaderStatus?.setBackend?.('decky'); true")
            except asyncio.CancelledError:
                raise
            except Exception:
                pass
        for target, name, version in (("SharedJSContext", "Provider", 2), ("MainMenu", "Menu", 2)):
            try:
                script = self.download_scripts.get(target)
                if script and await Plugin.evaluate(self, "window.__auroraDownload" + name + "?.verify?.()?.version ?? 0", target) != version:
                    await Plugin.evaluate(self, script, target)
            except asyncio.CancelledError:
                raise
            except Exception:
                pass
    async def watch(self):
        while self.running:
            try:
                async with self.update_lock:
                    await Plugin.update(self)
            except asyncio.CancelledError:
                raise
            except Exception:
                pass
            # Keep heavier Orbit checks at their original cadence.
            deadline=asyncio.get_running_loop().time()+15
            while self.running:
                remaining=deadline-asyncio.get_running_loop().time()
                if remaining<=0:break
                await asyncio.sleep(min(2,remaining))
                if remaining<=2 or not self.enabled or not self.shader_snapshot:break
                try:
                    wanted=await Plugin.evaluate(self,"window.__auroraShaderStatus?.verify?.()?.wanted===true")
                    if not wanted:
                        await asyncio.sleep(max(0,deadline-asyncio.get_running_loop().time()))
                        break
                    state=await asyncio.to_thread(self.shader_snapshot)
                    if self.enabled and self.running:
                        await Plugin.evaluate(self,"window.__auroraShaderStatus?.setData?.("+json.dumps(state)+", 'decky')")
                except asyncio.CancelledError:raise
                except Exception:break

    async def enable(self):
        self.enabled = True
        try:
            async with self.update_lock:
                await Plugin.update(self)
        except Exception:
            return False
        return True
    async def disable(self):
        self.enabled = False
        async with self.update_lock:
            await Plugin.cleanup(self)
        return True

    async def cleanup(self):
        for target, expression in (
            ("Steam Big Picture Mode", "window.__auroraHomeDownloads?.destroy?.(); window.__auroraDownloadPage?.destroy?.(); window.__auroraTrueOrbit?.destroy?.(); true"),
            ("MainMenu", "window.__auroraDownloadMenu?.destroy?.(); true"),
            ("SharedJSContext", "window.__auroraDownloadProvider?.destroy?.(); true"),
        ):
            try:
                await Plugin.evaluate(self, expression, target)
            except Exception:
                pass
        return True

    async def shader_status(self):
        if not self.shader_snapshot:
            return {"state":"unavailable"}
        try:
            return await asyncio.to_thread(self.shader_snapshot)
        except Exception:
            return {"state":"unavailable"}

    async def _unload(self):
        self.running = False
        self.enabled = False
        task = getattr(self, "task", None)
        if task:
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)
        await Plugin.disable(self)

