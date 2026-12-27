"use client";
import { useEffect, useState } from "react";
import { api } from "../../lib/api";
export default function Audit() {
  const [logs, setLogs] = useState([]); const [err, setErr] = useState("");
  useEffect(() => { api("/api/audit-logs").then(setLogs).catch(e => setErr(e.message)); }, []);
  return (<><h1 className="text-3xl font-extrabold mb-4">Audit log</h1><p>{err}</p>
    <div className="overflow-x-auto"><table className="w-full text-left"><thead><tr><th>Waktu</th><th>Endpoint</th><th>Status</th></tr></thead>
      <tbody>{logs.map((l, i) => <tr key={i}><td>{new Date(l.time).toLocaleString("id-ID")}</td><td>{l.endpoint}</td><td>{l.status_code}</td></tr>)}</tbody></table></div></>);
}
