#!/usr/bin/env python3
"""Auditoría automatizada de cumplimiento técnico CI-UCR para ciodd-web-v2.

Valida controles verificables de:
- CI-ACP-L01 (Accesibilidad WCAG 2.2 AA y PDFs etiquetados)
- CI-ADS-L01 V2.0 (Seguridad de la información, CSP, privacidad Ley 8968)
- CI-ACP-E01 / CI-C-11-2016 (Interfaz gráfica, menú ≤ 6 ítems, favicon, sin rojo en categorías)
"""
from __future__ import annotations

from pathlib import Path
import json
import re
import subprocess
import sys

V2 = Path(__file__).resolve().parents[1]


def main() -> int:
    html = (V2 / "index.html").read_text(encoding="utf-8")
    appjs = (V2 / "assets" / "app.js").read_text(encoding="utf-8")
    css = (V2 / "assets" / "styles.css").read_text(encoding="utf-8")
    data_txt = (V2 / "assets" / "data.json").read_text(encoding="utf-8")
    data = json.loads(data_txt)

    checks: list[tuple[str, bool, str]] = []

    # 1. CI-ACP-L01: Declaración de accesibilidad + contacto RID
    has_a11y_dlg = 'id="accessibilityDialog"' in html and "Bernal Calderón Boza" in html
    checks.append(("CI-ACP-L01 §6.1 · Apartado de accesibilidad con contacto oficial", has_a11y_dlg, "Modal #accessibilityDialog + RID"))

    # 2. CI-ACP-L01: 100% PDFs 2026 etiquetados
    pdfs_26 = sorted((V2 / "assets" / "media" / "informes" / "2026").glob("*.pdf"))
    untagged_26 = []
    for pdf in pdfs_26:
        out = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True).stdout
        if not re.search(r"Tagged:\s+yes", out):
            untagged_26.append(pdf.name)
    checks.append((
        "CI-ACP-L01 §6.2 · 100% PDFs 2026 etiquetados",
        len(pdfs_26) == 41 and len(untagged_26) == 0,
        f"{len(pdfs_26) - len(untagged_26)}/{len(pdfs_26)} etiquetados" + (f" (faltan: {untagged_26})" if untagged_26 else ""),
    ))

    # 3. CI-ACP-L01: Jerarquía H1–H3 sin saltos H4 en app.js
    h4_count = len(re.findall(r"<h4\b", html + appjs))
    h1_count = len(re.findall(r"<h1\b", html))
    checks.append(("CI-ACP-L01 §6.1 · Jerarquía de encabezados H1–H3 sin saltos H4", h4_count == 0 and h1_count == 6, f"H1={h1_count} (1 por vista), H4={h4_count}"))

    # 4. CI-ADS-L01: 0 inline onclick + CSP + .htaccess
    inline_onclick = len(re.findall(r"\bonclick=", html + appjs))
    has_csp = 'http-equiv="Content-Security-Policy"' in html and (V2 / ".htaccess").exists()
    checks.append(("CI-ADS-L01 §4.4 · Sin JS inline (onclick=) y CSP + .htaccess", inline_onclick == 0 and has_csp, f"onclick={inline_onclick}, CSP+htaccess={has_csp}"))

    # 5. CI-ADS-L01 §4.7: Privacidad (0 correos no-UCR, 0 menciones a Crucitas)
    emails = sorted(set(re.findall(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", data_txt)))
    non_ucr = [e for e in emails if not e.lower().endswith("ucr.ac.cr")]
    crucitas_hits = data_txt.lower().count("crucitas")
    checks.append(("CI-ADS-L01 §4.7 · Privacidad Ley 8968 y exclusión confidenciales", len(non_ucr) == 0 and crucitas_hits == 0, f"no-UCR={len(non_ucr)}, crucitas={crucitas_hits}"))

    # 6. CI-ADS-L01: enlaces externos seguros
    bad_blank = len(re.findall(r'target="_blank"(?![^>]*noopener)', html + appjs))
    checks.append(("CI-ADS-L01 · Enlaces externos con rel=noopener noreferrer", bad_blank == 0, f"sin noopener={bad_blank}"))

    # 7. CI-ACP-E01 §2.5.3: Menú principal compacto (2 a 6 ítems)
    nav_m = re.search(r'<nav id="mainNav".*?</nav>', html, flags=re.S)
    nav_links = len(re.findall(r"data-nav-view=", nav_m.group(0))) if nav_m else 0
    checks.append(("CI-ACP-E01 §2.5.3 · Menú principal compacto (2–6 ítems)", 2 <= nav_links <= 6, f"{nav_links} ítems en #mainNav"))

    # 8. CI-ACP-E01 §2.3.3: Favicon institucional
    has_fav = 'rel="icon"' in html and (V2 / "assets" / "favicon.svg").exists()
    checks.append(("CI-ACP-E01 §2.3.3 · Favicon institucional SVG", has_fav, "assets/favicon.svg"))

    # 9. CI-ACP-E01 §2.3.1: Sin rojo (#b91c1c) en categorías temáticas
    red_in_themes = any("#b91c1c" in str(t.get("accent", "")).lower() for t in data.get("reportsShowcase", {}).get("themes", []))
    red_in_app = "#b91c1c" in appjs.lower()
    checks.append(("CI-ACP-E01 §2.3.1 · Color rojo reservado a alertas (0 en categorías)", not red_in_themes and not red_in_app, f"rojo_temas={red_in_themes}, rojo_app={red_in_app}"))

    # 10. CI-ACP-E01 §2.7.2: Tablas con borde #666666
    has_table_std = "ci-standard-table" in html and "1px solid #666666" in css
    checks.append(("CI-ACP-E01 §2.7.2 · Tablas simples con borde #666666", has_table_std, ".ci-standard-table"))

    failed = 0
    for name, ok, detail in checks:
        mark = "PASS" if ok else "FAIL"
        if not ok:
            failed += 1
        print(f"[{mark}] {name} -> {detail}")

    print(f"\nResultado auditoría CI-UCR: {len(checks) - failed}/{len(checks)} controles aprobados.")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
