const colors = ["#ffde59", "#39ff14", "#ffffff"];
import { BASE } from "../lib/api";
export default function Poster({ film }) {
  const src = film.poster?.startsWith("/uploads/") ? BASE + film.poster : film.poster;
  return (<div className="relative text-black aspect-[2/3] w-full overflow-hidden border-4 border-black shadow-[6px_6px_0_#000]" style={{ background: colors[film.id % colors.length] }}>
    <div className="h-full flex flex-col justify-between p-4">
      <span className="font-bold">{film.genre}</span>
      <span className="text-3xl font-bold leading-none break-words">{film.title}</span>
    </div>
    {/* gambar menutupi desain teks; jika file belum ada, desain teks tetap terlihat */}
    {src && <div className="absolute inset-0 bg-cover bg-center" style={{ backgroundImage: [src, ...["png", "jpeg", "webp"].map(x => src.replace(/\.jpg$/, "." + x))].map(u => `url("${u}")`).join(",") }} />}
  </div>);
}
