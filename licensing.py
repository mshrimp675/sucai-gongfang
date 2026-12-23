"""素材工坊 Pro licence, sold and verified through Gumroad.

Gumroad emails the buyer a licence key. The app checks it once online
(POST /v2/licenses/verify), stores it locally, and quietly re-checks every
7 days. If the computer is offline the stored licence keeps working.
"""
import json
import os
import threading
import time
import urllib.parse
import urllib.request

from paths import CONFIG, DATA

API = "https://api.gumroad.com/v2/licenses/verify"
FILE = os.path.join(DATA, "license.json")
MAX_MACHINES = 3
RECHECK = 7 * 24 * 3600

PRO_FEATURES = [
    ("一次处理很多个文件", "整个文件夹的素材一次转好"),
    ("做成 GIF 动图", "高画质调色板，适合社交媒体"),
    ("剪辑用 ProRes MOV", "放进 DaVinci、Premiere 更顺"),
    ("无损音频", "WAV、FLAC、M4A"),
    ("精确到每一帧剪切", "开头不会差一两秒"),
    ("图片批量缩小尺寸", "一次缩好整批照片"),
]


def _load():
    try:
        with open(FILE, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def _save(d):
    with open(FILE, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)


def _verify(key, increment):
    pid = CONFIG.get("gumroad_product_id")
    if not pid:
        raise RuntimeError("Pro 版还没开卖")
    body = urllib.parse.urlencode({"product_id": pid, "license_key": key.strip(),
                                   "increment_uses_count": "true" if increment else "false"}).encode()
    req = urllib.request.Request(API, data=body, headers={"User-Agent": "SucaiGongfang"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:  # Gumroad answers 404 for unknown keys
        try:
            return json.load(e)
        except ValueError:
            return {"success": False, "message": f"HTTP {e.code}"}


def _usable(resp):
    p = resp.get("purchase") or {}
    if not resp.get("success"):
        return False, "序号不对，检查一下有没有复制完整"
    if p.get("refunded") or p.get("chargebacked") or p.get("disputed"):
        return False, "这个序号对应的订单已经退款"
    if p.get("subscription_cancelled_at") or p.get("subscription_failed_at"):
        return False, "订阅已经结束"
    return True, ""


class License:
    def __init__(self):
        self.d = _load()
        self.lock = threading.Lock()

    def status(self):
        return {
            "pro": bool(self.d.get("valid")),
            "email": self.d.get("email", ""),
            "key_tail": (self.d.get("key") or "")[-6:],
            "on_sale": bool(CONFIG.get("gumroad_product_id")),
            "buy_url": CONFIG.get("gumroad_url", ""),
            "features": PRO_FEATURES,
        }

    def activate(self, key):
        key = (key or "").strip()
        if not key:
            return {"ok": False, "message": "请先贴上序号"}
        try:
            resp = _verify(key, increment=True)
        except Exception as e:  # noqa: BLE001
            return {"ok": False, "message": f"连不上验证服务器，检查网络再试（{e}）"}
        ok, msg = _usable(resp)
        if ok and int(resp.get("uses") or 0) > MAX_MACHINES:
            ok, msg = False, f"这个序号已经在 {MAX_MACHINES} 台电脑上激活过了"
        if not ok:
            return {"ok": False, "message": msg}
        with self.lock:
            self.d = {"key": key, "valid": True, "email": (resp.get("purchase") or {}).get("email", ""),
                      "checked": time.time()}
            _save(self.d)
        return {"ok": True, "message": "已解锁 Pro，谢谢支持！"}

    def deactivate(self):
        with self.lock:
            self.d = {}
            try:
                os.remove(FILE)
            except OSError:
                pass
        return self.status()

    def recheck_async(self):
        if not self.d.get("valid") or time.time() - self.d.get("checked", 0) < RECHECK:
            return

        def run():
            try:
                resp = _verify(self.d["key"], increment=False)
            except Exception:  # noqa: BLE001  offline: keep the licence
                return
            ok, _ = _usable(resp)
            with self.lock:
                self.d["valid"] = ok
                self.d["checked"] = time.time()
                _save(self.d)

        threading.Thread(target=run, daemon=True).start()

    @property
    def pro(self):
        return bool(self.d.get("valid"))
