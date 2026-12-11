#!/usr/bin/env python3
"""Genera Propuesta_Nuevo_Portal_CIOdD_UCR_2026_v2.pptx con el formato v2 actualizado:
- Nombre oficial completo: Centro de Investigación Observatorio del Desarrollo de la Universidad de Costa Rica
- Ritmo cromático alternado (inspiración OpenAI, Anthropic, NASA y World Bank)
- Mapa vectorial real de 7 provincias de Costa Rica (desde GeoJSON)
- Explorador SVG a escala completa (Constelación Orbital, Flujo Sankey, Línea de Tiempo)
- Datos en 60 segundos: resultados accesibles (arena editorial)
- Red Neuronal Interactiva de 4 capas (Observatorios -> Temas -> Proyectos -> Salidas)
- Redes sociales con íconos circulares oficiales + Footer OCI #323232
- Marco normativo completo: Leyes 10554, 7600, 8968, 8292, Recursos Informáticos UCR, CI-UCR y OCI
"""
from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

WORKSPACE = Path("/Users/agustingomez/Downloads/CIODD PPT")
BRAIN = Path("/Users/agustingomez/.gemini/antigravity/brain/720a8820-e0fc-41c8-883b-306a72bdbf6f")
EV_OLD = BRAIN / "browser_evidence" / "77cc4dcf-3b88-4e7f-bb33-c6d18279d9cd"
EV_NEW = BRAIN / "browser_evidence" / "fb78e7b1-5568-4c77-b779-5b20c08fd9d9"

# Detectar captura más reciente del Sankey grafito (> step 131)
sankey_candidates = sorted(
    [p for p in EV_NEW.glob("final_step_*.png") if int(p.stem.split("_")[-1]) > 131],
    key=lambda p: int(p.stem.split("_")[-1]),
)
IMG_OLD = EV_OLD / "final_step_28.png"
IMG_HERO = EV_NEW / "final_step_125.png"
IMG_ORBIT = EV_NEW / "final_step_119.png"
IMG_SANKEY = sankey_candidates[-1] if sankey_candidates else (EV_NEW / "final_step_66.png")
IMG_60S = EV_NEW / "final_step_131.png"
IMG_NEURAL = EV_NEW / "final_step_97.png"
IMG_SOCIAL = EV_NEW / "final_step_103.png"

OUT_PPTX = WORKSPACE / "Propuesta_Nuevo_Portal_CIOdD_UCR_2026_v2.pptx"

# Paleta alternada UCR + OpenAI / Anthropic / NASA / World Bank
C_OBSIDIAN = RGBColor(0x0B, 0x0E, 0x13)
C_HERO_DARK = RGBColor(0x08, 0x13, 0x1D)
C_GRAPHITE = RGBColor(0x12, 0x15, 0x1A)
C_PANEL_DARK = RGBColor(0x16, 0x1B, 0x22)
C_PANEL_DARK_2 = RGBColor(0x1D, 0x24, 0x2E)
C_STONE = RGBColor(0xF5, 0xF4, 0xF0)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_INK = RGBColor(0x14, 0x18, 0x1F)
C_INK_MUTED = RGBColor(0x4B, 0x55, 0x63)
C_BORDER_LIGHT = RGBColor(0xDC, 0xE2, 0xE8)
C_BORDER_STONE = RGBColor(0xDF, 0xDD, 0xD4)
C_BORDER_DARK = RGBColor(0x2D, 0x37, 0x45)

C_AZUL = RGBColor(0x00, 0x5D, 0xA4)
C_MARINO = RGBColor(0x0C, 0x34, 0x4E)
C_CELESTE = RGBColor(0x41, 0xAD, 0xE7)
C_CYAN = RGBColor(0x00, 0xC0, 0xF3)
C_TEXT_LIGHT = RGBColor(0xEE, 0xF3, 0xF8)
C_MUTED_LIGHT = RGBColor(0xA8, 0xB7, 0xC6)
C_FOOTER = RGBColor(0x32, 0x32, 0x32)
C_OK_BG = RGBColor(0x0F, 0x46, 0x38)
C_OK_TXT = RGBColor(0x88, 0xF2, 0xC8)
C_WARN_BG = RGBColor(0x4E, 0x1A, 0x22)
C_WARN_TXT = RGBColor(0xFF, 0xB4, 0xBE)

FONT = "Arial"
TOTAL_SLIDES = 11

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]


def set_bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, x, y, w, h, fill_color, border_color=None, border_pt=1.0, rounded=False):
    st = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(st, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded:
        sh.adjustments[0] = 0.04
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill_color
    if border_color:
        sh.line.color.rgb = border_color
        sh.line.width = Pt(border_pt)
    else:
        sh.line.fill.background()
    return sh


def add_text(slide, x, y, w, h, text, size=13, color=C_TEXT_LIGHT, bold=False, align=PP_ALIGN.LEFT, line_spacing=1.18):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Pt(2)
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    r = p.add_run()
    r.text = text
    r.font.name = FONT
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = color
    return tb


def add_bullets(slide, x, y, w, h, items, size=11, color=C_TEXT_LIGHT, lead_color=C_WHITE, accent=C_CYAN, space_after=5):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Pt(2)
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.18
        r0 = p.add_run()
        r0.text = "▸ "
        r0.font.name = FONT
        r0.font.size = Pt(size)
        r0.font.bold = True
        r0.font.color.rgb = accent
        if isinstance(item, tuple):
            lead, rest = item
            r1 = p.add_run()
            r1.text = lead + " "
            r1.font.name = FONT
            r1.font.size = Pt(size)
            r1.font.bold = True
            r1.font.color.rgb = lead_color
            r2 = p.add_run()
            r2.text = rest
            r2.font.name = FONT
            r2.font.size = Pt(size)
            r2.font.color.rgb = color
        else:
            r1 = p.add_run()
            r1.text = item
            r1.font.name = FONT
            r1.font.size = Pt(size)
            r1.font.color.rgb = color
    return tb


def add_pill(slide, x, y, w, h, text, bg, fg, border, size=9):
    sh = add_rect(slide, x, y, w, h, bg, border_color=border, border_pt=1.0, rounded=True)
    sh.adjustments[0] = 0.45
    tf = sh.text_frame
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Pt(6)
    tf.margin_top = tf.margin_bottom = Pt(1)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    r.font.name = FONT
    r.font.size = Pt(size)
    r.font.bold = True
    r.font.color.rgb = fg
    return sh


def add_chrome(slide, slide_num, eyebrow, title, subtitle=None, bg=C_GRAPHITE, light=False):
    set_bg(slide, bg)
    add_rect(slide, 0, 0, 13.333, 0.12, C_CELESTE)
    add_rect(slide, 0, 7.12, 13.333, 0.38, C_FOOTER)
    add_text(slide, 0.55, 7.17, 10.6, 0.28, "Centro de Investigación Observatorio del Desarrollo de la Universidad de Costa Rica · Propuesta Nuevo Portal Web (v2)", size=8.8, color=C_MUTED_LIGHT)
    add_text(slide, 11.4, 7.17, 1.4, 0.28, f"{slide_num:02d} / {TOTAL_SLIDES:02d}", size=9.5, color=C_CYAN, bold=True, align=PP_ALIGN.RIGHT)
    add_text(slide, 0.55, 0.28, 12.2, 0.25, eyebrow.upper(), size=9.3, color=C_AZUL if light else C_CYAN, bold=True)
    add_text(slide, 0.55, 0.52, 12.2, 0.48, title, size=22.5, color=C_INK if light else C_WHITE, bold=True)
    if subtitle:
        add_text(slide, 0.55, 0.98, 12.2, 0.34, subtitle, size=11.3, color=C_INK_MUTED if light else C_MUTED_LIGHT)


def add_browser_mockup(slide, img_path, x, y, w, h, url_label="https://ciodd.ucr.ac.cr", border_color=C_CELESTE, light=False):
    frame_bg = C_WHITE if light else C_PANEL_DARK
    bar_bg = RGBColor(0xEA, 0xEE, 0xF3) if light else C_PANEL_DARK_2
    url_col = C_INK_MUTED if light else C_MUTED_LIGHT
    add_rect(slide, x, y, w, h, frame_bg, border_color=border_color, border_pt=1.3, rounded=True)
    bar_h = 0.27
    add_rect(slide, x + 0.02, y + 0.02, w - 0.04, bar_h, bar_bg)
    for idx, col in enumerate([C_CELESTE, C_AZUL, C_INK_MUTED]):
        dot = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x + 0.12 + idx * 0.14), Inches(y + 0.095), Inches(0.085), Inches(0.085))
        dot.fill.solid()
        dot.fill.fore_color.rgb = col
        dot.line.fill.background()
    add_text(slide, x + 0.58, y + 0.045, w - 0.75, 0.21, url_label, size=8.4, color=url_col)

    pad = 0.055
    bx, by, bw, bh = x + pad, y + bar_h + pad, w - 2 * pad, h - bar_h - 2 * pad
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = iw / ih
    if bw / bh > ratio:
        dh = bh
        dw = dh * ratio
    else:
        dw = bw
        dh = dw / ratio
    slide.shapes.add_picture(str(img_path), Inches(bx + (bw - dw) / 2), Inches(by + (bh - dh) / 2), width=Inches(dw), height=Inches(dh))


def add_info_card(slide, x, y, w, h, badge, heading, body, light=False, top_accent=C_CYAN, border_color=None):
    bg = C_WHITE if light else C_PANEL_DARK
    bdr = border_color or (C_BORDER_LIGHT if light else C_BORDER_DARK)
    head_col = C_INK if light else C_WHITE
    body_col = C_INK_MUTED if light else C_TEXT_LIGHT
    lead_col = C_INK if light else C_WHITE
    acc_col = C_AZUL if (light and top_accent == C_CYAN) else top_accent
    add_rect(slide, x, y, w, h, bg, border_color=bdr, border_pt=1.0, rounded=True)
    add_rect(slide, x + 0.02, y + 0.02, w - 0.04, 0.06, acc_col)
    add_text(slide, x + 0.18, y + 0.15, w - 0.36, 0.23, badge.upper(), size=8.4, color=acc_col, bold=True)
    add_text(slide, x + 0.18, y + 0.38, w - 0.36, 0.34, heading, size=13, color=head_col, bold=True)
    if isinstance(body, list):
        add_bullets(slide, x + 0.18, y + 0.76, w - 0.36, h - 0.84, body, size=10.5, color=body_col, lead_color=lead_col, accent=acc_col, space_after=4.5)
    else:
        add_text(slide, x + 0.18, y + 0.76, w - 0.36, h - 0.84, body, size=10.8, color=body_col)


# ============================================================================
# SLIDE 1: PORTADA EJECUTIVA (OBSIDIANA ESPACIAL)
# ============================================================================
s1 = prs.slides.add_slide(BLANK)
set_bg(s1, C_HERO_DARK)
add_rect(s1, 0, 0, 13.333, 0.16, C_CELESTE)
add_rect(s1, 0, 7.12, 13.333, 0.38, C_FOOTER)
add_text(s1, 0.55, 7.17, 10.6, 0.28, "Universidad de Costa Rica · Vicerrectoría de Investigación · Estrategia de Comunicación 2027", size=9, color=C_MUTED_LIGHT)
add_text(s1, 11.4, 7.17, 1.4, 0.28, f"01 / {TOTAL_SLIDES:02d}", size=9.5, color=C_CYAN, bold=True, align=PP_ALIGN.RIGHT)

add_pill(s1, 0.6, 0.68, 4.35, 0.34, "● PROPUESTA DE PORTAL WEB · VERSIÓN 2", bg=C_PANEL_DARK_2, fg=C_CYAN, border=C_CYAN, size=8.8)
add_text(s1, 0.6, 1.18, 5.75, 1.65, "Centro de Investigación\nObservatorio del Desarrollo", size=31, color=C_WHITE, bold=True, line_spacing=1.1)
add_text(s1, 0.6, 2.66, 5.7, 0.42, "de la Universidad de Costa Rica  ·  ciodd.ucr.ac.cr", size=15.5, color=C_CYAN, bold=True)
add_text(s1, 0.6, 3.18, 5.65, 1.1, "Arquitectura moderna con alternancia cromática, mapa vectorial real de Costa Rica, diagramas SVG interactivos, red neuronal de observatorios, resultados accesibles y cumplimiento normativo nacional e institucional.", size=12.5, color=C_MUTED_LIGHT, line_spacing=1.26)

for lbl, px, py, pw in [
    ("Mapa Real CR (GeoJSON)", 0.6, 4.46, 2.75),
    ("Red Neuronal SVG", 3.48, 4.46, 2.45),
    ("Leyes 10554·7600·8968·8292", 0.6, 4.94, 3.0),
    ("CI-UCR + OCI + Nodo VI", 3.72, 4.94, 2.45),
]:
    add_pill(s1, px, py, pw, 0.36, lbl, bg=C_PANEL_DARK, fg=C_TEXT_LIGHT, border=C_BORDER_DARK, size=9)

add_text(s1, 0.6, 5.66, 5.65, 0.92, "Documento de trabajo v2 para validación con Dirección, personal investigador, equipo TI y comunicación antes de la fase de ajustes finales y trámite oficial ante la OCI y el CI-UCR.", size=10.3, color=C_MUTED_LIGHT)

add_browser_mockup(s1, IMG_HERO, 6.45, 0.85, 6.35, 5.7, url_label="https://ciodd.ucr.ac.cr  ·  Versión 2 (Mapa Real CR + Ritmo Alternado)", border_color=C_CYAN)

# ============================================================================
# SLIDE 2: ANTES VS. DESPUÉS (GRAFITO CARBÓN)
# ============================================================================
s2 = prs.slides.add_slide(BLANK)
add_chrome(
    s2, 2,
    "Diagnóstico comparativo",
    "Del portal actual a una experiencia contemporánea y accesible",
    "Resuelve errores técnicos en vivo y actualiza la identidad visual tomando referencias de OpenAI, Anthropic, NASA y World Bank dentro de las normas UCR.",
    bg=C_GRAPHITE, light=False
)

add_pill(s2, 0.55, 1.42, 2.55, 0.3, "✕ SITIO ACTUAL (2022)", bg=C_WARN_BG, fg=C_WARN_TXT, border=C_WARN_TXT, size=9)
add_browser_mockup(s2, IMG_OLD, 0.55, 1.82, 5.85, 3.25, url_label="https://ciodd.ucr.ac.cr  (www falla SSL)", border_color=C_WARN_TXT)
add_bullets(s2, 0.55, 5.18, 5.85, 1.8, [
    ("Errores JS visibles:", "Elementor Pro superpone un bloque oscuro sobre el Policy Brief de portada."),
    ("Fallo SSL y navegación:", "www.ciodd.ucr.ac.cr da error de certificado; submenú 'Acerca de' oculta páginas."),
    ("Diseño y accesibilidad:", "Chat en inglés cubriendo logos, overlay Pojo en lugar de WCAG nativo y sin hub de datos."),
], size=10.2, accent=C_WARN_TXT, space_after=4)

add_pill(s2, 6.9, 1.42, 3.15, 0.3, "✓ NUEVA PROPUESTA (v2 · 2026)", bg=C_OK_BG, fg=C_OK_TXT, border=C_OK_TXT, size=9)
add_browser_mockup(s2, IMG_HERO, 6.9, 1.82, 5.88, 3.25, url_label="https://ciodd.ucr.ac.cr  ·  Formato v2", border_color=C_CYAN)
add_bullets(s2, 6.9, 5.18, 5.88, 1.8, [
    ("Identidad oficial y mapa real:", "Nombre completo UCR + mapa vectorial real de las 7 provincias de Costa Rica."),
    ("Ritmo cromático alternado:", "Alterna obsidiana, blanco, grafito, arena editorial y negro IA sin saturación azul."),
    ("Cumplimiento legal integral:", "Leyes 10554, 7600, 8968 y 8292 + normativa TI/OCI UCR + Estrategia 2027."),
], size=10.2, accent=C_CYAN, space_after=4)

# ============================================================================
# SLIDE 3: ARQUITECTURA Y ALTERNANCIA CROMÁTICA (ARENA EDITORIAL #F5F4F0)
# ============================================================================
s3 = prs.slides.add_slide(BLANK)
add_chrome(
    s3, 3,
    "Arquitectura visual y ritmo de secciones",
    "6 bloques con alternancia de color para dinamismo y legibilidad",
    "Inspirado en estándares editoriales y tecnológicos de World Bank, OpenAI, Anthropic y NASA, manteniendo los acentos oficiales UCR.",
    bg=C_STONE, light=True
)

# Banda resumen de alternancia
add_rect(s3, 0.55, 1.42, 12.23, 0.96, C_WHITE, border_color=C_AZUL, border_pt=1.3, rounded=True)
add_text(s3, 0.78, 1.52, 11.8, 0.24, "DECISIÓN CURATORIAL Y VISUAL · ENFOQUE 2024–2027 + CONTRASTE POR BLOQUE", size=9.2, color=C_AZUL, bold=True)
add_text(s3, 0.78, 1.77, 11.8, 0.56, "En lugar de un sitio monótono en azul o saturado de 153 registros históricos, cada sección alterna superficie clara/oscura y prioriza los 21 proyectos activos y recientes (2024–2027) con resultados verificables. El Archivo Histórico (153) queda a 1 clic.", size=11, color=C_INK)

blocks = [
    ("01 · OBSIDIANA (#08131D)", "Hero + Buscador IA + Mapa Real", "Nombre oficial UCR, buscador IA con citas reales y mapa vectorial GeoJSON de las 7 provincias de Costa Rica.", C_AZUL),
    ("02 · BLANCO PURO (#FFFFFF)", "Dock de Accesos Rápidos", "Respiro visual inmediato con 6 atajos de 1 clic: Constelación, Sankey, Datos 60s, Red Neuronal, El Centro y Archivo 153.", C_CELESTE),
    ("03 · GRAFITO (#12151A)", "Explorador SVG de Proyectos", "Navegación visual de los 21 proyectos activos en 3 vistas interactivas: Constelación Orbital, Flujo Sankey y Cronograma.", C_MARINO),
    ("04 · ARENA (#F5F4F0)", "Datos en 60s: Resultados Accesibles", "Comunicación pública de la ciencia (Políticas UCR 2026–2030): infografías SVG claras sobre salud, cartera y red UCR.", C_AZUL),
    ("05 · NEGRO IA (#0B0E13)", "Red Neuronal de Observatorios", "Red de 4 capas interactivas (Observatorios → Temas → Proyectos → Salidas) con salto directo a cada estructura.", C_CELESTE),
    ("06 · BLANCO + GRIS #323232", "Redes Oficiales + Footer OCI", "Íconos circulares oficiales de redes sociales, Nodo de Comunicación VI 2027, licencia CC y marco normativo.", C_MARINO),
]

for idx, (tag, head, desc, acc) in enumerate(blocks):
    col = idx % 3
    row = idx // 3
    cx = 0.55 + col * 4.14
    cy = 2.58 + row * 2.16
    add_info_card(s3, cx, cy, 3.94, 1.98, tag, head, desc, light=True, top_accent=acc, border_color=C_BORDER_STONE)

# ============================================================================
# SLIDE 4: SECCIÓN 1 — HERO + MAPA REAL DE COSTA RICA (OBSIDIANA)
# ============================================================================
s4 = prs.slides.add_slide(BLANK)
add_chrome(
    s4, 4,
    "Bloque 1 · Obsidiana espacial · Identidad oficial y territorio",
    "Hero: Nombre oficial UCR, Buscador IA y Mapa Real de Costa Rica",
    "Integra el mapa vectorial oficial de las 7 provincias (desde GeoJSON) con consulta inteligente y barra nativa CI-ACP-L01.",
    bg=C_HERO_DARK, light=False
)

add_browser_mockup(s4, IMG_HERO, 0.55, 1.45, 7.95, 5.38, url_label="https://ciodd.ucr.ac.cr/#copiloto-ia", border_color=C_CYAN)

add_info_card(s4, 8.72, 1.45, 4.06, 1.72, "Identidad oficial", "Nombre completo UCR", [
    ("Respeto institucional:", "Centro de Investigación Observatorio del Desarrollo de la Universidad de Costa Rica."),
    ("Cintillo UCR + ⌘K:", "Enlace directo a ucr.ac.cr y paleta rápida."),
], top_accent=C_CYAN)

add_info_card(s4, 8.72, 3.29, 4.06, 1.72, "Mapa GeoJSON real", "7 Provincias Vectoriales SVG", [
    ("Geometría oficial:", "Generado desde cri_admin1.geojson con proporción real."),
    ("Interactivo:", "Clic en provincia o eje ilumina territorio y actualiza HUD."),
], top_accent=C_CELESTE)

add_info_card(s4, 8.72, 5.13, 4.06, 1.70, "Buscador e inclusión", "Buscador IA + CI-ACP-L01", [
    ("Buscador IA:", "Sintetiza cartera 2024–2027 con citas clicables reales."),
    ("Accesibilidad nativa:", "Escala texto, todo en modo claro, contraste y pausa."),
], top_accent=C_AZUL)

# ============================================================================
# SLIDE 5: SECCIÓN 2A — CONSTELACIÓN ORBITAL A ESCALA COMPLETA (GRAFITO)
# ============================================================================
s5 = prs.slides.add_slide(BLANK)
add_chrome(
    s5, 5,
    "Bloque 3 · Grafito carbón (#12151A) · Investigación Viva 2024–2027",
    "Explorador SVG · Vista 1: Constelación Orbital a escala completa",
    "Escala corregida (100 % del ancho útil) sobre grafito neutro para resaltar los 21 proyectos activos sin monotonía azul.",
    bg=C_GRAPHITE, light=False
)

add_browser_mockup(s5, IMG_ORBIT, 0.55, 1.45, 8.1, 5.38, url_label="https://ciodd.ucr.ac.cr/#investigacion-viva  ·  Constelación Orbital", border_color=C_CYAN)

add_info_card(s5, 8.85, 1.45, 3.93, 2.58, "Escala y claridad", "3 Órbitas y 5 Sectores Estratégicos", [
    ("Órbita interna:", "Proyectos activos 2026–2027 en ejecución."),
    ("Órbita media:", "Estratégicos multianuales y Acción Social (ED/TCU)."),
    ("Órbita externa:", "Recientes 2024–2025 con resultados consolidados."),
    ("Contraste limpio:", "El fondo grafito hace destacar los nodos cian y blancos."),
], top_accent=C_CYAN)

add_info_card(s5, 8.85, 4.2, 3.93, 2.63, "Interacción guiada", "Inspector Lateral Sincronizado", [
    ("Sin muros de tarjetas:", "Muestra en detalle solo la investigación seleccionada."),
    ("Recorrido fluido:", "Botones 'Anterior / Siguiente' y filtros por eje."),
    ("Acceso directo:", "Enlace a ficha completa, plataforma externa o Kérwá."),
], top_accent=C_CELESTE)

# ============================================================================
# SLIDE 6: SECCIÓN 2B — FLUJO SANKEY Y LÍNEA DE TIEMPO (GRAFITO)
# ============================================================================
s6 = prs.slides.add_slide(BLANK)
add_chrome(
    s6, 6,
    "Bloque 3 · Vistas alternativas de procesamiento",
    "Explorador SVG · Vista 2: Flujo de Impacto (Sankey) y Cronograma",
    "Permite a distintos públicos procesar la misma cartera según su interés: impacto por producto o vigencia temporal 2024–2027.",
    bg=C_GRAPHITE, light=False
)

add_browser_mockup(s6, IMG_SANKEY, 0.55, 1.45, 8.1, 5.38, url_label="https://ciodd.ucr.ac.cr/#investigacion-viva  ·  Flujo de Impacto Sankey", border_color=C_CELESTE)

add_info_card(s6, 8.85, 1.45, 3.93, 2.6, "Trazabilidad Sankey", "Ejes → Modalidad → Resultados", [
    ("Flujos interactivos:", "Conecta los 5 ejes con Investigación, Acción Social y productos."),
    ("Rutas iluminadas:", "Tocar cualquier bloque filtra al instante los proyectos vinculados."),
    ("Rendición de cuentas:", "Evidencia transferencia y valor público (Ley N.° 10554)."),
], top_accent=C_CYAN)

add_info_card(s6, 8.85, 4.22, 3.93, 2.61, "Vista 3 · Cronograma", "Línea de Tiempo SVG (2024–2027)", [
    ("Vigencias claras:", "Cápsulas interactivas por año y proyectos vigentes continuos."),
    ("Señal ✦:", "Identifica proyectos que ya generaron productos públicos."),
    ("Coherencia total:", "Comparte filtros y el mismo panel Inspector."),
], top_accent=C_AZUL)

# ============================================================================
# SLIDE 7: SECCIÓN 3 — DATOS EN 60 SEGUNDOS (ARENA EDITORIAL #F5F4F0)
# ============================================================================
s7 = prs.slides.add_slide(BLANK)
add_chrome(
    s7, 7,
    "Bloque 4 · Arena editorial (#F5F4F0) · Inspiración Anthropic / World Bank",
    "Datos en 60 segundos: resultados accesibles",
    "Alineado con las Políticas Institucionales UCR 2026–2030 y el Reglamento de Investigación para divulgar ciencia en formatos interactivos.",
    bg=C_STONE, light=True
)

add_browser_mockup(s7, IMG_60S, 0.55, 1.45, 8.1, 5.38, url_label="https://ciodd.ucr.ac.cr/#datos-60s", border_color=C_AZUL, light=True)

add_info_card(s7, 8.85, 1.45, 3.93, 2.58, "Lenguaje accesible", "Comunicación pública de la ciencia", [
    ("Tono respetuoso:", "Presenta 'resultados accesibles' claros para toda la sociedad."),
    ("Gráfico SVG clicable:", "Cada barra etaria explica su implicación al interactuar."),
    ("Evidencia real:", "Resume 396 boletines epidemiológicos (Proyecto C6723)."),
], light=True, top_accent=C_AZUL, border_color=C_BORDER_STONE)

add_info_card(s7, 8.85, 4.2, 3.93, 2.63, "3 historias SVG", "Formato editorial replicable", [
    ("1. Salud Respiratoria:", "Prioridades de vigilancia (<5 y 75+ años)."),
    ("2. Cartera 2024–2027:", "Anillo SVG interactivo por eje estratégico."),
    ("3. Red UCR:", "Articulación con escuelas, centros y sedes regionales."),
    ("Respiro visual:", "El fondo arena descansa la vista entre bloques oscuros."),
], light=True, top_accent=C_CELESTE, border_color=C_BORDER_STONE)

# ============================================================================
# SLIDE 8: SECCIÓN 4 — RED NEURONAL INTERACTIVA DE OBSERVATORIOS (NEGRO IA)
# ============================================================================
s8 = prs.slides.add_slide(BLANK)
add_chrome(
    s8, 8,
    "Bloque 5 · Negro laboratorio IA (#0B0E13) · Nuevo diseño solicitado",
    "Red Neuronal Interactiva: Observatorios, Temas, Proyectos y Salidas",
    "Reemplaza las tarjetas estáticas por una arquitectura neuronal de 4 capas clicables que conducen directamente a otras estructuras.",
    bg=C_OBSIDIAN, light=False
)

add_browser_mockup(s8, IMG_NEURAL, 0.55, 1.45, 8.1, 5.38, url_label="https://ciodd.ucr.ac.cr/#red-neuronal", border_color=C_CYAN)

add_info_card(s8, 8.85, 1.45, 3.93, 2.75, "4 Capas Conectadas", "Estructura profunda por temas", [
    ("Capa 1 · Observatorios:", "IA Ética, Envejecimiento, Radar Territorial, OMOVI."),
    ("Capa 2 · Temas Clave:", "5 estructuras temáticas activas."),
    ("Capa 3 · Proyectos:", "Nodos emblemáticos 2024–2027."),
    ("Capa 4 · Salidas:", "Plataformas, Policy Briefs, Kérwá y Nodo VI 2027."),
], top_accent=C_CYAN)

add_info_card(s8, 8.85, 4.38, 3.93, 2.45, "Navegación inteligente", "Cada clic lleva a otra estructura", [
    ("Propagación visual:", "Al elegir una neurona se iluminan sus sinapsis en las 4 capas."),
    ("Salto contextual:", "El Inspector abre botones hacia la Constelación del eje, ficha del proyecto, Ethical AI o Kérwá."),
], top_accent=C_CELESTE)

# ============================================================================
# SLIDE 9: SECCIÓN 5 — REDES OFICIALES Y FOOTER OCI (BLANCO LIMPIO)
# ============================================================================
s9 = prs.slides.add_slide(BLANK)
add_chrome(
    s9, 9,
    "Bloque 6 y 7 · Blanco limpio + Footer oficial OCI (#323232)",
    "Redes sociales con íconos oficiales y pie de página institucional",
    "Alineado con la Estrategia de Comunicación 2027, el Nodo de Comunicación VI-UCR y el Manual de Identidad Visual.",
    bg=C_WHITE, light=True
)

add_browser_mockup(s9, IMG_SOCIAL, 0.55, 1.45, 8.1, 5.38, url_label="https://ciodd.ucr.ac.cr/#comunidad-redes", border_color=C_AZUL, light=True)

add_info_card(s9, 8.85, 1.45, 3.93, 2.58, "Íconos oficiales", "Estructura circular limpia", [
    ("Banda clara:", "Círculos oscuros con íconos blancos nítidos (Facebook, YouTube, Instagram, LinkedIn, X, Correo)."),
    ("Pie #323232:", "Círculos blancos oficiales con glifo oscuro según el ejemplo de referencia."),
    ("Sin estorbos:", "Elimina el chat flotante en inglés del sitio actual."),
], light=True, top_accent=C_AZUL)

add_info_card(s9, 8.85, 4.2, 3.93, 2.63, "Estrategia 2027 y OCI", "Cierre normativo completo", [
    ("Nodo VI-UCR:", "Enlace directo al Nodo de Comunicación de la Vicerrectoría de Investigación."),
    ("Licencia y fecha:", "CC BY-NC-ND 3.0 CR, derechos UCR 2026 y última actualización."),
    ("Transparencia:", "Accesos a UCR Transparente, Gestión Interna y Marco Normativo."),
], light=True, top_accent=C_CELESTE)

# ============================================================================
# SLIDE 10: MARCO NORMATIVO NACIONAL E INSTITUCIONAL (ARENA EDITORIAL)
# ============================================================================
s10 = prs.slides.add_slide(BLANK)
add_chrome(
    s10, 10,
    "Cumplimiento legal nacional e institucional UCR",
    "Marco normativo aplicable al nuevo portal ciodd.ucr.ac.cr",
    "El diseño moderno cumple rigurosamente las leyes nacionales y lineamientos técnicos de la UCR (CI y OCI).",
    bg=C_STONE, light=True
)

norm_cards = [
    ("Ley N.° 10554 · Transparencia", "Acceso a la Información Pública", [
        ("Transparencia activa:", "Proyectos vigentes, resultados, Kérwá y Archivo Histórico (153) en acceso abierto."),
        ("UCR Transparente:", "Enlace permanente en cintillo y pie de página conforme a gestión de información pública UCR."),
    ], C_AZUL),
    ("Ley N.° 7600 · CI-ACP-L01", "Accesibilidad Digital (WCAG 2.2 AA)", [
        ("Controles nativos:", "Escala A-/A/A+, Todo en Modo Claro, Alto Contraste, pausa de animaciones y subrayado."),
        ("Operación total:", "Teclado y lectores de pantalla en mapa real CR, Constelación, Sankey y Red Neuronal."),
    ], C_CELESTE),
    ("Ley N.° 8968 y Ley N.° 8292", "Datos Personales y Control Interno", [
        ("Privacidad (8968):", "Solo datos públicos agregados; excluye planillas, cuentas y datos sensibles; consentimiento en formularios."),
        ("Control Interno (8292):", "Trazabilidad verificable (SIGPRO/BItè/Kérwá), cortes explícitos, responsables y respaldos."),
    ], C_MARINO),
    ("Normativa UCR (CI + OCI + VI)", "Recursos Informáticos e Identidad", [
        ("TI UCR:", "Reglamento de Uso de Recursos Informáticos, CI-AGS-L02 (Web 5 / HTTPS) y CI-DIR-D15."),
        ("Comunicación UCR:", "Manual de Identidad Visual OCI, Reglamento de Comunicación 2024 y Políticas UCR 2026–2030."),
    ], C_AZUL),
]

for idx, (tag, head, bullets, acc) in enumerate(norm_cards):
    col = idx % 2
    row = idx // 2
    cx = 0.55 + col * 6.24
    cy = 1.48 + row * 2.74
    add_info_card(s10, cx, cy, 5.98, 2.52, tag, head, bullets, light=True, top_accent=acc, border_color=C_BORDER_STONE)

# ============================================================================
# SLIDE 11: ACUERDOS PARA LA REUNIÓN Y HOJA DE RUTA (OBSIDIANA)
# ============================================================================
s11 = prs.slides.add_slide(BLANK)
add_chrome(
    s11, 11,
    "Próximos pasos para acordar con el equipo",
    "Hoja de ruta y decisiones clave hacia producción en Web 5",
    "Agenda práctica para alinear Dirección, equipo investigador, Comunicación (Nodo VI) y TI.",
    bg=C_HERO_DARK, light=False
)

add_text(s11, 0.55, 1.46, 5.9, 0.3, "HOJA DE RUTA DE IMPLEMENTACIÓN", size=10, color=C_CYAN, bold=True)
steps = [
    ("FASE 1 · Validación de v2 y contenidos", "Confirmar alternancia visual, mapa real CR, Red Neuronal y completar enlaces a informes/PDFs de los 21 proyectos."),
    ("FASE 2 · Módulos complementarios", "Sumar organigrama SVG en 'El Centro', vista de Vínculo Externo/Pasantías, formulario Ley 8968 y URLs exactas de redes."),
    ("FASE 3 · Auditoría WCAG y visto bueno OCI", "Validar CI-ACP-L01 (Ley 7600) y gestionar aprobación formal ante la OCI (protocolo CI-DIR-D15) y Nodo VI."),
    ("FASE 4 · Despliegue en Web 5 (CI-UCR)", "Publicar bajo HTTPS, corregir certificado de www.ciodd.ucr.ac.cr, activar redirecciones 301 y guía de mantenimiento."),
]
for i, (st_title, st_desc) in enumerate(steps):
    sy = 1.84 + i * 1.24
    add_rect(s11, 0.55, sy, 5.95, 1.08, C_PANEL_DARK, border_color=C_BORDER_DARK, border_pt=1.0, rounded=True)
    add_rect(s11, 0.55, sy, 0.1, 1.08, C_CYAN if i % 2 == 0 else C_CELESTE)
    add_text(s11, 0.8, sy + 0.1, 5.55, 0.28, st_title, size=11.3, color=C_WHITE, bold=True)
    add_text(s11, 0.8, sy + 0.4, 5.55, 0.62, st_desc, size=10.1, color=C_MUTED_LIGHT)

add_info_card(s11, 6.8, 1.46, 5.98, 5.26, "Agenda de reunión", "5 acuerdos clave para avanzar", [
    ("1. Aprobación del formato v2:", "¿Confirmamos esta estructura alternada, mapa real CR y Red Neuronal como diseño base?"),
    ("2. Contenidos y resultados 2024–2027:", "¿Qué otros informes, Policy Briefs o capas de proyectos conviene incorporar en la Red Neuronal?"),
    ("3. Motor del Buscador IA:", "¿Publicamos fase 1 con motor local sobre JSON curado (cero costo en Web 5) y fase 2 con API/RAG?"),
    ("4. Flujo de actualización (Control Interno):", "¿Quién fungirá como persona responsable editorial y técnica ante el CI-UCR y el Nodo VI 2027?"),
    ("5. Redes y Módulo de Gestión Interna:", "Confirmar enlaces oficiales exactos de redes sociales y destino del módulo de reservas actual."),
], top_accent=C_CYAN, border_color=C_CYAN)

prs.save(str(OUT_PPTX))
print(f"Saved v2 presentation: {OUT_PPTX} ({OUT_PPTX.stat().st_size:,} bytes, {len(prs.slides)} slides, sankey={IMG_SANKEY.name})")
