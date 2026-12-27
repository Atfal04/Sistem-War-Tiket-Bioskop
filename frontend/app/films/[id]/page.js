"use client";
import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { api, rupiah } from "../../../lib/api";
import Link from "next/link";
import Reviews from "../../../components/Reviews";
import Poster from "../../../components/Poster";
import SeatMap from "../../../components/SeatMap";

// Tanggal lokal format YYYY-MM-DD, hari ini sampai 6 hari ke depan
const days = () => Array.from({ length: 7 }, (_, i) => { const d = new Date(); d.setDate(d.getDate() + i); return d.toLocaleDateString("sv-SE"); });
const label = d => new Date(d + "T00:00").toLocaleDateString("id-ID", { weekday: "short", day: "numeric", month: "short" });

function Choice({ title, items, value, onPick, format = x => x, off = () => false }) {
  return (<fieldset className="mt-5"><legend className="font-bold mb-2">{title}</legend>
    <div className="flex flex-wrap gap-3">{items.map(x => (
      <button key={x} type="button" disabled={off(x)} aria-pressed={value === x} onClick={() => onPick(x)}
        className={`border-2 border-black px-3 py-2 font-bold cursor-pointer transition disabled:opacity-30 disabled:cursor-not-allowed enabled:hover:-translate-y-1 enabled:hover:shadow-[4px_4px_0_#000] ${value === x ? "bg-[#39ff14] shadow-[4px_4px_0_#000]" : "bg-white enabled:hover:bg-[#39ff14]"}`}>{format(x)}</button>))}
    </div></fieldset>);
}

export default function Detail() {
  const { id } = useParams();
  const [film, setFilm] = useState(); const [err, setErr] = useState("");
  const [cinema, setCinema] = useState(""); const [date, setDate] = useState(() => days()[0]); const [time, setTime] = useState(""); const [studio, setStudio] = useState("");
  useEffect(() => { api(`/api/films/${id}`).then(f => setFilm(f ?? null)).catch(e => setErr(e.message)); }, [id]);
  if (film === null) return <p>Film tidak ditemukan.</p>;
  if (!film) return <p>{err || "Memuat..."}</p>;
  const rooms = (film.studios ?? [{ cinema, name: "Studio 1", rows: 5, cols: 8 }]).filter(s => s.cinema === cinema);
  const room = rooms.find(s => s.name === studio);
  const past = t => new Date(`${date}T${t}`) < new Date();
  return (<>
    <Link href="/pilih-film" aria-label="Kembali ke pilih film" title="Kembali" className="btn inline-block !bg-white mb-5 text-2xl leading-none">←</Link>
    <div className="stub detail-card flex flex-col sm:flex-row gap-5">
      <div className="w-48 shrink-0"><Poster film={film} /></div>
      <div>
        <h1 className="text-3xl font-bold">{film.title}</h1>
        <p className="mb-2">{film.genre}, {film.duration} menit, usia {film.age}. {!film.rating ? "Belum ada rating." : `Rating ${film.rating}/10.`}</p>
        <p><b>Sutradara:</b> {film.director}</p>
        <p><b>Pemeran:</b> {film.cast}</p>
        <p className="mt-2">{film.synopsis}</p>
        <p className="mt-2 font-bold">{rupiah(film.price)} per kursi</p>
      </div>
    </div>
    {film.status === "soon" ? <p className="mt-6 font-bold">Film ini belum bisa dipesan.</p> : (<>
      <Choice title="Pilih bioskop" items={film.cinemas} value={cinema} onPick={c => { setCinema(c); setStudio(""); setTime(""); }} />
      {cinema && <Choice title="Pilih studio" items={rooms.map(s => s.name)} value={studio} onPick={x => { setStudio(x); setTime(""); }} />}
      {room && <Choice title="Pilih tanggal" items={days()} value={date} format={label} onPick={d => { setDate(d); setTime(""); }} />}
      {room && <Choice title="Pilih jam" items={film.times} value={time} onPick={setTime} off={past} />}
      {room && time && <SeatMap key={`${cinema}${studio}${date}${time}`} film={film} room={room} show={{ cinema, studio, date, time }} onClose={() => setTime("")} />}
    </>)}
    <Reviews filmId={film.id} />
  </>);
}
