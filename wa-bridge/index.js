const { default: makeWASocket, useMultiFileAuthState, DisconnectReason, fetchLatestBaileysVersion } = require("@whiskeysockets/baileys");
const pino = require("pino");
const http = require("http");
const path = require("path");

const BOT_DIR = "/data/data/com.termux/files/home/VIBE-ARENA-BOT";
const AUTH_DIR = path.join(BOT_DIR, "wa-bridge", "auth_info");
const GROUP_JID = "120363434320699179@g.us";
const PHONE = "201155970294";

function postFast(endpoint, payload) {
  return new Promise((resolve) => {
    const data = Buffer.from(JSON.stringify(payload), "utf8");
    const req = http.request({
      hostname: "127.0.0.1",
      port: 5055,
      path: endpoint,
      method: "POST",
      headers: { "Content-Type": "application/json", "Content-Length": data.length },
      timeout: 1200
    }, (res) => {
      let chunks = "";
      res.on("data", (d) => (chunks += d));
      res.on("end", () => {
        try { resolve(JSON.parse(chunks).reply || ""); } catch { resolve(""); }
      });
    });
    req.on("error", () => resolve(""));
    req.on("timeout", () => { req.destroy(); resolve(""); });
    req.write(data);
    req.end();
  });
}

const CMD_PREFIXES = ["نقاطي","نقطي","ترتيب","الترتيب","نكتة","نكته","لغز","حزورة","قوانين","القوانين","اضف","زود","ضيف","خصم","شيل","نقص","صفر","تصفير","فوز نكتة","فوز نكته","رفع ادمن","ادمن"];

let askedCode = false;
let activeSock = null;
let isOpen = false;

async function startSock() {
  isOpen = false;
  const { state, saveCreds } = await useMultiFileAuthState(AUTH_DIR);
  const { version } = await fetchLatestBaileysVersion();
  const sock = makeWASocket({
    version,
    auth: state,
    logger: pino({ level: "silent" }),
    browser: ["Ubuntu", "Chrome", "20.0.04"],
    markOnlineOnConnect: false,
    keepAliveIntervalMs: 10000,
    connectTimeoutMs: 20000
  });
  activeSock = sock;
  sock.ev.on("creds.update", saveCreds);

  sock.ev.on("connection.update", async ({ connection, lastDisconnect }) => {
    if (connection === "connecting" && !state.creds.registered && !askedCode) {
      askedCode = true;
      setTimeout(async () => {
        try {
          const code = await sock.requestPairingCode(PHONE);
          console.log("\n🔑 كود الربط:", code, "\n");
        } catch (e) { askedCode = false; console.log("❌ PAIR ERR:", e.message); }
      }, 2000);
    }
    if (connection === "open") {
      isOpen = true;
      console.log("✅ CONNECTED -> " + GROUP_JID);
    }
    if (connection === "close") {
      isOpen = false;
      const code = lastDisconnect?.error?.output?.statusCode;
      console.log("🔄 RECONNECT:", code);
      if (code !== DisconnectReason.loggedOut) setTimeout(startSock, 500);
    }
  });

  sock.ev.on("messages.upsert", async ({ messages }) => {
    for (const m of messages || []) {
      if (!m.message) continue;
      const jid = m.key.remoteJid;
      if (jid !== GROUP_JID) continue;
      const body = (m.message.conversation || m.message.extendedTextMessage?.text || "").trim();
      if (!body) continue;
      if (m.key.fromMe && !CMD_PREFIXES.some((p) => body.startsWith(p))) continue;
      const sender = m.key.fromMe ? PHONE : (m.key.participant || "");
      const reply = await postFast("/msg", { text: body, senderId: sender, pushName: m.pushName || "" });
      if (reply && activeSock) {
        activeSock.sendMessage(GROUP_JID, { text: reply }).catch(() => {});
      }
    }
  });
}

setInterval(async () => {
  if (!activeSock || !isOpen) return;
  try { await activeSock.sendPresenceUpdate("available", GROUP_JID); } catch {}
  const autoMsg = await postFast("/sched", {});
  if (autoMsg) {
    activeSock.sendMessage(GROUP_JID, { text: autoMsg }).catch(() => {});
  }
}, 15000);

startSock();
