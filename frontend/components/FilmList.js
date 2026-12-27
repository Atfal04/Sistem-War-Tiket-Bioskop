import Link from "next/link";
import Poster from "./Poster";
export default function FilmList({ films, booked = [] }) {
  if (!films.length) return <p>Belum ada film di daftar ini.</p>;
  return (<ul className="flex gap-6 overflow-x-auto snap-x pb-4 pr-2">{films.map(f => (
    <li key={f.id} className="w-[45%] sm:w-[30%] lg:w-[calc(25%-18px)] shrink-0 snap-start">
      <Link href={`/films/${f.id}`} className="block">
        <Poster film={f} />
        <p className="mt-4 text-lg font-bold uppercase">{f.title}</p>
        <p className="text-sm">{f.status === "soon" ? "Segera tayang" : f.rating ? `Rating ${f.rating}/10` : "Belum ada rating"}, {f.age}</p>
        {booked.includes(f.id) && <p className="inline-block border-2 border-black bg-[#39ff14] px-2 font-bold">Sudah dipesan</p>}
      </Link></li>))}</ul>);
}
