import json, os, random, time

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(BASE_DIR, "config.json")
DATA_PATH = os.path.join(BASE_DIR, "data.json")

JOKES = [
    "\u0645\u0631\u0629 \u0648\u0627\u062d\u062f \u0628\u062e\u064a\u0644 \u0627\u0634\u062a\u0631\u0649 \u062a\u0644\u064a\u0641\u0648\u0646 \u0634\u062d\u0646\u0647 \u0648\u0631\u0643\u0646\u0647 \u0639\u0634\u0627\u0646 \u064a\u0648\u0641\u0631 \u0643\u0647\u0631\u0628\u0627 \U0001f602",
    "\u0648\u0627\u062d\u062f \u0643\u0633\u0644\u0627\u0646 \u0631\u0627\u062d \u064a\u062c\u0631\u064a \u0648\u0631\u0627 \u0627\u0644\u0623\u062a\u0648\u0628\u064a\u0633 \u0642\u0627\u0644\u0644\u0647 \u062e\u0644\u0627\u0635 \u0647\u0633\u062a\u0646\u0627\u0643 \u0641\u064a \u0627\u0644\u0645\u062d\u0637\u0629 \u0627\u0644\u062c\u0627\u064a\u0629 \U0001f605"
]

RIDDLES = [
    ("\u0625\u064a\u0647 \u0627\u0644\u062d\u0627\u062c\u0629 \u0627\u0644\u0644\u064a \u0643\u0644 \u0645\u0627 \u062a\u0632\u064a\u062f \u062a\u0646\u0642\u0635\u061f", "\u0627\u0644\u0639\u0645\u0631"),
    ("\u0625\u064a\u0647 \u0627\u0644\u0644\u064a \u0644\u064a\u0647 \u0631\u0623\u0633 \u0648\u0645\u0627\u0644\u0648\u0634 \u0631\u062c\u0644\u064a\u0646\u061f", "\u0627\u0644\u0645\u0633\u0645\u0627\u0631")
]

SLOTS = [
    "\U0001f3ad *\u0641\u0642\u0631\u0629 \u0627\u0644\u064a\u0648\u0645 \u0627\u0644\u0623\u0648\u0644\u0649 (\u062a\u062d\u062f\u064a \u0627\u0644\u0646\u0643\u062a \u0648\u0627\u0644\u062a\u0641\u0627\u0639\u0644\u0627\u062a):*\n\u0623\u0643\u062a\u0631 \u0648\u0627\u062d\u062f \u0647\u064a\u0642\u0648\u0644 \u0646\u0643\u062a\u0629 \u0648\u0627\u0644\u0646\u0627\u0633 \u062a\u0636\u062d\u0643 \u0648\u062a\u062a\u0641\u0627\u0639\u0644 \u0639\u0644\u064a\u0647\u0627 \u0623\u0643\u062a\u0631 \u0647\u064a\u0627\u062e\u062f *20 \u0646\u0642\u0637\u0629*! \U0001f525\U0001f602",
    "\U0001f9e0 *\u0641\u0642\u0631\u0629 \u0627\u0644\u062a\u062d\u062f\u064a (5 \u0633\u0627\u0639\u0627\u062a):*\n\u0643\u0644 *200 \u0646\u0642\u0637\u0629* \u062a\u0635\u0639\u062f\u0643 *\u0644\u064a\u0641\u0644 \u062c\u062f\u064a\u062f*! \u26a1",
    "\U0001f3c6 *\u0641\u0642\u0631\u0629 \u0627\u0644\u062d\u0645\u0627\u0633 (5 \u0633\u0627\u0639\u0627\u062a):*\n\u0634\u062f\u0648\u0627 \u062d\u064a\u0644\u0643\u0645 \u064a\u0627 \u0623\u0628\u0637\u0627\u0644 \u0648\u0627\u062c\u0645\u0639\u0648\u0627 \u0646\u0642\u0627\u0637\u0643\u0645! \U0001f680"
]

def load_json(path, default):
    if not os.path.exists(path): return default
    try:
        with open(path, "r", encoding="utf-8") as f: return json.load(f)
    except Exception: return default

def save_json(path, payload):
    with open(path, "w", encoding="utf-8") as f: json.dump(payload, f, ensure_ascii=False, indent=2)

def clean_phone(raw_id):
    d = "".join(c for c in str(raw_id or "") if c.isdigit())
    return ("2" + d) if (d.startswith("01") and len(d) == 11) else d

def is_admin(uid, cfg):
    u = clean_phone(uid)
    return u in {clean_phone(x) for x in cfg.get("admins", [])} or u == clean_phone(cfg.get("owner", ""))

def disp_name(uid, cfg, users=None):
    u = clean_phone(uid)
    n = cfg.get("names", {})
    if u in n and n[u]: return n[u]
    if users and u in users and users[u].get("name"): return users[u]["name"]
    return u or "\u0644\u0627\u0639\u0628"

def get_lvl(pts, per):
    return max(1, (int(pts) // int(per)) + 1) if per > 0 else 1

def get_pts(uid, cfg, data):
    vip = int(cfg.get("vip_points", 99999))
    return vip if is_admin(uid, cfg) else int(data["users"].get(uid, {}).get("points", 0))

def set_pts(uid, new_pts, cfg, data, sname=""):
    vip = int(cfg.get("vip_points", 99999))
    per = int(cfg.get("points_per_level", 200))
    users = data["users"]
    if uid not in users: users[uid] = {"points": 0, "level": 1, "name": sname or uid}
    if sname: users[uid]["name"] = sname
    if is_admin(uid, cfg):
        users[uid]["points"] = vip
        users[uid]["level"] = get_lvl(vip, per)
        return vip, None
    pts = max(0, int(new_pts))
    old_l = get_lvl(users[uid].get("points", 0), per)
    new_l = get_lvl(pts, per)
    users[uid]["points"] = pts
    users[uid]["level"] = new_l
    if new_l > old_l:
        return pts, f"\U0001f389 \u062a\u0647\u0627\u0646\u064a\u0646\u0627 \u0644\u0643 \u064a\u0627 *{disp_name(uid, cfg, users)}* \u0644\u0642\u062f \u0635\u0639\u062f\u062a \u0625\u0644\u0649 *\u0644\u064a\u0641\u0644 {new_l}*!"
    return pts, None

def extract_tn(text):
    target, num = "", None
    for p in text.strip().split()[1:]:
        cl = clean_phone(p)
        if len(cl) >= 10: target = cl
        elif p.lstrip("-").isdigit(): num = int(p)
    return target, num

def handle_message(text, sender_id, sender_name=""):
    cfg = load_json(CONFIG_PATH, {})
    data = load_json(DATA_PATH, {"users": {}, "last_auto_msg": 0, "slot_index": 0})
    data.setdefault("users", {})
    uid = clean_phone(sender_id)
    adm = is_admin(uid, cfg)
    msg = (text or "").strip()
    if not msg: return ""
    if uid not in data["users"]:
        data["users"][uid] = {"points": int(cfg.get("vip_points", 99999)) if adm else 0, "level": 1, "name": sender_name or uid}
    elif sender_name and not cfg.get("names", {}).get(uid):
        data["users"][uid]["name"] = sender_name

    lvl_msg, reply = None, ""
    if msg in ["\u0646\u0642\u0627\u0637\u064a", "\u0646\u0642\u0637\u064a"]:
        pts = get_pts(uid, cfg, data)
        lvl = get_lvl(pts, cfg.get("points_per_level", 200))
        reply = f"\U0001f4b0 \u0646\u0642\u0627\u0637\u0643 \u0627\u0644\u062d\u0627\u0644\u064a\u0629 \u064a\u0627 *{disp_name(uid, cfg, data['users'])}*: *{pts}* | \u0644\u064a\u0641\u0644 {lvl}"
    elif msg in ["\u062a\u0631\u062a\u064a\u0628", "\u0627\u0644\u062a\u0631\u062a\u064a\u0628"]:
        lines = ["\U0001f3c6 *\u062a\u0631\u062a\u064a\u0628 \u0627\u0644\u0646\u0642\u0627\u0637:*"]
        for aid_raw in cfg.get("admins", []):
            aid = clean_phone(aid_raw)
            ap = get_pts(aid, cfg, data)
            al = get_lvl(ap, cfg.get("points_per_level", 200))
            lines.append(f"\U0001f451 *{disp_name(aid, cfg, data['users'])}*: *{ap}* (\u0644\u064a\u0641\u0644 {al})")
        others, aset = [], {clean_phone(x) for x in cfg.get("admins", [])}
        for k, v in data["users"].items():
            if k not in aset:
                p = int(v.get("points", 0))
                others.append((p, get_lvl(p, cfg.get("points_per_level", 200)), disp_name(k, cfg, data["users"])))
        others.sort(key=lambda x: x[0], reverse=True)
        for i, (p, l, nm) in enumerate(others, 1):
            lines.append(f"{i}. *{nm}*: *{p}* (\u0644\u064a\u0641\u0644 {l})")
        reply = "\n".join(lines)
    elif msg in ["\u0646\u0643\u062a\u0629", "\u0646\u0643\u062a\u0647"]:
        reply = f"\U0001f602 {random.choice(JOKES)}"
    elif msg in ["\u0644\u063a\u0632", "\u062d\u0632\u0648\u0631\u0629"]:
        q, a = random.choice(RIDDLES)
        reply = f"\U0001f9e9 *\u0644\u063a\u0632:* {q}\n*(\u0627\u0644\u0625\u062c\u0627\u0628\u0629: {a})*"
    elif msg in ["\u0642\u0648\u0627\u0646\u064a\u0646", "\u0627\u0644\u0642\u0648\u0627\u0646\u064a\u0646"]:
        reply = "\U0001f4dc *\u0642\u0648\u0627\u0646\u064a\u0646 \u0627\u0644\u0644\u0639\u0628\u0629:*\n1\ufe0f\u20e3 \u0643\u0644 *200 \u0646\u0642\u0637\u0629* \u0644\u064a\u0641\u0644 \u062c\u062f\u064a\u062f.\n2\ufe0f\u20e3 \u0643\u0644 *5 \u0633\u0627\u0639\u0627\u062a* \u0631\u0633\u0627\u0644\u0629 \u062a\u062d\u062f\u064a \u0648\u0623\u0648\u0644\u0647\u0627 \u0627\u0644\u0646\u0643\u062a (*20 \u0646\u0642\u0637\u0629*)."
    elif adm and msg.startswith(("\u0627\u0636\u0641", "\u0632\u0648\u062f", "\u0636\u064a\u0641")):
        t, n = extract_tn(msg)
        if not t or n is None: reply = "\u0627\u0643\u062a\u0628: \u0627\u0636\u0641 01xxxxxxxxx 50"
        else:
            np, lvl_msg = set_pts(t, get_pts(t, cfg, data) + n, cfg, data)
            reply = f"\u2705 \u062a\u0645 \u0625\u0636\u0627\u0641\u0629 *{n}* \u0625\u0644\u0649 *{disp_name(t, cfg, data['users'])}* (\u0627\u0644\u0625\u062c\u0645\u0627\u0644\u064a: *{np}*)"
    elif adm and msg.startswith(("\u062e\u0635\u0645", "\u0634\u064a\u0644", "\u0646\u0642\u0635")):
        t, n = extract_tn(msg)
        if not t or n is None: reply = "\u0627\u0643\u062a\u0628: \u062e\u0635\u0645 01xxxxxxxxx 30"
        else:
            np, lvl_msg = set_pts(t, get_pts(t, cfg, data) - n, cfg, data)
            reply = f"\U0001f53b \u062a\u0645 \u062e\u0635\u0645 *{n}* \u0645\u0646 *{disp_name(t, cfg, data['users'])}* (\u0627\u0644\u0625\u062c\u0645\u0627\u0644\u064a: *{np}*)"
    elif adm and msg.startswith(("\u0635\u0641\u0631", "\u062a\u0635\u0641\u064a\u0631")):
        t, _ = extract_tn(msg)
        if not t: reply = "\u0627\u0643\u062a\u0628: \u0635\u0641\u0631 01xxxxxxxxx"
        else:
            np, _ = set_pts(t, 0, cfg, data)
            reply = f"\U0001f9f9 \u062a\u0645 \u062a\u0635\u0641\u064a\u0631 \u0646\u0642\u0627\u0637 *{disp_name(t, cfg, data['users'])}* (*{np}*)"
    elif adm and msg.startswith(("\u0641\u0648\u0632 \u0646\u0643\u062a\u0629", "\u0641\u0648\u0632 \u0646\u0643\u062a\u0647")):
        t, _ = extract_tn(msg)
        if t:
            np, lvl_msg = set_pts(t, get_pts(t, cfg, data) + 20, cfg, data)
            reply = f"\U0001f602\U0001f3c6 \u0645\u0628\u0631\u0648\u0643 \u0644\u0640 *{disp_name(t, cfg, data['users'])}* (+20 \u0646\u0642\u0637\u0629\u060c \u0627\u0644\u0625\u062c\u0645\u0627\u0644\u064a: *{np}*)"
    elif adm:
        reply = f"\u0623\u0647\u0644\u0627\u064b \u064a\u0627 *{disp_name(uid, cfg, data['users'])}* \u2705"

    save_json(DATA_PATH, data)
    return f"{reply}\n\n{lvl_msg}" if (lvl_msg and reply) else (lvl_msg or reply)

def check_scheduled_message():
    cfg = load_json(CONFIG_PATH, {})
    data = load_json(DATA_PATH, {"users": {}, "last_auto_msg": 0, "slot_index": 0})
    sec = int(cfg.get("interval_hours", 5)) * 3600
    now, last = int(time.time()), int(data.get("last_auto_msg", 0))
    if last == 0 or (now - last) >= sec:
        idx = int(data.get("slot_index", 0)) % len(SLOTS)
        m = SLOTS[idx]
        data["last_auto_msg"] = now
        data["slot_index"] = idx + 1
        save_json(DATA_PATH, data)
        return m
    return ""
