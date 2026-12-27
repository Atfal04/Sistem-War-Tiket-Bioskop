"""Membuat ERD.md dan API-Documentation.md dari kode. Jalankan dari folder backend."""
import os, sys
sys.path.insert(0, os.getcwd())
os.environ.setdefault("SECRET_TOKEN", "x" * 32)
from data_access.database import Base, make_session_factory
from main import create_app

erd = ["# ERD", "```mermaid", "erDiagram"]
for t in Base.metadata.sorted_tables:
    erd += [f"  {t.name} {{"] + [f"    {c.type.__class__.__name__} {c.name}{' PK' if c.primary_key else ' FK' if c.foreign_keys else ''}" for c in t.columns] + ["  }"]
    erd += [f"  {fk.column.table.name} ||--o{{ {t.name} : {fk.parent.name}" for fk in t.foreign_keys]
open("../docs/ERD.md", "w").write("\n".join(erd + ["```"]))
api = ["# API", "| Method | Endpoint | Fungsi |", "|---|---|---|"]
for path, ops in create_app(make_session_factory("sqlite://")).openapi()["paths"].items():
    api += [f"| {m.upper()} | {path} | {o['summary']} |" for m, o in ops.items()]
open("../docs/API-Documentation.md", "w").write("\n".join(api))
