"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import { api } from "../../lib/api";
export default function Tickets() {
  const [list, setList] = useState(); const [err, setErr] = useState("");
  useEffect(() => { api("/api/bookings").then(setList).catch(e => setErr(e.message)); }, []);
  if (!list) return <p>{err || "Memuat..."}</p>;
  return (<>
    <h1 className="text-3xl font-bold mb-4">Tiket saya</h1>
    {!list.length && <p>Belum ada tiket. <Link className="underline" href="/">Pilih film</Link></p>}
    <ul className="grid sm:grid-cols-2 gap-6">{list.map(t => (<li key={t.token} className="stub">
      <h2 className="text-2xl font-bold">{t.film}</h2>
      <p className="mb-3">{t.cinema}, {t.studio}, {t.date}, pukul {t.time}, kursi {t.seats.join(", ")}</p>
      <Link className="btn inline-block" href={`/tickets/${t.token}`}>Lihat QR tiket</Link>
    </li>))}</ul>
  </>);
}
