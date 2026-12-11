#!/usr/bin/env python3
"""Genera la presentación ejecutiva en PowerPoint (.pptx) del nuevo portal CIOdD UCR
con capturas reales estilo mockup del prototipo futurista v2.
"""
from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

# Rutas
WORKSPACE = Path("/Users/agustingomez/Downloads/CIODD PPT")
BRAIN = Path("/Users/agustingomez/.gemini/antigravity/brain/720a8820-e0fc-41c8-883b-306a72bdbf6f")
EV_OLD = BRAIN / "browser_evidence" / "77cc4dcf-3b88-4e7f-bb33-c6d18279d9cd"
EV_NEW = BRAIN / "browser_evidence" / "fb78e7b1-5568-4c77-b779-5b20c08fd9d9"

IMG_OLD = EV_OLD / "final_step_28.png"
IMG_HERO = EV_NEW / "final_step_22.png"
IMG_ORBIT = EV_NEW / "final_step_43.png"
IMG_SANKEY = EV_NEW / "final_step_66.png"
IMG_60S = EV_NEW / "final_step_72.png"
IMG_OBS = EV_NEW / "final_step_58.png"
IMG_SOCIAL = EV_NEW / "final_step_78.png"

OUT_PPTX = WORKSPACE / "Propuesta_Nuevo_Portal_CIOdD_UCR_2026.pptx"

# Paleta oficial UCR + estética futurista aprobada
C_ABISMO = RGBColor(0x05, 0x16, 0x24)
C_NAVY = RGBColor(0x0C, 0x34, 0x4E)
C_PANEL = RGBColor(0x0A, 0x25, 0x3B)
C_PANEL_2 = RGBColor(0x0F, 0x30, 0x4B)
C_AZUL = RGBColor(0x00, 0x5D, 0xA4)
C_CELESTE = RGBColor(0x41, 0xAD, 0xE7)
C_CYAN = RGBColor(0x00, 0xC0, 0xF3)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_TEXT_LIGHT = RGBColor(0xE8, 0xF4, 0xFB)
C_MUTED = RGBColor(0xA6, 0xC8, 0xDF)
C_BORDER = RGBColor(0x23, 0x5A, 0x80)
C_FOOTER_GRAY = RGBColor(0x32, 0x32, 0x32)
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


def set_bg(slide, color=C_ABISMO):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, x, y, w, h, fill_color, border_color=None, border_pt=1.0, rounded=False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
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
    tf.margin_left = Pt(2)
    tf.margin_right = Pt(2)
    tf.margin_top = Pt(2)
    tf.margin_bottom = Pt(2)
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    run = p.add_run()
    run.text = text
    run.font.name = FONT
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    return tb


def add_bullets(slide, x, y, w, h, items, size=12, color=C_TEXT_LIGHT, accent=C_CYAN, space_after=6):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Pt(2)
    tf.margin_right = Pt(2)
    tf.margin_top = Pt(2)
    tf.margin_bottom = Pt(2)
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.18
        if isinstance(item, tuple):
            lead, rest = item
            r0 = p.add_run()
            r0.text = "▸ "
            r0.font.name = FONT
            r0.font.size = Pt(size)
            r0.font.bold = True
            r0.font.color.rgb = accent
            r1 = p.add_run()
            r1.text = lead + " "
            r1.font.name = FONT
            r1.font.size = Pt(size)
            r1.font.bold = True
            r1.font.color.rgb = C_WHITE
            r2 = p.add_run()
            r2.text = rest
            r2.font.name = FONT
            r2.font.size = Pt(size)
            r2.font.color.rgb = color
        else:
            r0 = p.add_run()
            r0.text = "▸ "
            r0.font.name = FONT
            r0.font.size = Pt(size)
            r0.font.bold = True
            r0.font.color.rgb = accent
            r1 = p.add_run()
            r1.text = item
            r1.font.name = FONT
            r1.font.size = Pt(size)
            r1.font.color.rgb = color
    return tb


def add_pill(slide, x, y, w, h, text, bg=C_PANEL_2, fg=C_CYAN, border=C_CYAN, size=9.5):
    sh = add_rect(slide, x, y, w, h, bg, border_color=border, border_pt=1.0, rounded=True)
    sh.adjustments[0] = 0.45
    tf = sh.text_frame
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Pt(6)
    tf.margin_right = Pt(6)
    tf.margin_top = Pt(1)
    tf.margin_bottom = Pt(1)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    r.font.name = FONT
    r.font.size = Pt(size)
    r.font.bold = True
    r.font.color.rgb = fg
    return sh


def add_chrome(slide, slide_num, eyebrow, title, subtitle=None):
    set_bg(slide, C_ABISMO)
    # Cintillo superior oficial UCR Celeste
    add_rect(slide, 0, 0, 13.333, 0.12, C_CELESTE)
    # Pie discreto institucional
    add_rect(slide, 0, 7.12, 13.333, 0.38, C_FOOTER_GRAY)
    add_text(slide, 0.55, 7.17, 9.5, 0.28, "Universidad de Costa Rica · Centro de Investigación Observatorio del Desarrollo (CIOdD) · Propuesta Nuevo Portal Web", size=9, color=C_MUTED)
    add_text(slide, 11.4, 7.17, 1.4, 0.28, f"{slide_num:02d} / {TOTAL_SLIDES:02d}", size=9.5, color=C_CYAN, bold=True, align=PP_ALIGN.RIGHT)
    # Encabezado de diapositiva
    add_text(slide, 0.55, 0.28, 12.2, 0.26, eyebrow.upper(), size=9.5, color=C_CYAN, bold=True)
    add_text(slide, 0.55, 0.52, 12.2, 0.48, title, size=23, color=C_WHITE, bold=True)
    if subtitle:
        add_text(slide, 0.55, 0.98, 12.2, 0.34, subtitle, size=11.5, color=C_MUTED)


def add_browser_mockup(slide, img_path, x, y, w, h, url_label="https://ciodd.ucr.ac.cr", border_color=C_CELESTE):
    # Marco exterior del navegador
    add_rect(slide, x, y, w, h, C_PANEL, border_color=border_color, border_pt=1.4, rounded=True)
    bar_h = 0.28
    # Barra superior del navegador
    add_rect(slide, x + 0.02, y + 0.02, w - 0.04, bar_h, C_NAVY)
    # 3 puntos de ventana
    for idx, col in enumerate([C_CELESTE, C_AZUL, C_MUTED]):
        dot = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x + 0.12 + idx * 0.14), Inches(y + 0.1), Inches(0.09), Inches(0.09))
        dot.fill.solid()
        dot.fill.fore_color.rgb = col
        dot.line.fill.background()
    add_text(slide, x + 0.6, y + 0.05, w - 0.8, 0.22, url_label, size=8.5, color=C_MUTED)

    # Ajustar imagen preservando proporción exacta dentro del área interior
    pad = 0.06
    box_x = x + pad
    box_y = y + bar_h + pad
    box_w = w - 2 * pad
    box_h = h - bar_h - 2 * pad

    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = iw / ih
    if box_w / box_h > ratio:
        draw_h = box_h
        draw_w = draw_h * ratio
    else:
        draw_w = box_w
        draw_h = draw_w / ratio
    off_x = box_x + (box_w - draw_w) / 2
    off_y = box_y + (box_h - draw_h) / 2
    slide.shapes.add_picture(str(img_path), Inches(off_x), Inches(off_y), width=Inches(draw_w), height=Inches(draw_h))


def add_info_card(slide, x, y, w, h, badge_text, heading, bullets_or_text, border_color=C_BORDER, top_accent=C_CYAN):
    add_rect(slide, x, y, w, h, C_PANEL, border_color=border_color, border_pt=1.0, rounded=True)
    add_rect(slide, x + 0.02, y + 0.02, w - 0.04, 0.06, top_accent)
    add_text(slide, x + 0.18, y + 0.16, w - 0.36, 0.24, badge_text.upper(), size=8.5, color=top_accent, bold=True)
    add_text(slide, x + 0.18, y + 0.39, w - 0.36, 0.34, heading, size=13.5, color=C_WHITE, bold=True)
    if isinstance(bullets_or_text, list):
        add_bullets(slide, x + 0.18, y + 0.78, w - 0.36, h - 0.88, bullets_or_text, size=10.8, space_after=5)
    else:
        add_text(slide, x + 0.18, y + 0.78, w - 0.36, h - 0.88, bullets_or_text, size=11, color=C_TEXT_LIGHT)


# ============================================================================
# SLIDE 1: PORTADA EJECUTIVA
# ============================================================================
s1 = prs.slides.add_slide(BLANK)
set_bg(s1, C_ABISMO)
add_rect(s1, 0, 0, 13.333, 0.16, C_CELESTE)
add_rect(s1, 0, 7.12, 13.333, 0.38, C_FOOTER_GRAY)
add_text(s1, 0.55, 7.17, 10.5, 0.28, "Universidad de Costa Rica · Vicerrectoría de Investigación · Centro de Investigación Observatorio del Desarrollo (CIOdD)", size=9, color=C_MUTED)
add_text(s1, 11.4, 7.17, 1.4, 0.28, f"01 / {TOTAL_SLIDES:02d}", size=9.5, color=C_CYAN, bold=True, align=PP_ALIGN.RIGHT)

add_pill(s1, 0.6, 0.75, 4.15, 0.34, "● PROPUESTA DE REDISEÑO WEB · 2026", bg=C_PANEL_2, fg=C_CYAN, border=C_CYAN, size=9)
add_text(s1, 0.6, 1.25, 5.75, 1.65, "Nuevo Portal Web\nciodd.ucr.ac.cr", size=38, color=C_WHITE, bold=True, line_spacing=1.08)
add_text(s1, 0.6, 2.88, 5.65, 1.15, "Un observatorio inteligente, futurista y visual para acercar la investigación activa (2024–2027), los resultados y los datos abiertos a nuevas generaciones y tomadores de decisión.", size=13.5, color=C_MUTED, line_spacing=1.28)

# 4 píldoras de pilares
pillars = [
    ("Estándares CI-UCR", 0.6, 4.35, 2.55),
    ("Manual de Marca OCI", 3.3, 4.35, 2.75),
    ("Diagramas SVG Interactivos", 0.6, 4.82, 2.85),
    ("Copiloto IA + Datos", 3.6, 4.82, 2.45),
]
for lbl, px, py, pw in pillars:
    add_pill(s1, px, py, pw, 0.36, lbl, bg=C_PANEL, fg=C_TEXT_LIGHT, border=C_BORDER, size=9.5)

add_text(s1, 0.6, 5.65, 5.6, 0.95, "Documento de trabajo para revisión y acuerdos con Dirección, equipo investigador y área de TI antes de pasar a ajustes finales y trámite oficial ante la OCI y el CI-UCR.", size=10.5, color=C_MUTED)

# Mockup protagonista a la derecha
add_browser_mockup(s1, IMG_HERO, 6.45, 0.85, 6.35, 5.7, url_label="https://ciodd.ucr.ac.cr  ·  Prototipo Futurista v2", border_color=C_CYAN)

# ============================================================================
# SLIDE 2: DIAGNÓSTICO — ANTES VS. DESPUÉS
# ============================================================================
s2 = prs.slides.add_slide(BLANK)
add_chrome(
    s2, 2,
    "Diagnóstico del sitio actual vs. nueva visión",
    "Por qué rediseñar ciodd.ucr.ac.cr ahora",
    "Comparación directa entre el portal WordPress actual y el prototipo futurista enfocado en evidencia, IA y experiencia moderna."
)

# Izquierda: ANTES
add_pill(s2, 0.55, 1.42, 2.5, 0.3, "✕ SITIO ACTUAL (2022)", bg=C_WARN_BG, fg=C_WARN_TXT, border=C_WARN_TXT, size=9)
add_browser_mockup(s2, IMG_OLD, 0.55, 1.82, 5.85, 3.25, url_label="https://ciodd.ucr.ac.cr  (www falla SSL)", border_color=C_WARN_TXT)
add_bullets(s2, 0.55, 5.18, 5.85, 1.8, [
    ("Errores técnicos en vivo:", "Fallos JS de Elementor Pro superponen un bloque oscuro sobre el Policy Brief de portada."),
    ("Navegación y SSL rotos:", "www.ciodd.ucr.ac.cr da error de certificado; submenú 'Acerca de' oculta páginas clave."),
    ("Poco comprensible y desactualizado:", "PDF en carrusel, chat en inglés tapando logos, videos de 2022 y sin hub de datos/observatorios."),
], size=10.3, accent=C_WARN_TXT, space_after=4)

# Derecha: DESPUÉS
add_pill(s2, 6.9, 1.42, 3.05, 0.3, "✓ NUEVA PROPUESTA (2026)", bg=C_OK_BG, fg=C_OK_TXT, border=C_OK_TXT, size=9)
add_browser_mockup(s2, IMG_HERO, 6.9, 1.82, 5.88, 3.25, url_label="https://ciodd.ucr.ac.cr  ·  Prototipo v2", border_color=C_CYAN)
add_bullets(s2, 6.9, 5.18, 5.88, 1.8, [
    ("Tecnología e IA al frente:", "Copiloto de Conocimiento con citas reales y Radar Territorial interactivo de Costa Rica en SVG."),
    ("Foco en lo vigente (2024–2027):", "Destaca proyectos activos y resultados concretos; los 153 históricos pasan a Archivo a 1 clic."),
    ("100 % CI-UCR y OCI:", "Paleta oficial UCR, accesibilidad nativa CI-ACP-L01 sin overlays, 0 errores JS y listo para Web 5."),
], size=10.3, accent=C_CYAN, space_after=4)

# ============================================================================
# SLIDE 3: ARQUITECTURA DEL NUEVO PORTAL Y ENFOQUE CURATORIAL
# ============================================================================
s3 = prs.slides.add_slide(BLANK)
add_chrome(
    s3, 3,
    "Arquitectura de información y estrategia de contenido",
    "Estructura del portal: 6 módulos interconectados",
    "Diseñado como una experiencia visual continua que invita a explorar, procesar información y conectar con el CIOdD."
)

# Cintillo de decisión curatorial clave
add_rect(s3, 0.55, 1.42, 12.23, 0.98, C_PANEL_2, border_color=C_CYAN, border_pt=1.3, rounded=True)
add_text(s3, 0.78, 1.52, 11.8, 0.24, "DECISIÓN CURATORIAL CLAVE · MENOS RUIDO HISTÓRICO, MÁS IMPACTO ACTUAL", size=9.5, color=C_CYAN, bold=True)
add_text(s3, 0.78, 1.77, 11.8, 0.58, "El portal prioriza las 21 iniciativas activas y recientes (2024–2027) y sus productos verificables (Policy Briefs, Toolkits IA, Kérwá, OMOVI). Los 153 proyectos históricos (2001–2027) quedan accesibles en 1 clic dentro del Archivo Histórico.", size=11.2, color=C_WHITE)

modules = [
    ("01 · HERO + IA", "Copiloto IA y Radar SVG", "Barra conversacional con fuentes verificadas + mapa interactivo de Costa Rica con 5 ejes activos y barra de accesos rápidos (⌘K).", C_CYAN),
    ("02 · EXPLORADOR SVG", "Investigación Viva 2024–2027", "Sustituye listas de fichas por 3 diagramas SVG: Constelación Orbital, Flujo de Impacto (Sankey) y Línea de Tiempo.", C_CELESTE),
    ("03 · NARRATIVA VISUAL", "Datos en 60 Segundos", "Infografías SVG interactivas sin jerga académica: Salud Respiratoria, Anillo de Cartera 2024–2027 y Red UCR.", C_CYAN),
    ("04 · PLATAFORMAS", "Observatorios en Vivo", "Acceso directo con sparklines SVG al Observatorio del Envejecimiento, IA Ética, Coyuntura Pública y OMOVI-UCR.", C_CELESTE),
    ("05 · COMUNIDAD", "Redes Sociales y Vínculo", "Tarjetas accesibles hacia LinkedIn, YouTube, Instagram, Facebook, X y contacto directo para atraer nuevas generaciones.", C_CYAN),
    ("06 · TRANSVERSAL", "Accesibilidad y Gobernanza", "Barra nativa CI-ACP-L01 (modo claro, contraste, texto, pausa SVG), modal de El Centro/Reglamento y Archivo Histórico (153).", C_CELESTE),
]

for idx, (tag, head, desc, acc) in enumerate(modules):
    col = idx % 3
    row = idx // 3
    cx = 0.55 + col * 4.14
    cy = 2.60 + row * 2.16
    add_info_card(s3, cx, cy, 3.94, 1.98, tag, head, desc, border_color=C_BORDER, top_accent=acc)

# ============================================================================
# SLIDE 4: SECCIÓN 1 — HERO, COPILOTO IA Y RADAR SVG
# ============================================================================
s4 = prs.slides.add_slide(BLANK)
add_chrome(
    s4, 4,
    "Sección 1 · Portada y entrada inteligente",
    "Hero futurista: Copiloto IA + Radar Territorial SVG de Costa Rica",
    "Primera impresión tecnológica que permite consultar el conocimiento del CIOdD en segundos."
)

add_browser_mockup(s4, IMG_HERO, 0.55, 1.45, 7.95, 5.35, url_label="https://ciodd.ucr.ac.cr/#copiloto-ia", border_color=C_CYAN)

add_info_card(s4, 8.72, 1.45, 4.06, 1.72, "Componente de IA", "Copiloto de Conocimiento", [
    ("Consulta natural:", "Sintetiza proyectos 2024–2027 con citas verificadas."),
    ("Prompts rápidos:", "4 accesos temáticos para descubrir contenido al instante."),
], top_accent=C_CYAN)

add_info_card(s4, 8.72, 3.29, 4.06, 1.72, "Diagrama SVG #1", "Mapa Geoespacial Interactivo", [
    ("5 nodos activos:", "Clic o teclado actualiza el panel HUD en vivo."),
    ("Salto directo:", "Conecta el mapa con la Constelación SVG de ese eje."),
], top_accent=C_CELESTE)

add_info_card(s4, 8.72, 5.13, 4.06, 1.72, "Accesos y CI-ACP-L01", "Cintillo UCR + Accesibilidad", [
    ("Barra WCAG AA:", "Texto A-/A+, Modo Claro, Alto Contraste y pausa SVG."),
    ("Paleta rápida ⌘K:", "Búsqueda y acceso al Archivo Histórico (153)."),
], top_accent=C_AZUL)

# ============================================================================
# SLIDE 5: SECCIÓN 2A — EXPLORADOR SVG: CONSTELACIÓN ORBITAL
# ============================================================================
s5 = prs.slides.add_slide(BLANK)
add_chrome(
    s5, 5,
    "Sección 2A · Investigación Viva (2024–2027)",
    "Explorador SVG · Vista 1: Constelación Orbital Interactiva",
    "Reemplaza por completo las grillas aburridas de tarjetas por un mapa orbital de los 21 proyectos activos y recientes."
)

add_browser_mockup(s5, IMG_ORBIT, 0.55, 1.45, 8.1, 5.35, url_label="https://ciodd.ucr.ac.cr/#investigacion-viva  ·  Constelación Orbital", border_color=C_CYAN)

add_info_card(s5, 8.85, 1.45, 3.93, 2.55, "Lógica visual", "3 Órbitas de Vigencia y 5 Sectores", [
    ("Órbita interna:", "Proyectos activos 2026–2027 en ejecución."),
    ("Órbita media:", "Estratégicos multianuales y Acción Social (ED/TCU)."),
    ("Órbita externa:", "Recientes 2024–2025 con resultados consolidados."),
    ("Color por estado:", "Cian brillante = con resultado publicado; azul = en desarrollo."),
], top_accent=C_CYAN)

add_info_card(s5, 8.85, 4.18, 3.93, 2.62, "Experiencia de usuario", "Panel Inspector Sincronizado", [
    ("Cero saturación:", "Solo se despliega en detalle el proyecto que la persona elige explorar."),
    ("Recorrido guiado:", "Botones 'Anterior / Siguiente' permiten navegar toda la cartera fluida y ordenadamente."),
    ("Acceso a evidencia:", "Botón directo a ficha completa, Kérwá o plataforma del proyecto."),
], top_accent=C_CELESTE)

# ============================================================================
# SLIDE 6: SECCIÓN 2B — FLUJO DE IMPACTO (SANKEY) Y LÍNEA DE TIEMPO
# ============================================================================
s6 = prs.slides.add_slide(BLANK)
add_chrome(
    s6, 6,
    "Sección 2B · Múltiples formas de procesar la información",
    "Explorador SVG · Vista 2: Flujo de Impacto (Sankey) y Cronograma",
    "Con un clic el usuario cambia la vista para rastrear cómo los ejes se convierten en productos tangibles o ver el horizonte 2024–2027."
)

add_browser_mockup(s6, IMG_SANKEY, 0.55, 1.45, 8.1, 5.35, url_label="https://ciodd.ucr.ac.cr/#investigacion-viva  ·  Flujo de Impacto Sankey", border_color=C_CELESTE)

add_info_card(s6, 8.85, 1.45, 3.93, 2.6, "Diagrama Sankey SVG", "Trazabilidad Eje → Resultado", [
    ("3 columnas vivas:", "Ejes Estratégicos → Modalidad UCR → Resultados y Productos."),
    ("Rutas iluminadas:", "Tocar un bloque (ej. Policy Briefs o Toolkits IA) resalta los flujos y lista los proyectos vinculados."),
    ("Valor gerencial:", "Demuestra al instante la transferencia y retorno académico del CIOdD."),
], top_accent=C_CYAN)

add_info_card(s6, 8.85, 4.22, 3.93, 2.58, "Vista 3 incluida", "Línea de Tiempo SVG (2024–2027)", [
    ("Visión temporal:", "Cápsulas interactivas por año y periodo de vigencia de cada proyecto."),
    ("Indicador ✦:", "Señala qué iniciativas ya cuentan con productos entregados."),
    ("Misma interfaz:", "Comparte filtros de eje y el mismo Inspector sin recargar la página."),
], top_accent=C_AZUL)

# ============================================================================
# SLIDE 7: SECCIÓN 3 — DATOS EN 60 SEGUNDOS
# ============================================================================
s7 = prs.slides.add_slide(BLANK)
add_chrome(
    s7, 7,
    "Sección 3 · Divulgación comprensible para nuevas generaciones",
    "Datos en 60 segundos: resultados complejos hechos visuales",
    "Transforma Policy Briefs técnicos en historias SVG interactivas que se entienden en menos de un minuto."
)

add_browser_mockup(s7, IMG_60S, 0.55, 1.45, 8.1, 5.35, url_label="https://ciodd.ucr.ac.cr/#datos-60s", border_color=C_CYAN)

add_info_card(s7, 8.85, 1.45, 3.93, 2.55, "Antes vs. ahora", "Del bloque textual a historia visual", [
    ("Pregunta humana:", "'¿Quiénes son más vulnerables ante virus respiratorios?' en lugar de un resumen denso."),
    ("Gráfico SVG clicable:", "Cada barra etaria explica su implicación de política pública al tocarla."),
    ("Síntesis en 3 puntos:", "Hallazgo, recomendación y enlace a la ficha del proyecto C6723."),
], top_accent=C_CYAN)

add_info_card(s7, 8.85, 4.18, 3.93, 2.62, "3 pestañas interactivas", "Escalable a nuevos estudios", [
    ("1. Salud Respiratoria:", "396 boletines epidemiológicos (2019–2026)."),
    ("2. Cartera 2024–2027:", "Gráfico de anillo SVG interactivo por eje."),
    ("3. Red UCR:", "Barras SVG de las escuelas y sedes colaboradoras."),
    ("Formato editorial:", "Fácil de replicar para cada nuevo Policy Brief."),
], top_accent=C_CELESTE)

# ============================================================================
# SLIDE 8: SECCIÓN 4 — OBSERVATORIOS Y HERRAMIENTAS EN VIVO
# ============================================================================
s8 = prs.slides.add_slide(BLANK)
add_chrome(
    s8, 8,
    "Sección 4 · Ecosistema de plataformas abiertas",
    "Observatorios y herramientas en vivo",
    "Visibiliza en primer plano los observatorios temáticos que hoy no tienen sección propia en el sitio actual."
)

add_browser_mockup(s8, IMG_OBS, 0.55, 1.45, 8.1, 5.35, url_label="https://ciodd.ucr.ac.cr/#observatorios-redes", border_color=C_CELESTE)

add_info_card(s8, 8.85, 1.45, 3.93, 3.25, "4 Plataformas Destacadas", "Continuidad y dinamismo visual", [
    ("Observatorio del Envejecimiento:", "Serie pública de informes con Facultad de Medicina."),
    ("IA Ética · Erasmus+ UCR:", "Acceso directo a ethicalai.ucr.ac.cr y toolkit docente."),
    ("Radar de Coyuntura Pública:", "Policy Briefs de salud, regla fiscal y retos país."),
    ("Movilidad OMOVI-UCR:", "Hoja de ruta y costos económicos de siniestralidad vial."),
], top_accent=C_CYAN)

add_info_card(s8, 8.85, 4.88, 3.93, 1.92, "Acceso Abierto", "Conexión directa con Kérwá", [
    ("Sparklines SVG:", "Aportan señal visual de actividad continua sin sobrecargar."),
    ("Repositorio UCR:", "Botón visible al acervo de publicaciones en acceso abierto."),
], top_accent=C_AZUL)

# ============================================================================
# SLIDE 9: SECCIÓN 5 — COMUNIDAD, REDES SOCIALES Y FOOTER OCI
# ============================================================================
s9 = prs.slides.add_slide(BLANK)
add_chrome(
    s9, 9,
    "Sección 5 · Comunidad digital y cierre institucional",
    "Redes sociales integradas y pie de página oficial OCI (#323232)",
    "Combina cercanía con audiencias jóvenes con cumplimiento riguroso de los lineamientos de identidad web de la UCR."
)

add_browser_mockup(s9, IMG_SOCIAL, 0.55, 1.45, 8.1, 5.35, url_label="https://ciodd.ucr.ac.cr/#comunidad-redes", border_color=C_CYAN)

add_info_card(s9, 8.85, 1.45, 3.93, 2.55, "Redes y comunidad", "Canales visibles sin widgets invasivos", [
    ("6 canales clave:", "LinkedIn, YouTube, Instagram, Facebook, X y correo institucional."),
    ("Cero estorbos:", "Se elimina el chat flotante en inglés que hoy tapa textos y logos."),
    ("Propósito por red:", "Cada tarjeta indica qué encuentra el usuario (cápsulas, talleres, hilos)."),
], top_accent=C_CYAN)

add_info_card(s9, 8.85, 4.18, 3.93, 2.62, "Normativa OCI", "Pie de página reglamentario #323232", [
    ("Color y tipografía:", "Gris oscuro uniforme #323232 con enlaces blancos legibles."),
    ("Elementos obligatorios:", "Derechos reservados UCR, última actualización, contacto y UCR Transparente."),
    ("Gestión interna:", "Mantiene enlace al Módulo de Gestión Interna y ficha de estándares CI/OCI."),
], top_accent=C_CELESTE)

# ============================================================================
# SLIDE 10: CUMPLIMIENTO NORMATIVO CI-UCR Y OCI
# ============================================================================
s10 = prs.slides.add_slide(BLANK)
add_chrome(
    s10, 10,
    "Gobernanza técnica e identidad universitaria",
    "Cumplimiento integral: Estándares CI-UCR y Manual de Marca OCI",
    "El diseño futurista se construye 100 % dentro de las reglas institucionales, facilitando la aprobación oficial."
)

cards_norm = [
    ("Manual de Identidad Visual · OCI", "Identidad gráfica y contenido", [
        ("Paleta oficial UCR:", "Celeste (#41ADE7 / #00C0F3), Azul (#005DA4), Marino (#0C344E) y neutros. Cero colores ajenos."),
        ("Cintillo y Footer:", "Cintillo superior enlazado a ucr.ac.cr y pie de página gris oscuro #323232 reglamentario."),
        ("Tipografía y lenguaje:", "Arial estándar web de alta legibilidad y redacción con lenguaje inclusivo de género."),
    ], C_CYAN),
    ("CI-ACP-L01 · Ley 7600 / WCAG 2.2 AA", "Accesibilidad nativa real", [
        ("Sin overlays de terceros:", "Se reemplaza Pojo Accessibility por controles nativos integrados en el cintillo."),
        ("Control del usuario:", "Escala de texto (A-/A/A+), Modo Lectura Clara (cambia todo el sitio a claro), Alto Contraste y pausa SVG."),
        ("Teclado y semántica:", "Todos los diagramas SVG, filtros y modales son operables 100 % por teclado y lectores de pantalla."),
    ], C_CELESTE),
    ("CI-AGS-L02 · Hospedaje Web 5", "Seguridad y arquitectura limpia", [
        ("Cero plugins vulnerables:", "Arquitectura liviana HTML5/CSS3/JS + SVG sin Elementor Pro ni errores JS."),
        ("SSL y dominio canónico:", "Se coordina con el CI-UCR la corrección de https://www.ciodd.ucr.ac.cr y redirecciones 301."),
        ("Mantenibilidad:", "Datos actualizables mediante JSON/scripts o integrables a CMS liviano institucional."),
    ], C_AZUL),
    ("CI-DIR-D15 y Ley N.° 8968", "Control, privacidad y aprobación", [
        ("Privacidad por diseño:", "Solo publica datos abiertos/institucionales; excluye planillas, cuentas o datos sensibles."),
        ("Trámite OCI oficial:", "El prototipo navegable sirve como insumo directo para solicitar el visto bueno formal de la OCI."),
        ("Responsabilidad editorial:", "Define roles claros de actualización de proyectos, Policy Briefs y observatorios."),
    ], C_OK_TXT),
]

for idx, (tag, head, bullets, acc) in enumerate(cards_norm):
    col = idx % 2
    row = idx // 2
    cx = 0.55 + col * 6.24
    cy = 1.48 + row * 2.74
    add_info_card(s10, cx, cy, 5.98, 2.52, tag, head, bullets, border_color=C_BORDER, top_accent=acc)

# ============================================================================
# SLIDE 11: ACUERDOS PARA LA REUNIÓN Y HOJA DE RUTA
# ============================================================================
s11 = prs.slides.add_slide(BLANK)
add_chrome(
    s11, 11,
    "Próximos pasos para validar con el equipo",
    "Decisiones clave y hoja de ruta hacia producción",
    "Puntos concretos para conversar hoy con Dirección, equipo investigador y TI antes de cerrar los ajustes finales."
)

# Izquierda: Hoja de ruta en 4 etapas
add_text(s11, 0.55, 1.46, 5.9, 0.3, "HOJA DE RUTA PROPUESTA", size=10, color=C_CYAN, bold=True)
steps = [
    ("FASE 1 · Validación visual y contenidos", "Confirmar esta línea gráfica futurista, los 21 proyectos destacados (2024–2027), textos cortos y enlaces a informes/PDFs."),
    ("FASE 2 · Módulos complementarios", "Incorporar organigrama SVG en 'El Centro', sección de Vínculo Externo/Alianzas/Pasantías, formulario Ley 8968 y redes exactas."),
    ("FASE 3 · Auditoría WCAG y visto bueno OCI", "Pasar lista de chequeo CI-ACP-L01 y presentar el prototipo navegable a la OCI según protocolo CI-DIR-D15."),
    ("FASE 4 · Despliegue en Web 5 (CI-UCR)", "Publicar bajo HTTPS, corregir certificado de www.ciodd.ucr.ac.cr, activar redirecciones 301 y entregar guía de actualización."),
]
for i, (st_title, st_desc) in enumerate(steps):
    sy = 1.84 + i * 1.24
    add_rect(s11, 0.55, sy, 5.95, 1.08, C_PANEL, border_color=C_BORDER, border_pt=1.0, rounded=True)
    add_rect(s11, 0.55, sy, 0.1, 1.08, C_CYAN if i % 2 == 0 else C_CELESTE)
    add_text(s11, 0.8, sy + 0.1, 5.55, 0.28, st_title, size=11.5, color=C_WHITE, bold=True)
    add_text(s11, 0.8, sy + 0.4, 5.55, 0.62, st_desc, size=10.2, color=C_MUTED)

# Derecha: 5 preguntas para decidir en reunión
add_info_card(s11, 6.8, 1.46, 5.98, 5.26, "Agenda de decisión", "5 puntos para acordar con el equipo", [
    ("1. Aprobación del enfoque visual:", "¿Aprobamos esta estética futurista con diagramas SVG interactivos como línea oficial?"),
    ("2. Cartera y resultados destacados:", "¿Qué informes, Policy Briefs o proyectos 2024–2027 adicionales deben incluirse o priorizarse?"),
    ("3. Alcance del Copiloto IA:", "¿Salimos en fase 1 con motor local sobre datos curados (cero costo en Web 5) y en fase 2 conectamos a IA/RAG?"),
    ("4. Modelo de actualización en Web 5:", "¿Publicación estática asistida por script/JSON (máxima seguridad) o CMS institucional liviano?"),
    ("5. Redes y Módulo de Gestión Interna:", "Confirmar URLs oficiales de redes sociales y si el módulo de reservas se mantiene aparte."),
], border_color=C_CYAN, top_accent=C_CYAN)

# Guardar PPTX
prs.save(str(OUT_PPTX))
print(f"Saved presentation: {OUT_PPTX} ({OUT_PPTX.stat().st_size:,} bytes, {len(prs.slides)} slides)")
