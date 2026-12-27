"use client";
import { useEffect, useState } from "react";
import { api, rupiah } from "../lib/api";

export const periods = { today: "Hari ini", week: "Minggu ini", month: "Bulan ini", year: "Tahun ini", all: "Semua" };
const unit = { today: "jam", week: "hari", month: "tanggal", year: "bulan", all: "tahun" };
const short = n => n >= 1e6 ? `${+(n / 1e6).toFixed(1)} jt` : n >= 1e3 ? `${+(n / 1e3).toFixed(0)} rb` : n;

export default function SalesChart({ onData }) {
  const [period, setPeriod] = useState("week"); const [metric, setMetric] = useState("revenue");
  const [data, setData] = useState(); const [pick, setPick] = useState(null); const [err, setErr] = useState("");
  useEffect(() => {
    let active = true; setPick(null);
    const load = () => api(`/api/reports/sales?period=${period}`)
      .then(d => { if (active) { setData(d); setErr(""); onData?.(d); } })
      .catch(e => active && setErr(e.message));
    load(); const timer = setInterval(load, 10000);
    return () => { active = false; clearInterval(timer); };
  }, [period]);
  const points = data?.period === period ? data.points : [];
  const max = Math.max(1, ...points.map(p => p[metric]));
  const show = v => metric === "revenue" ? rupiah(v) : `${v} tiket`;
  const chip = active => `border-[3px] border-black px-3 py-1.5 text-sm font-extrabold uppercase ${active ? "bg-black text-white" : "bg-white hover:bg-[#ffde59]"}`;
  return (<section className="stub" aria-label="Grafik penjualan">
    <div className="flex flex-wrap justify-between items-center gap-3 mb-4">
      <h2 className="text-3xl">Grafik penjualan</h2>
      <div className="flex gap-2">{[["revenue", "Pendapatan"], ["tickets", "Tiket"]].map(([k, v]) =>
        <button key={k} aria-pressed={metric === k} onClick={() => setMetric(k)} className={chip(metric === k)}>{v}</button>)}</div>
    </div>
    <div className="flex flex-wrap gap-2 mb-4">{Object.entries(periods).map(([k, v]) =>
      <button key={k} aria-pressed={period === k} onClick={() => setPeriod(k)} className={chip(period === k)}>{v}</button>)}</div>
    {err && <p role="alert" className="font-bold text-red-700">{err}</p>}
    <p role="status" className="font-bold mb-2">{pick ? `${unit[period]} ${pick.label}: ${rupiah(pick.revenue)}, ${pick.tickets} tiket`
      : `Total ${show(points.reduce((n, p) => n + p[metric], 0))}. Sentuh batang untuk melihat rinciannya.`}</p>
    <div className="flex gap-2">
      <div className="flex flex-col justify-between text-xs font-bold text-right h-64 shrink-0"><span>{short(max)}</span><span>{short(max / 2)}</span><span>0</span></div>
      <div className="flex-1 overflow-x-auto">
        <div className="flex items-end gap-1 h-64 border-l-[3px] border-b-[3px] border-black px-1" style={{ minWidth: points.length * 26 }}>
          {points.map((p, i) => (<button key={i} title={`${p.label}: ${show(p[metric])}`} aria-label={`${p.label}: ${show(p[metric])}`}
            onMouseEnter={() => setPick(p)} onFocus={() => setPick(p)} onClick={() => setPick(p)} onMouseLeave={() => setPick(null)}
            className="flex-1 h-full flex items-end !translate-y-0">
            <span className="block w-full border-black bg-[#ff00e5] hover:bg-[#39ff14]" style={{ height: `${p[metric] / max * 100}%`, borderWidth: p[metric] ? 3 : 0 }} />
          </button>))}
        </div>
        <div className="flex gap-1 px-1 text-xs font-bold" style={{ minWidth: points.length * 26 }}>{points.map((p, i) => <span key={i} className="flex-1 text-center">{p.label}</span>)}</div>
      </div>
    </div>
  </section>);
}
