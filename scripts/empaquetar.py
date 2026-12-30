#!/usr/bin/env python3
"""Arma dist/kit-marketing-<versión>.zip con lo que está en git, dentro de una carpeta `kit-marketing/`.

    python3 scripts/empaquetar.py
"""
import json
import subprocess
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
version = json.loads((RAIZ / ".claude-plugin/plugin.json").read_text())["version"]
if subprocess.run(["git", "status", "--porcelain"], cwd=RAIZ, capture_output=True, text=True, check=True).stdout.strip():
    raise SystemExit("Hay cambios sin guardar en git: el zip sale del último commit.")
destino = RAIZ / "dist" / f"kit-marketing-{version}.zip"
destino.parent.mkdir(exist_ok=True)
subprocess.run(["git", "archive", "--format=zip", "--prefix=kit-marketing/", "-o", str(destino), "HEAD"], cwd=RAIZ, check=True)
print(destino)
