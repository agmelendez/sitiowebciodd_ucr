#!/usr/bin/env python3
"""Migra activos reales desde SitioOriginal (uploads.zip) hacia ciodd-web-v2/assets/media/
para trabajar 100% de forma local sin depender del servidor WordPress antiguo.

Extrae de forma organizada y con nombres URL-safe:
- assets/media/equipo/        -> Fotografías del equipo, investigadores y órganos colegiados (nosotros)
- assets/media/blog/          -> Imágenes destacadas de las 22 noticias y carrusel
- assets/media/documentos/    -> Los 32 documentos PDF institucionales (ObEn, PROSIC, Salud, Encuestas, Libros)
- assets/media/alianzas/      -> Los 16 logotipos de organizaciones aliadas
- assets/media/institucional/ -> Organigramas SVG, Pasantía UCR SVG y recursos gráficos base

Genera assets/media/manifest.json con el mapeo exacto uploads/... -> assets/media/...
"""
from __future__ import annotations

import json
import re
import unicodedata
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
V2 = Path(__file__).resolve().parents[1]
INDICE = ROOT / "SitioOriginal" / "indice"
UPLOADS_ZIP = ROOT / "SitioOriginal" / "drive-download-20261210T160606Z-1-001" / "backup_2026-12-10-0004_CIODD_2c4cf7a810b7-uploads.zip"
MEDIA_DIR = V2 / "assets" / "media"


def safe_slug_filename(orig_name: str) -> str:
    p = Path(orig_name)
    stem = unicodedata.normalize("NFKD", p.stem).encode("ascii", "ignore").decode("ascii")
    stem = re.sub(r"[^A-Za-z0-9._-]+", "-", stem).strip("-._")
    if not stem:
        stem = "archivo"
    ext = p.suffix.lower()
    return f"{stem}{ext}"


def normalize_zip_key(path_str: str) -> str:
    """Normaliza NFC/NFD para encontrar archivos con tildes en macOS/ZIP."""
    return unicodedata.normalize("NFC", path_str)


def main():
    equipo_idx = json.loads((INDICE / "equipo_y_valores.json").read_text(encoding="utf-8"))
    news_idx = json.loads((INDICE / "noticias_y_publicaciones.json").read_text(encoding="utf-8"))
    cat_idx = json.loads((INDICE / "catalogo_multimedia_y_documentos.json").read_text(encoding="utf-8"))
    pages_idx = json.loads((INDICE / "paginas_y_textos.json").read_text(encoding="utf-8"))

    # Preparar carpetas destino
    for sub in ("equipo", "blog", "documentos", "alianzas", "institucional"):
        (MEDIA_DIR / sub).mkdir(parents=True, exist_ok=True)

    # Construir plan de extracción: (uploads_rel_path, target_subdir, optional_prefix)
    targets: list[tuple[str, str, str]] = []

    # 1. Equipo (nosotros)
    for m in equipo_idx["miembros"]:
        foto = m.get("foto")
        if foto and foto.get("relative_path"):
            targets.append((foto["relative_path"], "equipo", ""))

    # 2. Blog & Slider images
    for post in news_idx["posts"]:
        if post.get("status") != "publish":
            continue
        fi = post.get("featured_image")
        if fi and fi.get("relative_path"):
            targets.append((fi["relative_path"], "blog", ""))
    for sl in news_idx["slider_highlights"]:
        im = sl.get("imagen")
        if im and im.get("relative_path"):
            targets.append((im["relative_path"], "blog", ""))

    # 3. Todos los 32 PDFs institucionales
    for pdf in cat_idx["pdfs"]:
        targets.append((pdf["relative_path"], "documentos", ""))

    # 4. Logotipos de Alianzas
    for pg in pages_idx["pages"]:
        if pg.get("slug") == "alianzas":
            for im in pg.get("elementor", {}).get("images", []):
                u = im.get("url", "")
                if "/wp-content/uploads/" in u and im.get("alt") != "background":
                    rel = "uploads/" + u.split("/wp-content/uploads/", 1)[1]
                    targets.append((rel, "alianzas", ""))

    # 5. Activos institucionales clave
    institucional_paths = [
        "uploads/2022/08/Organigrama-Desktop.svg",
        "uploads/2022/10/organigrama-mobile.svg",
        "uploads/2022/09/Pasantia-UCR.svg",
        "uploads/2022/11/Waze.svg",
        "uploads/2022/11/whatapp-icon.svg",
    ]
    for rel in institucional_paths:
        targets.append((rel, "institucional", ""))

    manifest: dict[str, str] = {}
    used_dest: set[str] = set()
    extracted_counts = {"equipo": 0, "blog": 0, "documentos": 0, "alianzas": 0, "institucional": 0}
    missing: list[str] = []

    with zipfile.ZipFile(UPLOADS_ZIP) as zu:
        zip_lookup = {normalize_zip_key(name): name for name in zu.namelist()}

        for rel_path, subdir, prefix in targets:
            norm_key = normalize_zip_key(rel_path)
            if norm_key in manifest:
                continue
            zip_member = zip_lookup.get(norm_key)
            if not zip_member:
                # Fallback buscando por nombre base normalizado
                base_norm = normalize_zip_key(Path(rel_path).name)
                matches = [orig for k, orig in zip_lookup.items() if Path(k).name == base_norm]
                zip_member = matches[0] if matches else None
            if not zip_member:
                missing.append(rel_path)
                continue

            clean_name = prefix + safe_slug_filename(Path(zip_member).name)
            dest_rel = f"assets/media/{subdir}/{clean_name}"
            # Evitar colisiones de nombre en la misma subcarpeta
            counter = 2
            while dest_rel in used_dest:
                p = Path(clean_name)
                dest_rel = f"assets/media/{subdir}/{p.stem}-{counter}{p.suffix}"
                counter += 1
            used_dest.add(dest_rel)

            dest_file = V2 / dest_rel
            dest_file.write_bytes(zu.read(zip_member))
            manifest[norm_key] = dest_rel
            # También guardar llave original sin normalizar si difiere
            if rel_path != norm_key:
                manifest[rel_path] = dest_rel
            extracted_counts[subdir] += 1

    (MEDIA_DIR / "manifest.json").write_text(
        json.dumps(
            {
                "counts": extracted_counts,
                "total_extracted": sum(extracted_counts.values()),
                "missing": missing,
                "files": manifest,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    print("Migración de activos locales completada:")
    for k, v in extracted_counts.items():
        print(f"  - {k:14s}: {v} archivos")
    print(f"  Total: {sum(extracted_counts.values())} archivos | Faltantes: {len(missing)}")
    if missing:
        print("  Faltantes:", missing)


if __name__ == "__main__":
    main()
