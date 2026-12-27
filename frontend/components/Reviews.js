"use client";
import { useEffect, useState } from "react";
import { api } from "../lib/api";
export default function Reviews({ filmId }) {
  const [list, setList] = useState([]); const [text, setText] = useState(""); const [msg, setMsg] = useState("");
  const path = `/api/films/${filmId}/reviews`;
  const load = () => api(path).then(x => setList(Array.isArray(x) ? x : [])).catch(e => setMsg(e.message));
  useEffect(() => { load(); }, [filmId]);
  async function kirim(e) {
    e.preventDefault();
    try { await api(path, "POST", { content: text }); setText(""); setMsg("Ulasan terkirim."); load(); }
    catch (x) { setMsg(x.message); }
  }
  return (<section className="mt-8">
    <h2 className="text-2xl mb-3">Ulasan</h2>
    <form onSubmit={kirim} className="grid gap-3">
      <textarea required minLength={10} value={text} onChange={e => setText(e.target.value)} aria-label="Ulasanmu" className="border-[3px] border-black p-2" />
      <button className="btn justify-self-start">Kirim ulasan</button>
    </form>
    <p role="status">{msg}</p>
    {list.map(r => (<div key={r.id} className="stub mt-3"><p>{r.content}</p>
      <p className="text-sm font-bold">Nilai {r.grade}, kemiripan {r.similarity_score}. {r.notes}</p></div>))}
  </section>);
}
