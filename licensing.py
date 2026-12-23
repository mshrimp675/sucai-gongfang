"""Supporter key for 素材工坊 / Footage Workshop, sold pay-what-you-want through Gumroad.

Every feature is free. People who leave a tip get a key by email; entering it hides the
recommendation cards and shows a thank-you. The app checks the key once online
(POST /v2/licenses/verify), stores it locally, and quietly re-checks every 7 days.
Offline, the stored key keeps working.
"""
import json
import os
import threading
import time
import urllib.parse
import urllib.request

from i18n import t
from paths import CONFIG, DATA

API = "https://api.gumroad.com/v2/licenses/verify"
FILE = os.path.join(DATA, "license.json")
MAX_MACHINES = 5
RECHECK = 7 * 24 * 3600


def perks():
    return [
        (t("所有功能继续免费", "Every feature stays free"), t("给你，也给所有人", "For you and for everyone")),
        (t("没有推荐卡片", "No recommendation cards"), t("画面干干净净，只有你的素材", "A clean screen with only your footage")),
        (t("支持者徽章", "Supporter badge"), t("右上角显示你是支持者", "Shown at the top of the app")),
        (t("让它继续更新", "Keeps it updated"), t("网站改版时，下载功能能尽快修好", "So downloads get fixed quickly when sites change")),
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
        raise RuntimeError("no product")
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
        return False, t("序号不对，检查一下有没有复制完整", "That key doesn't look right. Check that you copied all of it")
    if p.get("refunded") or p.get("chargebacked") or p.get("disputed"):
        return False, t("这个序号对应的订单已经退款", "The order for this key was refunded")
    return True, ""


class License:
    def __init__(self):
        self.d = _load()
        self.lock = threading.Lock()

    def status(self):
        supporter = bool(self.d.get("valid"))
        return {
            "supporter": supporter,
            "licensed": supporter,
            "email": self.d.get("email", ""),
            "key_tail": (self.d.get("key") or "")[-6:],
            "on_sale": bool(CONFIG.get("gumroad_product_id")),
            "buy_url": CONFIG.get("gumroad_url", ""),
            "perks": perks(),
        }

    def activate(self, key):
        key = (key or "").strip()
        if not key:
            return {"ok": False, "message": t("请先贴上序号", "Paste your key first")}
        try:
            resp = _verify(key, increment=True)
        except Exception as e:  # noqa: BLE001
            return {"ok": False, "message": t(f"连不上验证服务器，检查网络再试（{e}）",
                                              f"Can't reach the server. Check your internet and try again ({e})")}
        ok, msg = _usable(resp)
        if ok and int(resp.get("uses") or 0) > MAX_MACHINES:
            ok, msg = False, t(f"这个序号已经在 {MAX_MACHINES} 台电脑上用过了",
                               f"This key has already been used on {MAX_MACHINES} computers")
        if not ok:
            return {"ok": False, "message": msg}
        with self.lock:
            self.d = {"key": key, "valid": True, "email": (resp.get("purchase") or {}).get("email", ""),
                      "checked": time.time()}
            _save(self.d)
        return {"ok": True, "message": t("谢谢你的支持！推荐卡片已经关掉了。", "Thank you for your support! The cards are gone.")}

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
            except Exception:  # noqa: BLE001  offline: keep the key
                return
            ok, _ = _usable(resp)
            with self.lock:
                self.d["valid"] = ok
                self.d["checked"] = time.time()
                _save(self.d)

        threading.Thread(target=run, daemon=True).start()

    @property
    def licensed(self):
        return bool(self.d.get("valid"))

    pro = licensed  # older callers
