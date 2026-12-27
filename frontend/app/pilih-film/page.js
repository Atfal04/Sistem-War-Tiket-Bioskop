"use client";
import { useEffect, useState } from "react";
import { api } from "../../lib/api";
import FilmList from "../../components/FilmList";
export default function PilihFilm() {
  const [d, setD] = useState(); const [err, setErr] = useState("");
  useEffect(() => { Promise.all([api("/api/films"), api("/api/bookings")]).then(setD).catch(e => setErr(e.message)); }, []);
  if (err) return <p role="alert" className="p-6">{err}</p>;
  if (!d) return <p className="p-6">Memuat...</p>;
  const [films, tickets] = d;
  const list = status => <FilmList films={films.filter(f => f.status === status)} booked={tickets.map(t => t.film_id)} />;
  return (<>
    <section className="band">
      <h1 className="text-4xl mb-6">Sedang tayang</h1>
      {list("now")}
    </section>
    <section className="band tear">
      <h2 className="text-4xl mb-6">Akan tayang</h2>
      {list("soon")}
    </section>
  </>);
}
