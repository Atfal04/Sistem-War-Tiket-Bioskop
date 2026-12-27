"use client";
import { useEffect, useRef, useState } from "react";
import { useRouter } from "next/navigation";
import QRCode from "qrcode";
import { api, rupiah } from "../lib/api";
const methods = ["QRIS", "m-Banking", "E-wallet"];

export default function SeatMap({ film, room, show, onClose }) {
  const router = useRouter(); const ws = useRef(null); const box = useRef(null); const order = useRef(null);
  const [seats, setSeats] = useState(null); const [msg, setMsg] = useState(""); const [busy, setBusy] = useState(false);
  const [step, setStep] = useState("seats"); const [method, setMethod] = useState(""); const [qr, setQr] = useState("");
  useEffect(() => {
    if (!box.current.open) box.current.showModal();
    const key = [film.id, show.cinema, show.studio, show.date, show.time].join("|");
    const base = process.env.NEXT_PUBLIC_WS_URL || `ws://${location.hostname}:4000`;
    const s = new WebSocket(`${base}?show=${encodeURIComponent(key)}`); ws.current = s;
    s.onclose = () => { setSeats(null); setMsg("Koneksi terputus. Pastikan server WebSocket berjalan, lalu buka ulang."); };
    s.onmessage = e => {
      const m = JSON.parse(e.data);
      if (m.type === "seats") { setSeats(m); if (!m.mine.length && !order.current) setStep("seats"); }
      if (m.type === "error") { setMsg(m.text); setBusy(false); setStep("seats"); order.current = null; }
    };
    return () => { s.onclose = null; s.close(); };
  }, []);
  const say = data => { setMsg(""); ws.current.send(JSON.stringify(data)); };
  const mine = seats?.mine ?? []; const total = mine.length * film.price;
  async function choose(x) {
    setMethod(x);
    setQr(x === "QRIS" ? await QRCode.toDataURL(`SIMULASI PEMBAYARAN, bukan QRIS asli. Total ${rupiah(total)}`, { width: 220 }) : "");
  }
  async function pay() {
    if (new Date(`${show.date}T${show.time}`) < new Date()) return setMsg("Jam tayang sudah lewat.");
    setBusy(true); order.current = true;
    try {
      const t = await api("/api/bookings", "POST", { film_id: film.id, ...show, seats: mine, method });
      say({ type: "refresh" }); router.push(`/tickets/${t.token}#baru`);
    } catch (x) { order.current = null; setBusy(false); setStep("seats"); say({ type: "refresh" }); setMsg(x.message); }
  }
  return (<dialog ref={box} onCancel={e => { e.preventDefault(); if (!busy) onClose(); }}
    className="stub m-auto w-[min(94vw,560px)] max-h-[92vh] overflow-y-auto text-black backdrop:bg-black/70">
    <div className="mb-3">
      <p className="font-bold text-right text-sm">{film.title}<br />{show.cinema}, {show.studio}, {show.date}, {show.time}</p>
    </div>
    <p role="status" className="font-bold text-red-700">{msg}</p>
    {seats && seats.sold.length >= room.rows * room.cols && <p className="font-bold text-center">Studio penuh. Pilih jadwal lain.</p>}
    {!seats ? <p>{msg ? "" : "Menghubungkan ke kursi..."}</p> : step === "seats" ? (<>
      <div className="mb-3 text-center border-4 border-black bg-[#ffffff] font-bold">Layar</div>
      <div className="overflow-x-auto pb-2"><div className="grid gap-1 min-w-max" style={{ gridTemplateColumns: `repeat(${room.cols}, 2.5rem)` }}>
        {Array.from({ length: room.rows * room.cols }, (_, i) => String.fromCharCode(65 + Math.floor(i / room.cols)) + (i % room.cols + 1)).map(x => {
          const sold = seats.sold.includes(x), other = seats.others.includes(x), own = mine.includes(x);
          return (<button key={x} disabled={sold || other} aria-pressed={own} onClick={() => say({ type: own ? "release" : "hold", seat: x })}
            className={`border-2 border-black py-2 text-sm font-bold cursor-pointer transition disabled:cursor-not-allowed enabled:hover:-translate-y-0.5 enabled:hover:shadow-[3px_3px_0_#000] ${sold ? "bg-black text-white line-through" : other ? "bg-[#ff00e5] text-black" : own ? "bg-[#ffde59] shadow-[3px_3px_0_#000]" : "bg-white enabled:hover:bg-[#ffde59]"}`}>{x}</button>);
        })}
      </div></div>
      <p className="text-center mt-3 text-xs">Kuning: pilihanmu. Magenta: dipilih orang lain. Hitam: terjual. Ditahan 5 menit.</p>
      <div className="grid gap-4 mt-4 text-center">
        <b>{mine.length} kursi, {rupiah(total)}</b>
        <button className="btn w-full" disabled={!mine.length} onClick={() => { setMsg(""); setStep("pay"); }}>Lanjut bayar</button>
      </div>
    </>) : (<>
      <h2 className="text-3xl mb-2">Pembayaran</h2>
      <p>Kursi {mine.join(", ")}. Total <b>{rupiah(total)}</b></p>
      <p className="text-sm mb-3">Ini simulasi. Tidak ada uang yang ditarik.</p>
      <div className="grid gap-3">{methods.map(x => (
        <button key={x} aria-pressed={method === x} disabled={busy} onClick={() => choose(x)}
          className={`border-[3px] border-black p-3 text-left font-black uppercase ${method === x ? "bg-[#39ff14] shadow-[4px_4px_0_#000]" : "bg-white enabled:hover:bg-[#39ff14]"}`}>{x}</button>))}
      </div>
      {method === "QRIS" && qr && <img src={qr} alt="QR simulasi pembayaran" className="mx-auto mt-3 border-4 border-black" />}
      {method && method !== "QRIS" && <p className="mt-3">Tekan tombol di bawah untuk mensimulasikan pembayaran lewat {method}.</p>}
      <button className="btn w-full mt-4" disabled={!method || busy} onClick={pay}>{busy ? "Memproses..." : "Bayar sekarang"}</button>
    </>)}
      <button className="btn !bg-white w-full mt-4" disabled={busy} onClick={step === "pay" ? () => setStep("seats") : onClose}>Kembali</button>
  </dialog>);
}
