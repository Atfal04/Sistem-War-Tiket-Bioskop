import { api } from "../../lib/api";
import FilmList from "../../components/FilmList";
export const dynamic = "force-dynamic";
export default async function Ssr() {
  let films, err;
  try { films = await api("/api/films"); } catch (e) { err = e.message; }
  return (<><h1 className="text-3xl font-extrabold mb-4">Film tayang (SSR)</h1>
    {err ? <p role="alert">Gagal memuat film. {err}</p> : <FilmList films={films} />}</>);
}
