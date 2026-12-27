"use client";
import { useEffect, useState } from "react";
import { usePathname, useRouter } from "next/navigation";
import Link from "next/link";
import { endSession, sessionAlive, touchSession } from "../lib/session";
const open = ["/login", "/register", "/csr", "/ssr"]; // csr & ssr terbuka untuk uji Lighthouse
const adminOnly = ["/films", "/monitoring", "/laporan"];
export default function Shell({ children }) {
  const path = usePathname(); const router = useRouter();
  const userOnly = p => p === "/" || p === "/pilih-film" || p.startsWith("/films/") || p.startsWith("/tickets");
  const [state, setState] = useState({ path: null, user: null });
  useEffect(() => {
    let user = null;
    try { user = JSON.parse(sessionStorage.getItem("user")); } catch {}
    if (user && !sessionAlive()) { endSession(); user = null; }
    setState({ path, user });
    if (!user && !open.includes(path)) router.replace("/login");
    else if (user && user.role !== "admin" && adminOnly.includes(path)) router.replace("/");
    else if (user?.role === "admin" && userOnly(path)) router.replace("/monitoring");
  }, [path, router]);
  // Cookie diperpanjang selama ada aktivitas; kalau habis, kembali ke halaman masuk
  useEffect(() => {
    if (open.includes(path)) return;
    const expire = () => { endSession(); sessionStorage.setItem("expired", "1"); router.replace("/login"); };
    const activity = () => (sessionAlive() ? touchSession() : expire());
    const events = ["pointermove", "pointerdown", "keydown", "scroll", "touchstart"];
    events.forEach(e => window.addEventListener(e, activity, true));
    const timer = setInterval(() => { if (!sessionAlive()) expire(); }, 1000);
    return () => { clearInterval(timer); events.forEach(e => window.removeEventListener(e, activity, true)); };
  }, [path, router]);
  if (path === "/login" || path === "/register") return <main>{children}</main>;
  if (open.includes(path)) return <main className="max-w-4xl mx-auto p-4">{children}</main>;
  const { user } = state;
  if (state.path !== path || !user || (user.role !== "admin" && adminOnly.includes(path)) || (user.role === "admin" && userOnly(path))) return <p className="p-4">Memuat...</p>;
  const nav = user.role === "admin"
    ? [["/monitoring", "Operasional"], ["/films", "Kelola film"], ["/laporan", "Laporan"]]
    : [["/", "Dashboard"], ["/pilih-film", "Pilih film"], ["/tickets", "Tiket saya"]];
  function logout() { endSession(); router.replace("/login"); }
  return (<>
    <nav className="sticky top-0 z-20 flex flex-wrap items-end gap-3 px-5 pt-4 bg-white text-black border-b-[3px] border-black">
      <b className="text-xl font-extrabold uppercase mr-auto pb-3">Sistem War Ticket Bioskop</b>
      {nav.map(([h, t], i) => (<Link key={h} href={h} aria-current={path === h ? "page" : undefined}
        className={`relative flex items-center border-[3px] border-b-0 border-black px-5 py-2.5 text-sm font-extrabold uppercase shadow-[4px_0_0_#000] ${["hover:bg-[#ffde59]", "hover:bg-[#ff00e5] hover:text-black", "hover:bg-[#39ff14]", "hover:bg-[#39ff14]", "hover:bg-[#ffde59]"][i]} ${path === h ? ["bg-[#ffde59]", "bg-[#ff00e5] text-black", "bg-[#39ff14]", "bg-[#39ff14]", "bg-[#ffde59]"][i] : "bg-white"}`}>
        <span className="absolute -top-2.5 right-2 bg-black text-white text-[10px] px-1">0{i + 1}</span>{t}</Link>))}
      <span className="hidden sm:inline px-2 pb-3 font-bold">Halo, {user.name}</span>
      <button onClick={logout} className="mb-2 border-[3px] border-black bg-white px-5 py-2 text-sm font-extrabold uppercase shadow-[4px_4px_0_#000] hover:bg-[#ff3b3b] cursor-pointer">Keluar</button>
    </nav>
    <main className={["/", "/pilih-film", "/films", "/laporan"].includes(path) ? "" : "max-w-6xl mx-auto p-6"}>{children}</main>
  </>);
}
