"use client";
import { useEffect, useState } from "react";
import { api } from "../lib/api";
import Link from "next/link";
const faq = [
  ["Bagaimana cara memesan tiket?", "Pilih film, bioskop, tanggal, jam, lalu kursi. Tekan Pesan tiket."],
  ["Berapa lama kursi ditahan?", "5 menit sejak kursi dipilih."],
  ["Di mana tiket saya?", "Buka menu Tiket saya, lalu tampilkan QR di pintu studio."],
  ["Berapa kursi yang bisa dipilih?", "Semua kursi yang masih tersedia di studio."],
];
export default function Dashboard() {
  const [d, setD] = useState(); const [err, setErr] = useState("");
  useEffect(() => { Promise.all([api("/api/films"), api("/api/bookings")]).then(setD).catch(e => setErr(e.message)); }, []);
  if (err) return <p role="alert" className="p-6">{err}</p>;
  if (!d) return <p className="p-6">Memuat...</p>;
  const [films, tickets] = d;
  const today = new Date().toLocaleDateString("id-ID", { weekday: "long", day: "numeric", month: "long" });
  const stats = [
    ["Sedang tayang", films.filter(f => f.status === "now").length],
    ["Akan tayang", films.filter(f => f.status === "soon").length],
    ["Pesanan saya", tickets.length],
    ["Kursi saya", tickets.reduce((n, t) => n + t.seats.length, 0)],
  ];
  return (<>
    <header className="band bg-[#000] text-white grid md:grid-cols-[2fr_1fr] gap-10 items-center overflow-hidden">
      <h1>
        <span className="tape bg-[#ffde59] text-black -rotate-2">Sistem</span><br />
        <span className="tape bg-white text-black rotate-1 md:ml-16">War Ticket</span><br />
        <span className="tape bg-[#ff00e5] -rotate-1 md:ml-6">Bioskop</span>
      </h1>
      <div className="stub text-black text-center rotate-2 !bg-[#39ff14]">
        <p className="font-bold">{today}</p>
        <p className="tear my-4 pt-4">Pilih film, amankan kursi, tunjukkan QR.</p>
        <Link href="/pilih-film" className="btn inline-block !bg-white">Pilih film</Link>
      </div>
    </header>
    <div className="marquee" aria-hidden="true"><div>{"Kursi terbatas, pesan sekarang  ★  ".repeat(12)}</div></div>
    <section className="grid md:grid-cols-2 border-b-[3px] border-black">
      <Link href="/pilih-film" className="p-10 bg-white">
        <p className="text-7xl font-extrabold">{stats[0][1]}</p>
        <h2 className="text-4xl">Film sedang tayang</h2><p className="mt-2 underline">Pilih dan pesan</p>
      </Link>
      <Link href="/pilih-film" className="p-10 bg-[#ff00e5] text-black">
        <p className="text-7xl font-extrabold">{stats[1][1]}</p>
        <h2 className="text-4xl">Film akan tayang</h2><p className="mt-2 underline">Lihat daftarnya</p>
      </Link>
    </section>

    <section className="band">
      <h2 className="text-5xl mb-2">Tiket saya</h2>
      <p className="font-bold mb-6">{stats[2][1]} pesanan, {stats[3][1]} kursi</p>
      {!tickets.length && <p>Belum ada tiket. <Link className="underline font-bold" href="/pilih-film">Pilih film</Link></p>}
      {tickets.slice(0, 3).map(t => (<Link key={t.token} href={`/tickets/${t.token}`} className="stub block mb-4">
        <p className="text-xl font-bold">{t.film}</p><p>{t.cinema}, {t.date}, pukul {t.time}, kursi {t.seats.join(", ")}</p>
      </Link>))}
    </section>

    <section className="band bg-[#39ff14] border-y-[3px] border-black">
      <h2 className="text-5xl mb-6">Cara pesan</h2>
      <ol className="bg-white border-[3px] border-black">{[["Pilih film", "Lihat sinopsis dan pemerannya."], ["Pilih jadwal", "Bioskop, tanggal, dan jam."], ["Pilih kursi", "Kursi ditahan 5 menit."], ["Bayar", "QRIS, m-Banking, atau E-wallet (simulasi)."], ["Masuk studio", "Tunjukkan QR tiketmu."]].map(([k, v], i) => (
        <li key={k} className="grid grid-cols-[64px_1fr] md:grid-cols-[96px_1fr_1fr] items-center border-b-[3px] border-black last:border-0">
          <span className="text-3xl font-extrabold text-center text-[#ff00e5]">{i + 1}</span>
          <span className="p-4 text-2xl font-extrabold uppercase border-l-[3px] border-black">{k}</span>
          <span className="p-4 col-start-2 md:col-start-3">{v}</span>
        </li>))}
      </ol>
    </section>

    <section className="band bg-[#000] text-white">
      <h2 className="text-5xl sm:text-7xl mb-8">Sering<br /><span className="text-[#39ff14]">ditanyakan</span></h2>
      {faq.map(([q, a]) => (<details key={q} className="stub text-black mb-4">
        <summary className="text-xl font-extrabold uppercase cursor-pointer">{q}</summary><p className="mt-3">{a}</p>
      </details>))}
    </section>

    <footer className="grid md:grid-cols-2 border-t-[3px] border-black">
      <nav className="bg-white">{[["/pilih-film", "Pilih film"], ["/tickets", "Tiket saya"]].map(([h, t]) => (
        <Link key={h} href={h} className="block p-6 text-3xl font-extrabold uppercase border-b-[3px] border-black hover:bg-[#39ff14]">{t}</Link>))}
      </nav>
      <div className="bg-[#ffde59] p-10">
        <p className="text-5xl sm:text-6xl font-extrabold uppercase leading-none mb-6">Jangan sampai kehabisan</p>
        <Link href="/pilih-film" className="btn inline-block !bg-white">Pesan tiket</Link>
      </div>
    </footer>
  </>);
}
