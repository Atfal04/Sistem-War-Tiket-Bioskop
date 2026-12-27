export const BASE = process.env.NODE_ENV === "test" ? "" : process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
// Data contoh, dipakai selama backend belum ada
let films = [
  { id: 1, title: "Laskar Senja", genre: "Drama", duration: 118, price: 40000, status: "now", cinemas: ["Cinema Panakkukang", "Cinema Pettarani"], times: ["13:00", "16:00", "19:00"], cast: "Raka Pratama, Nadia Putri", director: "Andi Saputra", rating: 8.2, age: "13+", synopsis: "Sekelompok sahabat di pesisir berjuang menyelamatkan sekolah mereka.", poster: "/posters/laskar-senja.jpg" },
  { id: 2, title: "Orbit Terakhir", genre: "Fiksi ilmiah", duration: 132, price: 45000, status: "now", cinemas: ["Cinema Tamalanrea", "Cinema Panakkukang"], times: ["14:15", "17:45", "21:15"], cast: "Dimas Arya, Sinta Maharani", director: "Lia Kurniawan", rating: 7.9, age: "13+", synopsis: "Seorang astronaut harus memilih antara pulang atau menyelesaikan misinya.", poster: "/posters/orbit-terakhir.jpg" },
  { id: 3, title: "Rumah di Ujung Kabut", genre: "Horor", duration: 105, price: 40000, status: "soon", cinemas: ["Cinema Pettarani"], times: ["20:00"], cast: "Ayu Lestari, Bima Saka", director: "Reza Fahlevi", rating: 0, age: "17+", synopsis: "Sebuah keluarga menempati rumah tua yang menyimpan rahasia.", poster: "/posters/rumah-di-ujung-kabut.jpg" },
  { id: 4, title: "Jejak Hujan", genre: "Romantis", duration: 110, price: 40000, status: "now", cinemas: ["Cinema Panakkukang", "Cinema Pettarani"], times: ["12:30", "15:30", "20:30"], cast: "Pemeran contoh", director: "Sutradara contoh", rating: 7.5, age: "13+", synopsis: "Sinopsis contoh.", poster: "/posters/jejak-hujan.jpg" },
  { id: 5, title: "Kode Merah", genre: "Aksi", duration: 110, price: 40000, status: "now", cinemas: ["Cinema Panakkukang", "Cinema Pettarani"], times: ["12:30", "15:30", "20:30"], cast: "Pemeran contoh", director: "Sutradara contoh", rating: 8.0, age: "13+", synopsis: "Sinopsis contoh.", poster: "/posters/kode-merah.jpg" },
  { id: 6, title: "Pulau Cahaya", genre: "Petualangan", duration: 110, price: 40000, status: "soon", cinemas: ["Cinema Panakkukang", "Cinema Pettarani"], times: ["12:30", "15:30", "20:30"], cast: "Pemeran contoh", director: "Sutradara contoh", rating: 0, age: "13+", synopsis: "Sinopsis contoh.", poster: "/posters/pulau-cahaya.jpg" },
];
export const cinemas = ["Cinema Panakkukang", "Cinema Pettarani", "Cinema Tamalanrea"];
const sample = ["C4", "C5"]; // kursi contoh yang sudah terisi
const logs = [];

// Di mode contoh, tiket disimpan di browser agar tidak hilang saat dimuat ulang
const saved = () => { try { return JSON.parse(localStorage.getItem("tickets2")) ?? []; } catch { return []; } };
const sameShow = (t, q) => t.film_id === +q.film_id && t.date === q.date && t.cinema === q.cinema && t.studio === q.studio && t.time === q.time;
const takenSeats = q => [...sample, ...saved().filter(t => sameShow(t, q)).flatMap(t => t.seats)];

function mock(path, method, body) {
  logs.unshift({ time: new Date().toISOString(), endpoint: `${method} ${path}`, status_code: 200 });
  const [route, query] = path.split("?");
  const [, res, id] = route.split("/").slice(1);
  if (res === "films") {
    if (method === "GET") return id ? films.find(f => f.id === +id) : films;
    if (method === "DELETE") { films = films.filter(f => f.id !== +id); return null; }
    const fid = id ? +id : Date.now();
    const film = { ...body, id: fid };
    films = id ? films.map(f => f.id === fid ? film : f) : [...films, film];
    return film;
  }
  if (res === "seats") return takenSeats(Object.fromEntries(new URLSearchParams(query)));
  if (res === "bookings") {
    const me = JSON.parse(sessionStorage.getItem("user"));
    const mine = saved().filter(t => t.email === me.email);
    if (method === "GET") return id ? mine.find(t => t.token === id) ?? null : mine;
    const film = films.find(f => f.id === body.film_id);
    if (body.seats.some(x => takenSeats(body).includes(x))) throw new Error("Kursi sudah dipesan.");
    const t = { ...body, token: crypto.randomUUID(), email: me.email, name: me.name, film: film.title, total: film.price * body.seats.length };
    localStorage.setItem("tickets2", JSON.stringify([t, ...saved()]));
    return t;
  }
  if (res === "stats") {
    const all = saved();
    return { films: films.length, sold: all.reduce((n, t) => n + t.seats.length, 0), revenue: all.reduce((n, t) => n + t.total, 0) };
  }
  if (res === "audit-logs") return logs;
}

// Akun untuk data contoh saja. Pemeriksaan asli harus dilakukan di backend.
const ADMIN = { email: "admin@bioskop.test", password: "admin12345", name: "Admin" };
const hash = async t => [...new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(t)))].map(b => b.toString(16).padStart(2, "0")).join("");
async function mockAuth(path, { name, email, password }) {
  const users = JSON.parse(localStorage.getItem("accounts") ?? "{}");
  const key = email.trim().toLowerCase();
  if (path.endsWith("/register")) {
    if (users[key] || key === ADMIN.email) throw new Error("Email sudah terdaftar. Silakan masuk.");
    users[key] = { name, hash: await hash(password) };
    localStorage.setItem("accounts", JSON.stringify(users));
    return {};
  }
  const admin = key === ADMIN.email && password === ADMIN.password;
  if (!admin && users[key]?.hash !== await hash(password)) throw new Error("Email atau kata sandi salah.");
  return { access_token: "contoh", user: { email: key, name: admin ? ADMIN.name : users[key].name, role: admin ? "admin" : "user" } };
}

export async function api(path, method = "GET", body) {
  if (!BASE && path.startsWith("/api/auth/")) return mockAuth(path, body);
  if (!BASE) return structuredClone(mock(path, method, body));
  const token = typeof window !== "undefined" ? sessionStorage.getItem("token") : null;
  const r = await fetch(BASE + path, {
    method, cache: "no-store",
    headers: { "Content-Type": "application/json", ...(token && { Authorization: `Bearer ${token}` }) },
    body: body && JSON.stringify(body),
  });
  const data = r.status === 204 ? null : await r.json().catch(() => null);
  // Sesi habis: kembali ke halaman masuk, bukan menampilkan error yang membingungkan
  if (r.status === 401 && !path.startsWith("/api/auth/") && typeof window !== "undefined") {
    sessionStorage.removeItem("user"); sessionStorage.removeItem("token"); location.assign("/login");
  }
  if (!r.ok) throw new Error(typeof data?.detail === "string" ? data.detail : `Permintaan gagal (${r.status}). Periksa isian lalu coba lagi.`);
  return data;
}
export const rupiah = n => "Rp" + n.toLocaleString("id-ID");
