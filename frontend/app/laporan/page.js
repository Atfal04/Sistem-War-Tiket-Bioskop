"use client";
import { useEffect, useState } from "react";
import { api, rupiah } from "../../lib/api";
export default function Laporan() {
  const [d, setD] = useState(); const [logs, setLogs] = useState([]); const [err, setErr] = useState("");
  useEffect(() => {
    api("/api/reports/summary").then(setD).catch(e => setErr(e.message));
    api("/api/audit-logs").then(x => setLogs(x ?? [])).catch(e => setErr(e.message));
  }, []);
  async function unduh() {
    const r = await fetch(process.env.NEXT_PUBLIC_API_URL + "/api/reports/export", { headers: { Authorization: `Bearer ${sessionStorage.getItem("token")}` } });
    if (!r.ok) return setErr("Gagal mengunduh laporan.");
    const a = document.createElement("a"); a.href = URL.createObjectURL(await r.blob()); a.download = "laporan.csv"; a.click();
  }
  return (<>
    <h1 className="text-3xl mb-4">Laporan</h1>
    <p role="alert">{err}</p>
    {d && <p className="stub mb-4">{d.sold} tiket, pendapatan {rupiah(d.revenue ?? 0)}</p>}
    <table className="w-full text-left mb-4"><tbody>{(d?.per_film ?? []).map(r => <tr key={r.film}><td>{r.film}</td><td>{r.sold} tiket</td><td>{rupiah(r.revenue)}</td></tr>)}</tbody></table>
    <button className="btn" onClick={unduh}>Unduh CSV</button>
    <h2 className="text-2xl mt-8 mb-2">Riwayat aktivitas</h2>
    <div className="overflow-x-auto"><table className="w-full text-left"><tbody>{logs.slice(0, 50).map((l, i) => <tr key={i}><td>{new Date(l.time).toLocaleString("id-ID")}</td><td>{l.endpoint}</td><td>{l.status_code}</td></tr>)}</tbody></table></div>
  </>);
}
