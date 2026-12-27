"use client";
import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";
import QRCode from "qrcode";
import { api, rupiah } from "../../../lib/api";
export default function Ticket() {
  const { token } = useParams();
  const [t, setT] = useState(); const [qr, setQr] = useState(""); const [fresh, setFresh] = useState(false);
  const [err, setErr] = useState("");
  useEffect(() => {
    setFresh(location.hash === "#baru");
    api(`/api/bookings/${token}`).then(async x => {
      setT(x ?? null);
      if (x) setQr(await QRCode.toDataURL(`WAR TICKET BIOSKOP\nNama: ${x.name}\nFilm: ${x.film}\nBioskop: ${x.cinema}\nTanggal: ${x.date}\nJam: ${x.time}\nKursi: ${x.seats.join(", ")}\nKode: ${x.token}`, { width: 280 }));
    }).catch(e => setErr(e.message));
  }, [token]);
  if (t === null) return <p>Tiket tidak ditemukan.</p>;
  if (!t) return <p>{err || "Memuat..."}</p>;
  return (<div className="max-w-sm mx-auto grid gap-6">
    {fresh && <p role="status" className="stub !bg-[#39ff14] text-2xl font-bold">Tiket berhasil dipesan!</p>}
    <div className="stub text-center">
      <h1 className="text-3xl font-bold">{t.film}</h1>
      <p>{t.cinema}, {t.studio}, {t.date}, pukul {t.time}, kursi {t.seats.join(", ")}</p>
      <p className="mb-4">{t.name}, total {rupiah(t.total)}, {t.method} (simulasi)</p>
      {qr && <img src={qr} alt={`QR tiket ${t.film}`} className="mx-auto border-4 border-black" />}
      <p className="mt-3 text-xs break-all">{t.token}</p>
      <p className="mt-2 font-bold">Tunjukkan QR ini di pintu studio.</p>
    </div>
    <Link href="/" className="btn text-center">Ke dashboard</Link>
  </div>);
}
