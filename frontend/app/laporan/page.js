"use client";
import { useEffect, useState } from "react";
import { api, rupiah, BASE } from "../../lib/api";
import SalesChart, { periods } from "../../components/SalesChart";

const actions = [
  ["POST /api/auth/login", "Masuk akun"], ["POST /api/auth/register", "Daftar akun"], ["POST /api/bookings", "Memesan tiket"],
  ["GET /api/bookings", "Melihat tiket"], ["GET /api/seats", "Melihat kursi"], ["POST /api/films/", "Mengirim ulasan"],
  ["POST /api/films", "Menambah film"], ["PUT /api/films", "Mengubah film"], ["DELETE /api/films", "Menghapus film"],
  ["POST /api/posters", "Mengunggah poster"],
];
const describe = e => actions.find(([k]) => e.startsWith(k))?.[1];

function Ranking({ title, rows, color }) {
  const max = Math.max(1, ...rows.map(r => r.revenue));
  return (<section className="stub"><h2 className="text-2xl mb-3">{title}</h2>
    {!rows.length && <p>Belum ada penjualan pada periode ini.</p>}
    {rows.map((r, i) => (<div key={r.name} className="mb-4">
      <p className="flex justify-between gap-3 flex-wrap"><b>{i + 1}. {r.name}</b><span>{r.tickets} tiket, <b>{rupiah(r.revenue)}</b></span></p>
      <div className="border-[3px] border-black h-5 bg-white"><div className="h-full" style={{ width: `${r.revenue / max * 100}%`, background: color }} /></div>
    </div>))}
  </section>);
}

export default function Laporan() {
  const [d, setD] = useState(); const [logs, setLogs] = useState([]); const [err, setErr] = useState("");
  useEffect(() => { api("/api/audit-logs").then(x => setLogs(x ?? [])).catch(e => setErr(e.message)); }, []);
  async function unduh() {
    const r = await fetch(BASE + "/api/reports/export", { headers: { Authorization: `Bearer ${sessionStorage.getItem("token")}` } });
    if (!r.ok) return setErr("Gagal mengunduh laporan.");
    const a = document.createElement("a"); a.href = URL.createObjectURL(await r.blob()); a.download = "laporan.csv"; a.click();
  }
  const activity = logs.filter(l => describe(l.endpoint)).slice(0, 15);
  const cards = [["Pendapatan", rupiah(d?.revenue ?? 0), "#39ff14"], ["Tiket terjual", d?.tickets ?? 0, "#ffde59"],
    ["Transaksi", d?.transactions ?? 0, "#ff00e5"], ["Rata-rata per transaksi", rupiah(d?.transactions ? Math.round(d.revenue / d.transactions) : 0), "#00e5ff"]];
  return (<>
    <header className="band bg-black text-white flex flex-wrap justify-between items-center gap-8">
      <h1><span className="tape bg-[#ffde59] text-black -rotate-2">Laporan</span><br /><span className="tape bg-[#ff00e5] text-black rotate-1 md:ml-10">Penjualan</span></h1>
      <div className="stub text-black !bg-[#39ff14] rotate-2 max-w-sm">
        <p className="font-bold">Pilih periode pada grafik. Semua angka di halaman ini mengikuti periode tersebut.</p>
        <button className="btn !bg-white mt-3" onClick={unduh}>Unduh CSV (semua periode)</button>
      </div>
    </header>
    <div className="marquee" aria-hidden="true"><div>{"Pantau penjualan tiket  ★  ".repeat(16)}</div></div>
    <div className="band grid gap-8">
      {err && <p role="alert" className="stub !bg-[#ff3b3b] font-bold">{err}</p>}
      <div><p className="font-extrabold uppercase mb-3">Ringkasan: {periods[d?.period] ?? "..."}</p>
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-5">{cards.map(([k, v, c]) =>
          <div key={k} className="stub" style={{ background: c }}><p className="font-bold uppercase text-sm">{k}</p><p className="text-2xl lg:text-3xl font-extrabold break-words">{v}</p></div>)}</div></div>
      <SalesChart onData={setD} />
      <Ranking title="Film terlaris" rows={d?.films ?? []} color="#ff00e5" />
      <div className="grid md:grid-cols-2 gap-6 items-start">
        <Ranking title="Per bioskop" rows={d?.cinemas ?? []} color="#39ff14" />
        <Ranking title="Metode pembayaran" rows={d?.methods ?? []} color="#ffde59" />
      </div>
      <section className="stub"><h2 className="text-2xl mb-1">Aktivitas terbaru</h2><p className="mb-3">15 kegiatan penting terakhir.</p>
        <div className="overflow-x-auto"><table className="w-full text-left"><thead><tr className="border-b-[3px] border-black uppercase text-sm"><th className="py-2">Waktu</th><th>Kegiatan</th><th>Hasil</th></tr></thead>
          <tbody>{activity.map((l, i) => (<tr key={i} className="border-b border-black"><td className="py-2">{new Date(l.time).toLocaleString("id-ID")}</td><td className="font-bold">{describe(l.endpoint)}</td>
            <td><span className={`border-2 border-black px-2 font-bold ${l.status_code < 400 ? "bg-[#39ff14]" : "bg-[#ff00e5]"}`}>{l.status_code < 400 ? "Berhasil" : "Gagal"}</span></td></tr>))}</tbody></table></div>
        <details className="mt-4"><summary className="cursor-pointer font-bold">Catatan teknis (audit log)</summary>
          <ul className="text-sm mt-2">{logs.slice(0, 50).map((l, i) => <li key={i}>{new Date(l.time).toLocaleString("id-ID")} | {l.ip_address} | {l.endpoint} | {l.status_code}</li>)}</ul></details>
      </section>
    </div>
  </>);
}
