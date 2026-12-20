#!/usr/bin/env python3
"""Database First çıktısının mevcut SQL şemasından yeniden üretildiğini kanıtlar."""
import hashlib
import json
from pathlib import Path
import subprocess

root = Path(__file__).resolve().parents[1]
def hashes():
    files = list((root / "src/Papyon/Models").glob("*.cs")) + list((root / "src/Papyon/Data").glob("*.cs"))
    return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(files)}

before = hashes()
result = subprocess.run(["bash", "scripts/scaffold.sh"], cwd=root, capture_output=True, text=True)
after = hashes()
report = {
    "command": "bash scripts/scaffold.sh",
    "connection": "Name=ConnectionStrings:Papyon (değer env üzerinden, loglanmaz)",
    "provider_package": "Npgsql.EntityFrameworkCore.PostgreSQL 10.0.3",
    "ef_core_runtime_and_design_package": "10.0.4",
    "dotnet_ef_tool": "10.0.4",
    "exit_code": result.returncode,
    "identical_before_after": before == after,
    "generated_files_sha256": after,
    "schema_sha256": hashlib.sha256((root / "database/schema.sql").read_bytes()).hexdigest(),
    "output": result.stdout.strip(),
}
target = root / "docs/verification/database-first.json"
target.parent.mkdir(parents=True, exist_ok=True)
target.write_text(json.dumps(report, ensure_ascii=False, indent=2))
print(json.dumps({"exit_code": result.returncode, "identical_before_after": before == after, "files": len(after)}, indent=2))
if result.returncode or before != after:
    raise SystemExit(1)
