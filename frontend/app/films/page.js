"use client";
import { useEffect, useState } from "react";
import { api, BASE } from "../../lib/api";
import Poster from "../../components/Poster";
const empty = { title: "", genre: "", duration: "", price: "", times: "", cinemas: "", studios: "Studio 1", cast: "", director: "", synopsis: "", rating: "0", age: "13+", status: "now", poster: "" };
const labels = { title: "Judul", genre: "Genre", duration: "Durasi (menit)", price: "Harga tiket", times: "Jam tayang (13:00, 16:00)", cinemas: "Bioskop (pisahkan dengan koma)", studios: "Studio (contoh: Studio 1, Studio 2)", cast: "Pemeran", director: "Sutradara", synopsis: "Sinopsis", rating: "Rating (0-10)", age: "Batas usia", status: "Status (now atau soon)", poster: "Link poster (opsional)" };
const split = v => v.split(",").map(x => x.trim()).filter(Boolean);
export default function Kelola() {
  const [films, setFilms] = useState([]); const [form, setForm] = useState(empty);
  const [edit, setEdit] = useState(null); const [msg, setMsg] = useState("");
  const load = () => api("/api/films").then(setFilms).catch(e => setMsg(e.message));
  useEffect(() => { load(); }, []);
  const reset = () => { setForm(empty); setEdit(null); };
  async function run(fn, ok) { try { await fn(); setMsg(ok); reset(); load(); } catch (e) { setMsg(e.message); } }
  async function upload(file) {
    if (!file) return;
    const r = await fetch(BASE + "/api/posters", { method: "POST", body: file, headers: { "Content-Type": file.type, Authorization: `Bearer ${sessionStorage.getItem("token")}` } });
    const data = await r.json().catch(() => ({}));
    if (!r.ok) return setMsg(data.detail ?? "Poster gagal diunggah.");
    setForm(f => ({ ...f, poster: data.path })); setMsg("Poster terunggah. Tekan Simpan film.");
  }
  function save(e) {
    e.preventDefault();
    const body = { ...form, duration: +form.duration, price: +form.price, rating: +form.rating, times: split(form.times).sort(), cinemas: split(form.cinemas), studios: split(form.studios) };
    if (!["now", "soon"].includes(body.status)) return setMsg("Status harus now atau soon.");
    if (!body.times.length || !body.times.every(x => /^([01]\d|2[0-3]):[0-5]\d$/.test(x))) return setMsg("Tulis jam seperti 13:00, pisahkan dengan koma.");
    run(() => api(edit ? `/api/films/${edit}` : "/api/films", edit ? "PUT" : "POST", body), "Film disimpan.");
  }
  return (<>
    <h1 className="text-3xl font-extrabold mb-4">Kelola film</h1>
    <form onSubmit={save} className="stub grid sm:grid-cols-2 gap-3">
      {Object.keys(empty).map(k => (<label key={k}>{labels[k]}
        <input required={k !== "poster"} value={form[k]} minLength={k === "title" ? 3 : undefined} min={k === "rating" ? "0" : "1"} step={k === "rating" ? "0.1" : undefined}
          type={["duration", "price", "rating"].includes(k) ? "number" : "text"}
          onChange={e => setForm({ ...form, [k]: e.target.value })} /></label>))}
      <label>Unggah gambar poster<input type="file" accept="image/jpeg,image/png,image/webp" onChange={e => upload(e.target.files[0])} /></label>
      {form.poster && <div className="w-24"><Poster film={{ ...form, id: 0 }} /></div>}
      <div className="self-end flex gap-2"><button className="btn">Simpan film</button>
        {edit && <button type="button" onClick={reset}>Batal</button>}</div>
    </form>
    <p role="status" className="my-3">{msg}</p>
    <ul>{films.map(f => (<li key={f.id} className="flex gap-4 py-2 border-b border-black">
      <span className="flex-1">{f.title}</span>
      <button onClick={() => { setEdit(f.id); setForm({ ...empty, ...f, times: f.times.join(", "), cinemas: f.cinemas.join(", "), studios: [...new Set((f.studios ?? []).map(s => s.name))].join(", ") || "Studio 1" }); }}>Ubah</button>
      <button onClick={() => confirm(`Hapus ${f.title}?`) && run(() => api(`/api/films/${f.id}`, "DELETE"), "Film dihapus.")}>Hapus</button>
    </li>))}</ul>
  </>);
}
