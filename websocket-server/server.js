import { WebSocketServer } from "ws";
const wss = new WebSocketServer({ port: 4000 });
const shows = new Map(); // show -> { sold:Set, held:Map(seat -> {ws, timer}) }
const HOLD_MS = 5 * 60 * 1000;
const API = process.env.API_URL || "http://localhost:8000";
const getShow = k => shows.get(k) ?? shows.set(k, { sold: new Set(), held: new Map() }).get(k);
const send = (ws, data) => ws.readyState === 1 && ws.send(JSON.stringify(data));
const all = data => wss.clients.forEach(c => send(c, { timestamp: Date.now(), ...data }));

function sync(key) {
  const s = getShow(key);
  wss.clients.forEach(c => c.show === key && send(c, { type: "seats", sold: [...s.sold],
    mine: [...s.held].filter(([, h]) => h.ws === c).map(([x]) => x),
    others: [...s.held].filter(([, h]) => h.ws !== c).map(([x]) => x) }));
}
// Kursi terjual diambil dari database lewat backend
async function loadSold(key) {
  const [film_id, cinema, studio, date, time] = key.split("|");
  try {
    const r = await fetch(`${API}/api/seats?${new URLSearchParams({ film_id, cinema, studio, date, time })}`);
    if (r.ok) getShow(key).sold = new Set(await r.json());
  } catch { console.error("Backend tidak bisa dihubungi."); }
}
function release(s, seat) { clearTimeout(s.held.get(seat)?.timer); s.held.delete(seat); }

wss.on("connection", (ws, req) => {
  ws.show = new URL(req.url, "http://x").searchParams.get("show");
  all({ type: "online", count: wss.clients.size });
  if (ws.show) loadSold(ws.show).then(() => sync(ws.show));
  ws.on("message", raw => {
    let m; try { m = JSON.parse(raw); } catch { return; }
    if (!ws.show) return;
    const s = getShow(ws.show), free = x => /^[A-Z]([1-9]|1[0-9])$/.test(x) && !s.sold.has(x);
    if (m.type === "hold") {
      if (!free(m.seat) || s.held.has(m.seat)) send(ws, { type: "error", text: "Kursi baru saja diambil orang lain." });
      else { const key = ws.show; s.held.set(m.seat, { ws, timer: setTimeout(() => { s.held.delete(m.seat); sync(key); }, HOLD_MS) }); }
    }
    if (m.type === "release" && s.held.get(m.seat)?.ws === ws) release(s, m.seat);
    if (m.type === "refresh") {
      [...s.held].forEach(([x, h]) => h.ws === ws && release(s, x));
      const key = ws.show;
      loadSold(key).then(() => { sync(key); all({ type: "message", text: "Data kursi diperbarui." }); });
    }
    sync(ws.show);
  });
  ws.on("close", () => {
    if (ws.show) { const s = getShow(ws.show); [...s.held].forEach(([x, h]) => h.ws === ws && release(s, x)); sync(ws.show); }
    all({ type: "online", count: wss.clients.size });
  });
});
setInterval(() => all({ type: "push", text: `${wss.clients.size} pengguna sedang berburu tiket.` }), 5000);
console.log("WebSocket aktif di ws://localhost:4000");
