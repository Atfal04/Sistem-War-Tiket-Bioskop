"use client";
import { useEffect, useState } from "react";
import { api, BASE, rupiah } from "../../lib/api";
import Poster from "../../components/Poster";

const empty = { title: "", genre: "", duration: "", price: "", times: "", cinemas: "", studios: "Studio 1", cast: "", director: "", synopsis: "", rating: "0", age: "13+", status: "now", poster: "" };
const groups = [
  ["1. Tentang film", "#ffde59", [["title", "Judul film"], ["genre", "Genre"], ["duration", "Durasi (menit)", "number"], ["rating", "Rating 0 sampai 10 (isi 0 jika belum ada)", "number"], ["age", "Batas usia"], ["director", "Sutradara"], ["cast", "Pemeran (pisahkan dengan koma)"]]],
  ["2. Jadwal dan harga", "#39ff14", [["status", "Status tayang"], ["price", "Harga tiket (Rp)", "number"], ["cinemas", "Bioskop (pisahkan dengan koma)"], ["studios", "Studio, contoh: Studio 1, Studio 2"], ["times", "Jam tayang, contoh: 13:00, 16:00"]]],
];
const split = v => v.split(",").map(x => x.trim()).filter(Boolean);
const tabs = { all: "Semua", now: "Sedang tayang", soon: "Akan tayang" };

export default function Kelola() {
  const [films, setFilms] = useState([]); const [form, setForm] = useState(empty);
  const [edit, setEdit] = useState(null); const [open, setOpen] = useState(false);
  const [msg, setMsg] = useState(""); const [tab, setTab] = useState("all"); const [q, setQ] = useState("");
  const load = () => api("/api/films").then(setFilms).catch(e => setMsg(e.message));
  useEffect(() => { load(); }, []);
  const close = () => { setForm(empty); setEdit(null); setOpen(false); };
  const set = (k, v) => setForm(f => ({ ...f, [k]: v }));
  async function run(fn, ok) { try { await fn(); setMsg(ok); close(); load(); } catch (e) { setMsg(e.message); } }
  function startEdit(f) {
    setEdit(f.id); setOpen(true); setMsg("");
    setForm({ ...empty, ...f, times: f.times.join(", "), cinemas: f.cinemas.join(", "), studios: [...new Set((f.studios ?? []).map(s => s.name))].join(", ") || "Studio 1" });
    window.scrollTo({ top: 0, behavior: "smooth" });
  }
  async function upload(file) {
    if (!file) return;
    const r = await fetch(BASE + "/api/posters", { method: "POST", body: file, headers: { "Content-Type": file.type, Authorization: `Bearer ${sessionStorage.getItem("token")}` } });
    const data = await r.json().catch(() => ({}));
    if (!r.ok) return setMsg(data.detail ?? "Poster gagal diunggah.");
    set("poster", data.path); setMsg("Poster terunggah. Tekan Simpan film.");
  }
  function save(e) {
    e.preventDefault();
    const body = { ...form, duration: +form.duration, price: +form.price, rating: +form.rating, times: split(form.times).sort(), cinemas: split(form.cinemas), studios: split(form.studios) };
    if (!body.times.length || !body.times.every(x => /^([01]\d|2[0-3]):[0-5]\d$/.test(x))) return setMsg("Tulis jam seperti 13:00, pisahkan dengan koma.");
    run(() => api(edit ? `/api/films/${edit}` : "/api/films", edit ? "PUT" : "POST", body), edit ? "Perubahan disimpan." : "Film baru ditambahkan.");
  }
  const field = ([k, label, type]) => (<label key={k} className="font-bold text-sm">{label}
    {k === "status" ? <select value={form.status} onChange={e => set(k, e.target.value)} className="block w-full border-[3px] border-black bg-white p-2"><option value="now">Sedang tayang</option><option value="soon">Akan tayang</option></select>
      : <input required type={type ?? "text"} value={form[k]} min={k === "rating" ? "0" : "1"} step={k === "rating" ? "0.1" : undefined} onChange={e => set(k, e.target.value)} />}
  </label>);
  const count = k => k === "all" ? films.length : films.filter(f => f.status === k).length;
  const shown = films.filter(f => (tab === "all" || f.status === tab) && f.title.toLowerCase().includes(q.toLowerCase()));
  return (<>
    <header className="band bg-black text-white flex flex-wrap justify-between items-center gap-8">
      <h1><span className="tape bg-white text-black -rotate-2">Kelola</span><br /><span className="tape bg-[#ff00e5] text-black rotate-1 md:ml-10">Film</span></h1>
      <div className="stub text-black !bg-[#ffde59] rotate-2 text-center">
        <p className="text-6xl font-extrabold">{films.length}</p><p className="font-bold uppercase">film terdaftar</p>
        <button className="btn mt-3" onClick={() => { close(); setOpen(true); setMsg(""); }}>+ Tambah film</button>
      </div>
    </header>
    <div className="band grid gap-6">
      {msg && <p role="status" className="stub !bg-[#00e5ff] font-bold">{msg}</p>}
      {open && (<form onSubmit={save} className="grid gap-6">
        <h2 className="text-3xl">{edit ? `Ubah: ${form.title}` : "Tambah film baru"}</h2>
        {groups.map(([title, color, fields]) => (<fieldset key={title} className="stub">
          <p className="inline-block border-[3px] border-black px-3 py-1 mb-3 font-extrabold uppercase" style={{ background: color }}>{title}</p>
          <div className="grid sm:grid-cols-2 gap-4">{fields.map(field)}</div>
          {title.startsWith("1") && <label className="block font-bold text-sm mt-4">Sinopsis<textarea required rows={3} value={form.synopsis} onChange={e => set("synopsis", e.target.value)} className="block w-full border-[3px] border-black p-2" /></label>}
        </fieldset>))}
        <fieldset className="stub flex flex-wrap gap-6 items-start">
          <div className="flex-1 min-w-60 grid gap-3">
            <p className="justify-self-start border-[3px] border-black px-3 py-1 font-extrabold uppercase bg-[#ff00e5]">3. Poster</p>
            <label className="font-bold text-sm">Unggah gambar (JPG, PNG, WEBP)<input type="file" accept="image/jpeg,image/png,image/webp" onChange={e => upload(e.target.files[0])} /></label>
            <label className="font-bold text-sm">Atau tempel link poster<input value={form.poster} onChange={e => set("poster", e.target.value)} /></label>
          </div>
          <div className="w-32"><Poster film={{ ...form, id: edit ?? 0 }} /></div>
        </fieldset>
        <div className="flex gap-3"><button className="btn">Simpan film</button><button type="button" className="btn !bg-white" onClick={close}>Batal</button></div>
      </form>)}
      <div className="flex flex-wrap gap-3 items-center">
        {Object.entries(tabs).map(([k, v]) => <button key={k} aria-pressed={tab === k} onClick={() => setTab(k)}
          className={`border-[3px] border-black px-4 py-2 font-extrabold uppercase text-sm ${tab === k ? "bg-black text-white" : "bg-white hover:bg-[#ffde59]"}`}>{v} ({count(k)})</button>)}
        <div className="flex-1 min-w-52"><input aria-label="Cari judul film" placeholder="Cari judul film..." value={q} onChange={e => setQ(e.target.value)} /></div>
      </div>
      {!shown.length && <p className="stub">Tidak ada film yang cocok.</p>}
      <ul className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-6">{shown.map(f => (<li key={f.id} className="stub flex flex-col gap-2">
        <Poster film={f} />
        <p className="font-extrabold uppercase leading-tight">{f.title}</p>
        <p><span className={`border-2 border-black px-2 text-sm font-bold ${f.status === "now" ? "bg-[#39ff14]" : "bg-[#ffde59]"}`}>{tabs[f.status]}</span></p>
        <p className="text-sm">{f.duration} menit, {f.age}<br />{rupiah(f.price)}, {f.times.join(" / ")}</p>
        <div className="mt-auto grid grid-cols-2 gap-2">
          <button className="btn !px-2" onClick={() => startEdit(f)}>Ubah</button>
          <button className="btn !bg-white !px-2" onClick={() => confirm(`Hapus ${f.title}?`) && run(() => api(`/api/films/${f.id}`, "DELETE"), "Film dihapus.")}>Hapus</button>
        </div>
      </li>))}</ul>
    </div>
  </>);
}
