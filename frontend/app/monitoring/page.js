"use client";
import { useEffect, useState } from "react";
import { api, rupiah } from "../../lib/api";
import SalesChart from "../../components/SalesChart";
export default function Operasional() {
  const [d, setD] = useState(); const [online, setOnline] = useState(0); const [live, setLive] = useState(false);
  const [feed, setFeed] = useState([]); const [code, setCode] = useState(""); const [check, setCheck] = useState("");
  const load = () => api("/api/admin/overview").then(setD).catch(e => setCheck(e.message));
  useEffect(() => {
    load(); const timer = setInterval(load, 5000);
    const ws = new WebSocket(process.env.NEXT_PUBLIC_WS_URL || `ws://${location.hostname}:4000`);
    ws.onopen = () => setLive(true); ws.onclose = () => setLive(false);
    ws.onmessage = e => { const m = JSON.parse(e.data); m.type === "online" ? setOnline(m.count) : setFeed(f => [m, ...f].slice(0, 8)); };
    return () => { clearInterval(timer); ws.onclose = null; ws.close(); };
  }, []);
  async function verify(e) {
    e.preventDefault();
    try { const t = await api(`/api/bookings/${encodeURIComponent(code.trim())}`); setCheck(`VALID: ${t.name}, ${t.film}, ${t.studio}, ${t.date} ${t.time}, kursi ${t.seats.join(", ")}`); }
    catch (x) { setCheck(x.message); }
  }
  const cards = [["Pendapatan", rupiah(d?.revenue ?? 0), "#39ff14"], ["Tiket terjual", d?.sold ?? 0, "#ffde59"], ["Transaksi", d?.transactions ?? 0, "#ff00e5"], ["Koneksi aktif", online, "#00e5ff"]];
  return (<div className="grid gap-8">
    <div className="stub !bg-black text-white flex justify-between flex-wrap gap-2"><h1 className="text-4xl">Pusat operasional</h1><p className="font-bold">{live ? "● Terhubung" : "○ Terputus"}</p></div>
    <div className="grid grid-cols-2 lg:grid-cols-4 gap-5">{cards.map(([k, v, c]) => <div key={k} className="stub" style={{ background: c }}><p className="font-bold uppercase">{k}</p><p className="text-3xl font-extrabold">{v}</p></div>)}</div>
    <SalesChart />
    <section className="stub"><h2 className="text-2xl mb-3">Keterisian jadwal</h2>
      {!d?.shows.length && <p>Belum ada penjualan.</p>}
      {d?.shows.map((s, i) => (<div key={i} className="mb-3"><p><b>{s.film}</b>, {s.cinema}, {s.studio}, {s.date} {s.time}: {s.sold}/{s.capacity} {s.sold >= s.capacity && <b>PENUH</b>}</p>
        <div className="border-[3px] border-black h-5"><div className="h-full bg-[#ff00e5]" style={{ width: `${s.sold / s.capacity * 100}%` }} /></div></div>))}
    </section>
    <div className="grid md:grid-cols-2 gap-6 items-start">
      <section className="stub"><h2 className="text-2xl mb-3">Transaksi terbaru</h2>{d?.recent.map(t => <p key={t.token} className="border-b-2 border-black py-2">{t.name}: {t.film}, {t.seats} kursi, {rupiah(t.total)} ({t.method})</p>)}</section>
      <div className="grid gap-6">
        <form onSubmit={verify} className="stub grid gap-3"><h2 className="text-2xl">Cek tiket di pintu</h2><input required aria-label="Kode tiket" placeholder="Kode tiket dari QR" value={code} onChange={e => setCode(e.target.value)} /><button className="btn">Periksa</button><p role="status" className="font-bold">{check}</p></form>
        <section className="stub"><h2 className="text-2xl mb-3">Aktivitas langsung</h2>{feed.map((m, i) => <p key={i}>[{new Date(m.timestamp).toLocaleTimeString("id-ID")}] {m.text}</p>)}</section>
      </div>
    </div>
  </div>);
}
