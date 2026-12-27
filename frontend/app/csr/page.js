"use client";
import { useEffect, useState } from "react";
import { api } from "../../lib/api";
import FilmList from "../../components/FilmList";
export default function Csr() {
  const [films, setFilms] = useState(); const [err, setErr] = useState("");
  useEffect(() => { api("/api/films").then(setFilms).catch(e => setErr(e.message)); }, []);
  return (<><h1 className="text-3xl font-extrabold mb-4">Film tayang (CSR)</h1>
    {err ? <p role="alert">Gagal memuat film. {err}</p> : films ? <FilmList films={films} /> : <p>Memuat...</p>}</>);
}
