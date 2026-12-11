import http.server
import json
import os
import socketserver
import threading
import time
import engine

PORT = 5055
LOCK = threading.Lock()
CACHE = {"cfg": None, "data": None, "last_load": 0.0}


def refresh_cache(force=False):
    now = time.time()
    if force or CACHE["cfg"] is None or (now - CACHE["last_load"]) > 1.0:
        CACHE["cfg"] = engine.load_json(engine.CONFIG_PATH, {})
        CACHE["data"] = engine.load_json(engine.DATA_PATH, {"users": {}, "last_auto_msg": 0, "slot_index": 0})
        CACHE["data"].setdefault("users", {})
        CACHE["last_load"] = now


def handle_fast(text, sender_id, sender_name=""):
    with LOCK:
        refresh_cache()
        cfg = CACHE["cfg"]
        data = CACHE["data"]
        uid = engine.clean_phone(sender_id)
        adm = engine.is_admin(uid, cfg)
        msg = (text or "").strip()
        if not msg:
            return ""
        if uid not in data["users"]:
            data["users"][uid] = {
                "points": int(cfg.get("vip_points", 99999)) if adm else 0,
                "level": 1,
                "name": sender_name or uid,
            }
        elif sender_name and not cfg.get("names", {}).get(uid):
            data["users"][uid]["name"] = sender_name

        lvl_msg, reply = None, ""
        if msg in ["\u0646\u0642\u0627\u0637\u064a", "\u0646\u0642\u0637\u064a"]:
            pts = engine.get_pts(uid, cfg, data)
            lvl = engine.get_lvl(pts, cfg.get("points_per_level", 200))
            reply = f"\U0001f4b0 *{engine.disp_name(uid, cfg, data['users'])}*: *{pts}* | \u0644\u064a\u0641\u0644 {lvl}"
        elif msg in ["\u062a\u0631\u062a\u064a\u0628", "\u0627\u0644\u062a\u0631\u062a\u064a\u0628"]:
            lines = ["\U0001f3c6 *\u062a\u0631\u062a\u064a\u0628 \u0627\u0644\u0646\u0642\u0627\u0637:*"]
            for aid_raw in cfg.get("admins", []):
                aid = engine.clean_phone(aid_raw)
                ap = engine.get_pts(aid, cfg, data)
                al = engine.get_lvl(ap, cfg.get("points_per_level", 200))
                lines.append(f"\U0001f451 *{engine.disp_name(aid, cfg, data['users'])}*: *{ap}* (\u0644\u064a\u0641\u0644 {al})")
            others, aset = [], {engine.clean_phone(x) for x in cfg.get("admins", [])}
            for k, v in data["users"].items():
                if k not in aset:
                    p = int(v.get("points", 0))
                    others.append((p, engine.get_lvl(p, cfg.get("points_per_level", 200)), engine.disp_name(k, cfg, data["users"])))
            others.sort(key=lambda x: x[0], reverse=True)
            for i, (p, l, nm) in enumerate(others, 1):
                lines.append(f"{i}. *{nm}*: *{p}* (\u0644\u064a\u0641\u0644 {l})")
            reply = "\n".join(lines)
        elif msg in ["\u0646\u0643\u062a\u0629", "\u0646\u0643\u062a\u0647"]:
            reply = f"\U0001f602 {engine.random.choice(engine.JOKES)}"
        elif msg in ["\u0644\u063a\u0632", "\u062d\u0632\u0648\u0631\u0629"]:
            q, a = engine.random.choice(engine.RIDDLES)
            reply = f"\U0001f9e9 *\u0644\u063a\u0632:* {q}\n*(\u0627\u0644\u0625\u062c\u0627\u0628\u0629: {a})*"
        elif msg in ["\u0642\u0648\u0627\u0646\u064a\u0646", "\u0627\u0644\u0642\u0648\u0627\u0646\u064a\u0646"]:
            reply = "\U0001f4dc *\u0642\u0648\u0627\u0646\u064a\u0646 \u0627\u0644\u0644\u0639\u0628\u0629:*\n1\ufe0f\u20e3 \u0643\u0644 *200 \u0646\u0642\u0637\u0629* \u0644\u064a\u0641\u0644 \u062c\u062f\u064a\u062f.\n2\ufe0f\u20e3 \u0643\u0644 *5 \u0633\u0627\u0639\u0627\u062a* \u0631\u0633\u0627\u0644\u0629 \u062a\u062d\u062f\u064a \u0648\u0623\u0648\u0644\u0647\u0627 \u0627\u0644\u0646\u0643\u062a (*20 \u0646\u0642\u0637\u0629*)."
        elif adm and msg.startswith(("\u0627\u0636\u0641", "\u0632\u0648\u062f", "\u0636\u064a\u0641")):
            t, n = engine.extract_tn(msg)
            if not t or n is None:
                reply = "\u0627\u0643\u062a\u0628: \u0627\u0636\u0641 01xxxxxxxxx 50"
            else:
                np, lvl_msg = engine.set_pts(t, engine.get_pts(t, cfg, data) + n, cfg, data)
                reply = f"\u2705 +{n} \u0644\u0640 *{engine.disp_name(t, cfg, data['users'])}* (\u0627\u0644\u0625\u062c\u0645\u0627\u0644\u064a: *{np}*)"
        elif adm and msg.startswith(("\u062e\u0635\u0645", "\u0634\u064a\u0644", "\u0646\u0642\u0635")):
            t, n = engine.extract_tn(msg)
            if not t or n is None:
                reply = "\u0627\u0643\u062a\u0628: \u062e\u0635\u0645 01xxxxxxxxx 30"
            else:
                np, lvl_msg = engine.set_pts(t, engine.get_pts(t, cfg, data) - n, cfg, data)
                reply = f"\U0001f53b -{n} \u0645\u0646 *{engine.disp_name(t, cfg, data['users'])}* (\u0627\u0644\u0625\u062c\u0645\u0627\u0644\u064a: *{np}*)"
        elif adm and msg.startswith(("\u0635\u0641\u0631", "\u062a\u0635\u0641\u064a\u0631")):
            t, _ = engine.extract_tn(msg)
            if not t:
                reply = "\u0627\u0643\u062a\u0628: \u0635\u0641\u0631 01xxxxxxxxx"
            else:
                np, _ = engine.set_pts(t, 0, cfg, data)
                reply = f"\U0001f9f9 \u062a\u0645 \u062a\u0635\u0641\u064a\u0631 *{engine.disp_name(t, cfg, data['users'])}* (*{np}*)"
        elif adm and msg.startswith(("\u0641\u0648\u0632 \u0646\u0643\u062a\u0629", "\u0641\u0648\u0632 \u0646\u0643\u062a\u0647")):
            t, _ = engine.extract_tn(msg)
            if t:
                np, lvl_msg = engine.set_pts(t, engine.get_pts(t, cfg, data) + 20, cfg, data)
                reply = f"\U0001f602\U0001f3c6 *{engine.disp_name(t, cfg, data['users'])}* +20 (\u0627\u0644\u0625\u062c\u0645\u0627\u0644\u064a: *{np}*)"
        elif adm:
            reply = f"\u0623\u0647\u0644\u0627\u064b *{engine.disp_name(uid, cfg, data['users'])}* \u2705"

        threading.Thread(target=lambda d=json.loads(json.dumps(data)): engine.save_json(engine.DATA_PATH, d), daemon=True).start()
        return f"{reply}\n\n{lvl_msg}" if (lvl_msg and reply) else (lvl_msg or reply)


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length) or b"{}")
        if self.path == "/msg":
            out = handle_fast(body.get("text", ""), body.get("senderId", ""), body.get("pushName", ""))
        elif self.path == "/sched":
            with LOCK:
                out = engine.check_scheduled_message()
                refresh_cache(force=True)
        else:
            out = ""
        raw = json.dumps({"reply": out}, ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)


class ThreadedHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True


if __name__ == "__main__":
    refresh_cache(force=True)
    ThreadedHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
