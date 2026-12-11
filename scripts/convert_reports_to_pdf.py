#!/usr/bin/env python3
"""Convierte a PDF todos los informes públicos en carpetas `Informes CIOdD <AÑO>/`
usando Microsoft Word local en macOS.

- Respeta `excludedFiles` en `scripts/informes_config.json` (ej. documentos confidenciales).
- Elimina cualquier PDF residual que pertenezca a un archivo excluido.
- Solo reconvierte si el PDF no existe o si el `.docx` es más reciente que el PDF.
"""
from __future__ import annotations

from pathlib import Path
import argparse
import json
import re
import subprocess
import sys

V2 = Path(__file__).resolve().parents[1]
ROOT = V2.parent
CONFIG_PATH = V2 / "scripts" / "informes_config.json"
OUT_ROOT = V2 / "assets" / "media" / "informes"


def discover_year_folders() -> list[tuple[int, Path]]:
    found: list[tuple[int, Path]] = []
    for child in sorted(ROOT.iterdir()):
        if not child.is_dir():
            continue
        m = re.match(r"^Informes\s+CIOdD\s+(20\d{2})$", child.name, flags=re.IGNORECASE)
        if m:
            found.append((int(m.group(1)), child))
    return found


def apple_escape(s: str) -> str:
    return s.replace("\\", "\\\\").replace('"', '\\"')


def convert_batch_with_pages(jobs: list[tuple[Path, Path]]) -> list[str]:
    if not jobs:
        return []
    lines = [
        'tell application "Pages"',
        "  launch",
    ]
    for src, dst in jobs:
        src_s = apple_escape(str(src.resolve()))
        dst_s = apple_escape(str(dst.resolve()))
        lines.extend([
            "  with timeout of 180 seconds",
            "    try",
            f'      set docFile to POSIX file "{src_s}"',
            f'      set pdfFile to POSIX file "{dst_s}"',
            "      set theDoc to open docFile",
            "      export theDoc to pdfFile as PDF",
            "      close theDoc saving no",
            '      log "OK:" & "' + apple_escape(src.name) + '"',
            "    on error errMsg",
            '      log "ERR:" & "' + apple_escape(src.name) + '" & " -> " & errMsg',
            "      try",
            "        close front document saving no",
            "      end try",
            "    end try",
            "  end timeout",
        ])
    lines.append("end tell")
    script = "\n".join(lines)
    proc = subprocess.run(
        ["osascript", "-e", script],
        capture_output=True,
        text=True,
        check=False,
    )
    errors: list[str] = []
    combined = (proc.stdout or "") + "\n" + (proc.stderr or "")
    for line in combined.splitlines():
        line = line.strip()
        if line.startswith("OK:"):
            print("  ✓", line[3:], flush=True)
        elif line.startswith("ERR:"):
            print("  ✗", line[4:], file=sys.stderr, flush=True)
            errors.append(line[4:])
    if proc.returncode != 0 and not errors:
        errors.append(f"osascript exited with {proc.returncode}: {proc.stderr.strip()}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Convierte informes DOCX de CIOdD a PDF")
    parser.add_argument("--force", action="store_true", help="Reconvertir todos los PDFs")
    parser.add_argument("--batch-size", type=int, default=10, help="Cantidad de archivos por lote de Word")
    args = parser.parse_args()

    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    excluded = set(cfg.get("excludedFiles", []))

    year_folders = discover_year_folders()
    if not year_folders:
        print("No se encontraron carpetas 'Informes CIOdD <AÑO>'.")
        return 0

    all_jobs: list[tuple[Path, Path]] = []
    skipped_existing = 0
    excluded_count = 0

    for year, folder in year_folders:
        out_dir = OUT_ROOT / str(year)
        out_dir.mkdir(parents=True, exist_ok=True)

        # Limpiar cualquier PDF de archivo excluido
        for ex_name in excluded:
            stale_pdf = out_dir / (Path(ex_name).stem + ".pdf")
            if stale_pdf.exists():
                stale_pdf.unlink()
                print(f"  [Excluido] Eliminado PDF residual: {stale_pdf.name}")

        for docx in sorted(folder.glob("*.docx")):
            if docx.name.startswith("~$"):
                continue
            if docx.name in excluded:
                excluded_count += 1
                print(f"  [Confidencial/Excluido] Omitido: {docx.name}")
                continue
            pdf_out = out_dir / (docx.stem + ".pdf")
            if not args.force and pdf_out.exists() and pdf_out.stat().st_size > 1024:
                if pdf_out.stat().st_mtime >= docx.stat().st_mtime:
                    skipped_existing += 1
                    continue
            all_jobs.append((docx, pdf_out))

    print(
        f"Resumen previo: {len(all_jobs)} por convertir, "
        f"{skipped_existing} ya actualizados, {excluded_count} excluidos."
    )

    all_errors: list[str] = []
    for i in range(0, len(all_jobs), args.batch_size):
        chunk = all_jobs[i : i + args.batch_size]
        print(f"Procesando lote {i // args.batch_size + 1} ({len(chunk)} documentos)...", flush=True)
        all_errors.extend(convert_batch_with_pages(chunk))

    if all_errors:
        print(f"Terminado con {len(all_errors)} error(es).", file=sys.stderr)
        return 1

    print("Conversión a PDF completada exitosamente.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
