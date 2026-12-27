"use client";
import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { api } from "../lib/api";
import { touchSession } from "../lib/session";
export default function AuthForm({ mode }) {
  const router = useRouter(); const [msg, setMsg] = useState(""); const [busy, setBusy] = useState(false);
  const reg = mode === "register"; const [show, setShow] = useState(false);
  useEffect(() => {
    if (sessionStorage.getItem("expired")) { setMsg("Sesi berakhir karena web didiamkan. Silakan masuk lagi."); sessionStorage.removeItem("expired"); }
  }, []);
  async function submit(e) {
    e.preventDefault(); setBusy(true); setMsg("");
    try {
      const body = Object.fromEntries(new FormData(e.target));
      if (reg) await api("/api/auth/register", "POST", body);
      const r = await api("/api/auth/login", "POST", { email: body.email, password: body.password });
      sessionStorage.setItem("token", r.access_token);
      sessionStorage.setItem("user", JSON.stringify(r.user));
      touchSession();
      router.replace("/");
    } catch (x) { setMsg(x.message); setBusy(false); }
  }
  return (<div className="min-h-screen flex flex-col items-center justify-center gap-6 bg-[#ffde59] p-4">
    <div className="w-full max-w-md bg-white border-[3px] border-black shadow-[8px_8px_0_#000] p-6 sm:p-8">
      <p className="text-center text-2xl sm:text-3xl font-extrabold uppercase leading-tight mb-5 pb-5 border-b-2 border-dashed border-black">Sistem War Ticket Bioskop</p>
      <h1 className="text-3xl">{reg ? "Buat akun baru" : "Masuk ke akunmu"}</h1>
      {!reg && <p className="mt-2">Lanjutkan berburu tiket.</p>}<div className="mb-5" />
      {msg && <p role="alert" className="mb-4 border-[3px] border-black bg-[#ff00e5] p-3 font-bold">{msg}</p>}
      <form onSubmit={submit} className="grid gap-4">
        {reg && <label className="font-bold">Nama<input name="name" autoComplete="name" autoFocus required minLength={3} placeholder="Nama kamu" /></label>}
        <label className="font-bold">Email<input name="email" type="email" autoComplete="email" autoFocus={!reg} required placeholder="nama@email.com" /></label>
        <div>
          <label htmlFor="password" className="font-bold">Kata sandi</label>
          <div className="flex gap-2">
            <input id="password" name="password" type={show ? "text" : "password"} autoComplete={reg ? "new-password" : "current-password"} required minLength={8} />
            <button type="button" aria-pressed={show} onClick={() => setShow(!show)} aria-label={show ? "Sembunyikan kata sandi" : "Lihat kata sandi"} title={show ? "Sembunyikan" : "Lihat"} className="shrink-0 w-14 flex items-center justify-center border-[3px] border-black bg-white">
              <svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" strokeWidth="2.2" aria-hidden="true">
                <path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z" /><circle cx="12" cy="12" r="3" />
                {show && <path d="M3 3l18 18" />}
              </svg>
            </button>
          </div>
          <p className="text-sm mt-1">Minimal 8 karakter.</p>
        </div>
        <button className="btn w-full !py-3 text-lg" disabled={busy}>{busy ? "Memproses..." : reg ? "Daftar sekarang" : "Masuk"}</button>
      </form>
      <p className="mt-6 pt-4 border-t-2 border-dashed border-black text-center">{reg ? "Sudah punya akun? " : "Belum punya akun? "}
        <Link href={reg ? "/login" : "/register"} className="font-extrabold underline">{reg ? "Masuk di sini" : "Daftar gratis"}</Link></p>
    </div>
  </div>);
}
