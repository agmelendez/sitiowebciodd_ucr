#!/usr/bin/env python3
"""Construye el catálogo multi-año y temático de informes del CIOdD (`reportsShowcase`).

- Descubre automáticamente cualquier carpeta `Informes CIOdD <AÑO>/` en el espacio de trabajo.
- Excluye archivos confidenciales/restringidos según `scripts/informes_config.json`.
- Extrae metadatos (título, subtítulo, autoría, versión/fecha, resumen ejecutivo, índice,
  conteo de palabras/tablas/gráficos y miniaturas reales de gráficos) directamente de los `.docx`.
- Vincula cada informe con su PDF generado en `assets/media/informes/<AÑO>/<stem>.pdf`
  y lee tamaño + cantidad de páginas del PDF.
- Integra el archivo histórico de PDFs (`documentsLibrary`, 2022–2026) para ofrecer
  navegación unificada por año (2026, 2025, 2024, 2023, 2022, Todos).
"""
from __future__ import annotations

from pathlib import Path
import json
import re
import shutil
import unicodedata
import xml.etree.ElementTree as ET
import zipfile

V2 = Path(__file__).resolve().parents[1]
ROOT = V2.parent
CONFIG_PATH = V2 / "scripts" / "informes_config.json"
MEDIA_INFORMES = V2 / "assets" / "media" / "informes"

NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "dc": "http://purl.org/dc/elements/1.1/",
    "cp": "http://schemas.openxmlformats.org/package/2006/metadata/core-properties",
}

TYPE_MAP = {
    "Informe": "Informe técnico",
    "DocTrabajo": "Documento de trabajo",
    "Boletin": "Boletín epidemiológico",
    "Articulo": "Artículo científico",
    "PolicyBrief": "Policy Brief",
    "Propuesta": "Propuesta de investigación",
    "Protocolo": "Protocolo de datos",
}

COLLECTION_TO_THEME = {
    "PROSIC · Sociedad de la Información": "ia-conocimiento",
    "Salud Pública y Epidemiología": "salud-envejecimiento",
    "Observatorio del Envejecimiento": "salud-envejecimiento",
    "Desarrollo Cantonal y Política Pública": "territorio-ambiente",
    "Opinión Pública y Coyuntura": "seguridad-coyuntura",
    "Convocatorias UCREA": "educacion-empleo",
}

CLUSTER_TO_THEME = {
    "ia-datos": "ia-conocimiento",
    "salud-envejecimiento": "salud-envejecimiento",
    "territorio-ambiente": "territorio-ambiente",
    "juventudes-gobernanza": "educacion-empleo",
    "economia-movilidad": "economia-presupuesto",
}


def discover_year_folders() -> list[tuple[int, Path]]:
    found: list[tuple[int, Path]] = []
    for child in sorted(ROOT.iterdir()):
        if not child.is_dir():
            continue
        m = re.match(r"^Informes\s+CIOdD\s+(20\d{2})$", child.name, flags=re.IGNORECASE)
        if m:
            found.append((int(m.group(1)), child))
    return sorted(found, key=lambda x: x[0], reverse=True)


def pdf_page_count(pdf_path: Path) -> int | None:
    if not pdf_path.exists():
        return None
    try:
        raw = pdf_path.read_bytes()
        # Cuenta objetos `/Type /Page` (excluyendo `/Type /Pages`)
        pages = len(re.findall(rb"/Type\s*/Page(?![a-zA-Z])", raw))
        return pages if pages > 0 else None
    except Exception:
        return None


def clean_ws(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def extract_docx_details(docx_path: Path, thumb_dir: Path, stem: str) -> dict:
    with zipfile.ZipFile(docx_path) as z:
        # 1. Dublin Core metadata
        core_title = ""
        core_creator = ""
        core_keywords = ""
        if "docProps/core.xml" in z.namelist():
            core_root = ET.fromstring(z.read("docProps/core.xml"))
            core_title = clean_ws(core_root.findtext("dc:title", "", NS))
            core_creator = clean_ws(core_root.findtext("dc:creator", "", NS))
            core_keywords = clean_ws(core_root.findtext("cp:keywords", "", NS))

        # 2. Paragraphs & heading structure
        doc_root = ET.fromstring(z.read("word/document.xml"))
        tables_count = len(doc_root.findall(".//w:tbl", NS))

        paras: list[tuple[str, str]] = []  # (style, text)
        for p in doc_root.findall(".//w:p", NS):
            style_el = p.find("./w:pPr/w:pStyle", NS)
            style = style_el.attrib.get(f"{{{NS['w']}}}val", "") if style_el is not None else ""
            txt = clean_ws("".join(t.text for t in p.findall(".//w:t", NS) if t.text))
            if txt:
                paras.append((style, txt))

        word_count = sum(len(t.split()) for _, t in paras)

        # Headings / TOC
        toc: list[str] = []
        seen_toc: set[str] = set()
        for style, txt in paras:
            st_low = style.lower()
            is_h = (
                st_low.startswith("heading1")
                or st_low.startswith("heading2")
                or st_low.startswith("ttulo1")
                or st_low.startswith("ttulo2")
                or st_low in {"t1", "t2", "1", "2"}
                or re.match(r"^(?:[1-9]|1[0-2])\.?\s+[A-ZÁÉÍÓÚÑ]", txt)
            )
            if not is_h:
                continue
            # Limpiar número de página final típico de índices de Word
            clean_h = re.sub(r"\s*\d{1,3}$", "", txt).strip()
            if len(clean_h) < 5 or len(clean_h) > 110:
                continue
            if clean_h.lower() in {"índice", "indice", "tabla de contenido", "contenido"}:
                continue
            key = clean_h.lower()
            if key not in seen_toc:
                seen_toc.add(key)
                toc.append(clean_h)
            if len(toc) >= 10:
                break

        # Extract executive summary paragraphs
        summary_paras: list[str] = []
        trigger_idx = -1
        for i, (_, txt) in enumerate(paras):
            low = txt.lower()
            if any(
                k in low
                for k in (
                    "resumen ejecutivo",
                    "síntesis ejecutiva",
                    "mensaje ejecutivo",
                    "resumen",
                    "abstract",
                )
            ) and len(txt) < 60:
                # Evitar línea del índice que termina en número de página
                if not re.search(r"\d+$", txt):
                    trigger_idx = i
                    break

        start_i = trigger_idx + 1 if trigger_idx != -1 else 0
        for _, txt in paras[start_i : start_i + 45]:
            if len(txt) < 55:
                continue
            if re.search(r"\d+$", txt) and ("..." in txt or "\t" in txt):
                continue
            if any(
                skip in txt.lower()
                for skip in (
                    "correspondencia:",
                    "orcid:",
                    "centro de investigación observatorio del desarrollo",
                    "universidad de costa rica",
                    "documento interno",
                )
            ) and len(txt) < 160:
                continue
            summary_paras.append(txt)
            if len(summary_paras) >= 2:
                break

        # Fallback if summary empty: first long body paragraph
        if not summary_paras:
            for _, txt in paras:
                if len(txt) >= 80 and not re.search(r"\d+$", txt):
                    summary_paras.append(txt)
                    if len(summary_paras) >= 2:
                        break

        summary_text = " ".join(summary_paras)
        if len(summary_text) > 540:
            cut = summary_text[:540].rsplit(" ", 1)[0]
            summary_text = cut.rstrip(".,;:") + "…"

        # Subtitle candidate from first 8 paragraphs
        subtitle = ""
        for _, txt in paras[:8]:
            if txt == core_title:
                continue
            low = txt.lower()
            if (
                28 <= len(txt) <= 185
                and "correspondencia" not in low
                and "orcid" not in low
                and "agustín gómez" not in low
                and "índice" != low
                and not low.startswith("informe técnico")
                and not low.startswith("documento de trabajo")
                and not low.startswith("centro de investigación")
                and not low.startswith("universidad de costa rica")
                and not re.search(r"\d+$", txt)
            ):
                subtitle = txt
                break

        # Date/version hint from first 12 paragraphs
        date_hint = ""
        for _, txt in paras[:12]:
            m = re.search(
                r"(\d{1,2}\s+de\s+(?:enero|febrero|marzo|abril|mayo|junio|julio|agosto|setiembre|septiembre|octubre|noviembre|diciembre)\s+de\s+20\d{2}|(?:enero|febrero|marzo|abril|mayo|junio|julio|agosto|setiembre|septiembre|octubre|noviembre|diciembre)\s+de?\s*20\d{2}|(?:ene|feb|mar|abr|may|jun|jul|ago|set|sep|oct|nov|dic)\.?\s+\d{1,2},\s+20\d{2}|SE\s*\d{1,2}(?:[–-]\d{1,2})?)",
                txt,
                flags=re.IGNORECASE,
            )
            if m:
                date_hint = m.group(1)
                break

        # 3. Extract top chart/figure images (skip small logos < 18 KB)
        media_names = [
            m
            for m in z.namelist()
            if m.startswith("word/media/")
            and m.lower().endswith((".png", ".jpg", ".jpeg", ".webp"))
        ]
        images_count = len(media_names)

        candidates = []
        for m in media_names:
            info = z.getinfo(m)
            if info.file_size >= 18_000:
                candidates.append((info.file_size, m))
        # Mantener orden de aparición para los más informativos, priorizando gráficos sustantivos
        # Tomamos hasta 3 figuras grandes (ordenadas por aparición entre las de tamaño >= 18KB)
        candidates_ordered = [m for m in media_names if z.getinfo(m).file_size >= 18_000]
        # Si hay muchas, preferir las 3 de mayor tamaño pero preservando su orden relativo
        if len(candidates_ordered) > 3:
            top3_set = {m for _, m in sorted(candidates, reverse=True)[:3]}
            selected = [m for m in candidates_ordered if m in top3_set][:3]
        else:
            selected = candidates_ordered[:3]

        thumbs_rel: list[str] = []
        if selected:
            thumb_dir.mkdir(parents=True, exist_ok=True)
            for idx, m in enumerate(selected, start=1):
                ext = Path(m).suffix.lower()
                out_name = f"{stem}_fig{idx}{ext}"
                out_path = thumb_dir / out_name
                out_path.write_bytes(z.read(m))
                thumbs_rel.append(str(out_path.relative_to(V2)).replace("\\", "/"))

        keywords = [
            k.strip()
            for k in re.split(r"[,;]", core_keywords)
            if k.strip()
        ][:8]

        return {
            "coreTitle": core_title,
            "subtitle": subtitle,
            "creator": core_creator or "Centro de Investigación Observatorio del Desarrollo (CIOdD-UCR)",
            "summary": summary_text,
            "toc": toc,
            "dateHint": date_hint,
            "keywords": keywords,
            "wordCount": word_count,
            "tablesCount": tables_count,
            "imagesCount": images_count,
            "figures": thumbs_rel,
            "coverImage": thumbs_rel[0] if thumbs_rel else "",
        }


def parse_code_and_type(stem: str, year: int) -> tuple[str, str]:
    # Ej: CIOdD_Informe_2621_ILIA_Inteligencia_Artificial
    parts = stem.split("_")
    raw_type = parts[1] if len(parts) > 1 else "Informe"
    num = parts[2] if len(parts) > 2 else ""
    doc_type = TYPE_MAP.get(raw_type, "Informe técnico")
    prefix = {
        "Informe": "INF",
        "DocTrabajo": "DT",
        "Boletin": "BOL",
        "Articulo": "ART",
        "PolicyBrief": "PB",
        "Propuesta": "PROP",
        "Protocolo": "PROT",
    }.get(raw_type, "DOC")
    code = f"CIOdD-{prefix}-{num}" if num else f"CIOdD-{year}"
    return code, doc_type


def build_apa_citation(title: str, year: int, code: str, creator: str, coedition: str) -> str:
    author = "Gómez Meléndez, A." if "agustín gómez" in creator.lower() else "Centro de Investigación Observatorio del Desarrollo."
    inst = (
        "Centro de Investigación Observatorio del Desarrollo (CIOdD-UCR) y Observatorio de MIPYMES (OMiPYME-UNED)."
        if coedition
        else "Centro de Investigación Observatorio del Desarrollo (CIOdD), Universidad de Costa Rica."
    )
    return f"{author} ({year}). {title} ({code}). {inst}"


def guess_theme(title: str, keywords: list[str]) -> str:
    blob = unicodedata.normalize("NFD", f"{title} {' '.join(keywords)}".lower())
    blob = "".join(c for c in blob if unicodedata.category(c) != "Mn")
    if any(k in blob for k in ("inteligencia artificial", "ilia", "innovacion", "brecha digital", "sociedad del conocimiento", "ciencia", "tecnologia")):
        return "ia-conocimiento"
    if any(k in blob for k in ("educacion", "pisa", "empleo", "laboral", "habilidades", "joven")):
        return "educacion-empleo"
    if any(k in blob for k in ("epidemiolog", "respirator", "dengue", "veje", "envejec", "adulta mayor", "demograf", "bajo peso")):
        return "salud-envejecimiento"
    if any(k in blob for k in ("presupuesto", "macroeconom", "empresarial", "agropecuario", "ahorro", "endeudamiento")):
        return "economia-presupuesto"
    if any(k in blob for k in ("seguridad ciudadana", "homicid", "conflicto")):
        return "seguridad-coyuntura"
    return "territorio-ambiente"


def build_reports_showcase(documents_library: list[dict]) -> dict:
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    excluded = set(cfg.get("excludedFiles", []))
    themes = cfg.get("themes", [])
    theme_map = {t["id"]: t for t in themes}
    overrides = cfg.get("overrides", {})
    featured_by_year = cfg.get("featuredByYear", {})

    reports: list[dict] = []
    year_folders = discover_year_folders()

    # Limpiar miniaturas viejas de años descubiertos antes de regenerar
    for year, folder in year_folders:
        thumb_dir = MEDIA_INFORMES / str(year) / "thumbs"
        if thumb_dir.exists():
            shutil.rmtree(thumb_dir)

        pdf_dir = MEDIA_INFORMES / str(year)
        # Asegurar que ningún excluido quede en pdf_dir
        for ex_name in excluded:
            stale = pdf_dir / (Path(ex_name).stem + ".pdf")
            if stale.exists():
                stale.unlink()

        for docx in sorted(folder.glob("*.docx")):
            if docx.name.startswith("~$") or docx.name in excluded:
                continue
            stem = docx.stem
            ov = overrides.get(stem, {})
            if ov.get("public") is False:
                continue

            details = extract_docx_details(docx, thumb_dir, stem)
            code, doc_type = parse_code_and_type(stem, year)
            title = ov.get("title") or details["coreTitle"] or stem.replace("_", " ")
            theme_id = ov.get("theme") or guess_theme(title, details["keywords"])
            theme_obj = theme_map.get(theme_id, themes[0])

            pdf_path = pdf_dir / f"{stem}.pdf"
            pdf_rel = f"assets/media/informes/{year}/{stem}.pdf" if pdf_path.exists() else ""
            pdf_size_kb = round(pdf_path.stat().st_size / 1024, 1) if pdf_path.exists() else 0.0
            pages = pdf_page_count(pdf_path)

            coedition = ov.get("coedition", "")
            status = ov.get("status", "Publicado")
            highlight = ov.get("highlight") or (details["subtitle"] or details["summary"][:160])
            featured_list = featured_by_year.get(str(year), [])
            is_featured = stem in featured_list
            featured_rank = featured_list.index(stem) + 1 if is_featured else 999

            reports.append({
                "id": stem,
                "code": code,
                "year": year,
                "title": title,
                "subtitle": ov.get("subtitle") or details["subtitle"],
                "theme": theme_id,
                "themeName": theme_obj["name"],
                "themeShort": theme_obj["short"],
                "clusterId": theme_obj["clusterId"],
                "docType": doc_type,
                "status": status,
                "aiAccelerated": True,
                "coedition": coedition,
                "author": "MSI. Agustín Gómez Meléndez · CIOdD-UCR" if "agustín gómez" in details["creator"].lower() else details["creator"],
                "dateLabel": details["dateHint"] or str(year),
                "highlight": highlight,
                "summary": details["summary"] or highlight,
                "toc": details["toc"],
                "keywords": details["keywords"],
                "wordCount": details["wordCount"],
                "tablesCount": details["tablesCount"],
                "imagesCount": details["imagesCount"],
                "pages": pages,
                "pdfUrl": pdf_rel,
                "pdfSizeKb": pdf_size_kb,
                "coverImage": details["coverImage"],
                "figures": details["figures"],
                "related": ov.get("related", []),
                "featured": is_featured,
                "featuredRank": featured_rank,
                "apaCitation": build_apa_citation(title, year, code, details["creator"], coedition),
                "sourceOrigin": f"Informes CIOdD {year}",
            })

    # Integrar archivo histórico de PDFs locales (2022–2026) para vista multi-año completa
    existing_pdfs = {r["pdfUrl"] for r in reports if r["pdfUrl"]}
    for doc in documents_library:
        url = doc.get("localUrl", "")
        if not url or url in existing_pdfs:
            continue
        col = doc.get("collection", "")
        # Omitir convocatorias administrativas de la vitrina de informes científicos
        if col == "Convocatorias UCREA":
            continue
        year = int(doc.get("year") or 2025)
        title = doc.get("title") or doc.get("filename", "Documento CIOdD")
        # Corregir año de archivo cuando el título declara explícitamente un año distinto (ej. PROSIC 2024/2025)
        yr_matches = [int(m) for m in re.findall(r"\b(20\d{2})\b", title)]
        if yr_matches and max(yr_matches) < year:
            year = max(yr_matches)
        theme_id = COLLECTION_TO_THEME.get(col) or CLUSTER_TO_THEME.get(doc.get("cluster", ""), "territorio-ambiente")
        theme_obj = theme_map.get(theme_id, themes[0])
        pdf_abs = V2 / url
        pages = pdf_page_count(pdf_abs)
        doc_type = "Boletín epidemiológico" if "boletin" in title.lower() or "respirator" in title.lower() else "Informe institucional"
        if "libro" in title.lower() or "edadismo" in title.lower() or "andragog" in title.lower():
            doc_type = "Libro / Publicación"
        elif "sondeo" in title.lower() or "encuesta" in title.lower():
            doc_type = "Encuesta / Sondeo"

        reports.append({
            "id": f"hist-{doc.get('id')}",
            "code": f"CIOdD-ARC-{year}",
            "year": year,
            "title": title,
            "subtitle": f"Colección institucional: {col}" if col else "Biblioteca documental CIOdD-UCR",
            "theme": theme_id,
            "themeName": theme_obj["name"],
            "themeShort": theme_obj["short"],
            "clusterId": theme_obj["clusterId"],
            "docType": doc_type,
            "status": "Publicado",
            "aiAccelerated": False,
            "coedition": "",
            "author": "Centro de Investigación Observatorio del Desarrollo (CIOdD-UCR)",
            "dateLabel": str(year),
            "highlight": f"Publicación del archivo documental institucional ({col})." if col else "Publicación oficial del CIOdD-UCR.",
            "summary": f"Documento PDF oficial preservado en el repositorio institucional del CIOdD-UCR dentro de la colección {col or 'General'}.",
            "toc": [],
            "keywords": [col] if col else [],
            "wordCount": None,
            "tablesCount": None,
            "imagesCount": None,
            "pages": pages,
            "pdfUrl": url,
            "pdfSizeKb": round(float(doc.get("sizeKb") or 0), 1),
            "coverImage": "",
            "figures": [],
            "related": [],
            "featured": False,
            "featuredRank": 999,
            "apaCitation": f"Centro de Investigación Observatorio del Desarrollo. ({year}). {title}. Universidad de Costa Rica.",
            "sourceOrigin": "Archivo histórico CIOdD",
        })

    # Orden: año desc, acelerados con IA primero, destacados primero, luego código
    reports.sort(key=lambda r: (-r["year"], 0 if r["aiAccelerated"] else 1, r["featuredRank"], r["id"]))

    years_sorted = sorted({r["year"] for r in reports}, reverse=True)
    latest_year = max([y for y, _ in year_folders], default=cfg.get("latestYear", 2026))
    latest_ai_reports = [r for r in reports if r["year"] == latest_year and r["aiAccelerated"]]

    stats_by_year = {}
    for y in years_sorted:
        yr_list = [r for r in reports if r["year"] == y]
        ai_list = [r for r in yr_list if r["aiAccelerated"]]
        stats_by_year[str(y)] = {
            "total": len(yr_list),
            "aiCount": len(ai_list),
            "themesCount": len({r["theme"] for r in yr_list}),
            "wordsTotal": sum(r["wordCount"] or 0 for r in ai_list),
            "tablesTotal": sum(r["tablesCount"] or 0 for r in ai_list),
            "imagesTotal": sum(r["imagesCount"] or 0 for r in ai_list),
        }

    return {
        "latestYear": latest_year,
        "years": years_sorted,
        "methodologyNote": cfg.get("methodologyNote", {}),
        "themes": themes,
        "statsByYear": stats_by_year,
        "totalReports": len(reports),
        "latestAiTotal": len(latest_ai_reports),
        "reports": reports,
    }


if __name__ == "__main__":
    data_json = V2 / "assets" / "data.json"
    docs_lib = json.loads(data_json.read_text(encoding="utf-8")).get("documentsLibrary", []) if data_json.exists() else []
    res = build_reports_showcase(docs_lib)
    print(
        f"Catalogo generado: {res['totalReports']} informes totales | "
        f"{res['latestAiTotal']} acelerados con IA en {res['latestYear']} | "
        f"Años: {res['years']}"
    )
    missing_pdf = [r["id"] for r in res["reports"] if not r["pdfUrl"]]
    if missing_pdf:
        print("Sin PDF aún:", len(missing_pdf), missing_pdf[:5])
