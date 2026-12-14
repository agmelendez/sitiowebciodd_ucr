#!/usr/bin/env python3
"""Construye assets/data.js para el portal del Centro de Investigación Observatorio del
Desarrollo de la Universidad de Costa Rica (CIOdD).

Integra:
- Mapa real vectorial de las 7 provincias de Costa Rica desde cri_admin1.geojson.
- Cartera activa y últimos 2 años (2024–2027) con resultados verificables.
- Arquitectura de Red Neuronal (capas de observatorios, ejes, proyectos y salidas).
- Insumos de la Estrategia de Comunicación 2027 y Nodo de Comunicación VI-UCR.
"""
from __future__ import annotations

from pathlib import Path
import csv
import json
import math
import re
import sys
import unicodedata

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_reports_catalog import build_reports_showcase

ROOT = Path(__file__).resolve().parents[2]
V2 = Path(__file__).resolve().parents[1]
ASSETS = V2 / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)
INDICE = ROOT / "SitioOriginal" / "indice"
MEDIA_MANIFEST = json.loads((ASSETS / "media" / "manifest.json").read_text(encoding="utf-8"))
MEDIA_MAP = MEDIA_MANIFEST.get("files", {})


def local_media(rel_path: str | None) -> str:
    """Resuelve una ruta uploads/... del respaldo a su ruta local assets/media/..."""
    if not rel_path:
        return ""
    norm_p = unicodedata.normalize("NFC", rel_path)
    return MEDIA_MAP.get(norm_p) or MEDIA_MAP.get(rel_path) or ""


def clean_pdf_title(filename: str) -> str:
    stem = Path(filename).stem
    stem = stem.replace("_", " ").replace("-", " ")
    stem = re.sub(r"\s+", " ", stem).strip()
    return stem

dash = json.loads((ROOT / "ciodd-dashboard" / "assets" / "data.json").read_text(encoding="utf-8"))

# ---------------------------------------------------------------------------
# 1. Proyección vectorial real de Costa Rica desde cri_admin1.geojson
# ---------------------------------------------------------------------------
def rdp(pts, eps):
    if len(pts) < 3:
        return pts
    stack = [(0, len(pts) - 1)]
    keep = [False] * len(pts)
    keep[0] = keep[-1] = True
    while stack:
        s, e = stack.pop()
        x1, y1 = pts[s]
        x2, y2 = pts[e]
        dx, dy = x2 - x1, y2 - y1
        denom = math.hypot(dx, dy)
        max_d, idx = -1.0, -1
        for i in range(s + 1, e):
            x0, y0 = pts[i]
            dist = math.hypot(x0 - x1, y0 - y1) if denom == 0 else abs(dy * x0 - dx * y0 + x2 * y1 - y2 * x1) / denom
            if dist > max_d:
                max_d, idx = dist, i
        if max_d > eps and idx != -1:
            keep[idx] = True
            stack.append((s, idx))
            stack.append((idx, e))
    return [pt for pt, k in zip(pts, keep) if k]


geojson_path = ROOT / "Shapefiles and json Costa Rica " / "cri_admin_boundaries.geojson" / "cri_admin1.geojson"
geo = json.loads(geojson_path.read_text(encoding="utf-8"))

# Filtrar territorio continental + penínsulas principales (excluye Isla del Coco)
raw_provinces = []
all_lon, all_lat = [], []
for feat in geo["features"]:
    name = feat["properties"]["adm1_name"]
    code = feat["properties"]["adm1_pcode"]
    geom = feat["geometry"]
    polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
    rings = []
    for poly in polys:
        ext = poly[0]
        avg_lat = sum(c[1] for c in ext) / len(ext)
        avg_lon = sum(c[0] for c in ext) / len(ext)
        if avg_lat < 7.5 or avg_lon < -86.2:
            continue
        # Descartar islotes diminutos para mantener SVG ultra nítido y liviano
        simp = rdp(ext, 0.014)
        if len(simp) >= 5:
            rings.append(simp)
            for c in simp:
                all_lon.append(c[0])
                all_lat.append(c[1])
    raw_provinces.append({
        "name": name,
        "code": code,
        "centerLon": feat["properties"]["center_lon"],
        "centerLat": feat["properties"]["center_lat"],
        "rings": rings,
    })

min_lon, max_lon = min(all_lon), max(all_lon)
min_lat, max_lat = min(all_lat), max(all_lat)
cos_lat = math.cos(math.radians((min_lat + max_lat) / 2.0))

# Proyectar a viewBox SVG 460 x 360 preservando proporción real
VB_W, VB_H = 460.0, 360.0
PAD_X, PAD_Y = 34.0, 24.0
span_x = (max_lon - min_lon) * cos_lat
span_y = (max_lat - min_lat)
scale = min((VB_W - 2 * PAD_X) / span_x, (VB_H - 2 * PAD_Y) / span_y)
draw_w = span_x * scale
draw_h = span_y * scale
off_x = (VB_W - draw_w) / 2.0
off_y = (VB_H - draw_h) / 2.0


def project(lon, lat):
    x = off_x + (lon - min_lon) * cos_lat * scale
    y = off_y + (max_lat - lat) * scale
    return round(x, 1), round(y, 1)


costa_rica_provinces = []
for pr in raw_provinces:
    d_parts = []
    for ring in pr["rings"]:
        pts = [project(c[0], c[1]) for c in ring]
        d_parts.append("M" + " L".join(f"{x},{y}" for x, y in pts) + " Z")
    cx, cy = project(pr["centerLon"], pr["centerLat"])
    costa_rica_provinces.append({
        "code": pr["code"],
        "name": pr["name"],
        "cx": cx,
        "cy": cy,
        "d": " ".join(d_parts),
    })

# Coordenadas reales proyectadas para los 5 ejes estratégicos sobre Costa Rica
p_gam = project(-84.08, 9.93)       # San José / GAM (IA y Datos)
p_occ = project(-84.46, 10.45)      # Alajuela / Occidente (Salud y Coyuntura)
p_gua = project(-85.32, 10.42)      # Guanacaste (Territorio 2050)
p_car = project(-83.32, 9.98)       # Limón / Caribe (Juventudes y Local)
p_sur = project(-83.30, 8.95)       # Puntarenas / Pacífico Sur (Economía y Movilidad)

# ---------------------------------------------------------------------------
# 2. Catálogo Kérwá
# ---------------------------------------------------------------------------
kerwa = []
with open(ROOT / "Informes KERWA CIOdD.csv", encoding="utf-8-sig", newline="") as f:
    for r in csv.DictReader(f):
        title = (r.get("Título") or "").strip()
        if not title:
            continue
        raw_date = (r.get("Año") or "").strip()
        yr = int(raw_date[:4]) if len(raw_date) >= 4 and raw_date[:4].isdigit() else None
        kerwa.append({
            "title": title,
            "handle": (r.get("Handle") or "").strip(),
            "authors": (r.get("Autor(es)") or "").strip(),
            "type": (r.get("Tipo") or "documento").strip(),
            "projectCode": (r.get("Código Proyecto") or "").strip(),
            "year": yr,
        })
kerwa.sort(key=lambda x: (x["year"] or 0, x["title"]), reverse=True)

# ---------------------------------------------------------------------------
# 3. 5 Ejes Estratégicos proyectados sobre el mapa real de Costa Rica
# ---------------------------------------------------------------------------
clusters = [
    {
        "id": "ia-datos",
        "name": "IA Ética, Datos y Brecha Digital",
        "short": "IA y Datos",
        "mapX": p_gam[0],
        "mapY": p_gam[1],
        "provinces": ["San José", "Heredia"],
        "metric": "5 iniciativas activas",
        "headline": "Gobernanza de IA responsable, calidad de datos y cierre de brecha digital en Costa Rica.",
        "keyResult": "Toolkit docente Erasmus+, recomendaciones entregadas a Vicerrectorías UCR y plataforma ethicalai.ucr.ac.cr."
    },
    {
        "id": "salud-envejecimiento",
        "name": "Salud, Coyuntura y Envejecimiento",
        "short": "Salud y Coyuntura",
        "mapX": p_occ[0],
        "mapY": p_occ[1],
        "provinces": ["Alajuela", "Cartago"],
        "metric": "396 boletines analizados",
        "headline": "Alertas tempranas en salud pública, análisis de coyuntura y seguimiento a personas adultas mayores.",
        "keyResult": "Policy Brief IRAG 2019–2026 y serie pública del Observatorio del Envejecimiento con Facultad de Medicina."
    },
    {
        "id": "territorio-ambiente",
        "name": "Sostenibilidad Cantonal y Territorio 2050",
        "short": "Territorio 2050",
        "mapX": p_gua[0],
        "mapY": p_gua[1],
        "provinces": ["Guanacaste"],
        "metric": "Enfoque cantonal 2050",
        "headline": "Desempeño ambiental municipal, gasto verde local, recurso hídrico y planificación hacia 2050.",
        "keyResult": "Indicadores territoriales, Red GUIAS (agua y saneamiento) y acción social comunitaria ODS 2030 (TC-771)."
    },
    {
        "id": "juventudes-gobernanza",
        "name": "Juventudes, Democracia y Bienestar Local",
        "short": "Juventudes y Local",
        "mapX": p_car[0],
        "mapY": p_car[1],
        "provinces": ["Limón"],
        "metric": "22 años de serie electoral",
        "headline": "Participación política juvenil (2002–2024), arquitectura del bienestar local y agenda MiPyME.",
        "keyResult": "Artículo en acceso abierto en Kérwá (2026) sobre representación joven en elecciones municipales 2024."
    },
    {
        "id": "economia-movilidad",
        "name": "Economía Pública, Inclusión y Movilidad",
        "short": "Economía y Movilidad",
        "mapX": p_sur[0],
        "mapY": p_sur[1],
        "provinces": ["Puntarenas"],
        "metric": "Impacto fiscal y vial",
        "headline": "Efectos de la Regla Fiscal (2020–2026), hoja de ruta OMOVI-UCR, costo vial y empresariedad femenina.",
        "keyResult": "Hoja de ruta del Observatorio de Movilidad (OMOVI-UCR), estudio de costo de accidentes y formación ED-3661."
    }
]

# ---------------------------------------------------------------------------
# 4. Proyectos activos y últimos 2 años (2024–2027)
# ---------------------------------------------------------------------------
active_projects = [
    {
        "code": "C4522",
        "year": 2024,
        "period": "2024–2026",
        "status": "Activo",
        "modality": "Investigación",
        "cluster": "ia-datos",
        "title": "IA Ética: Educa e Innova — Inteligencia Artificial Responsable en la UCR",
        "plainSummary": "Proyecto Erasmus+ que desarrolla herramientas prácticas, capacitación docente y principios éticos para integrar la IA de forma responsable en la educación superior.",
        "resultBadge": "Toolkit IA + Recomendaciones 2026",
        "hasResult": True,
        "outputs": [
            "Toolkit práctico de implementación de IA Ética aplicado en taller docente (marzo 2026).",
            "Documento de recomendaciones de gobernanza entregado a las Vicerrectorías de Investigación y Docencia.",
            "Plataforma abierta ethicalai.ucr.ac.cr."
        ],
        "links": [
            {"label": "Plataforma Ethical AI", "url": "https://ethicalai.ucr.ac.cr/"},
            {"label": "Entrega de recomendaciones (Nota)", "blogId": "5990"},
            {"label": "Taller Toolkit IA Docente (Nota)", "blogId": "6066"}
        ]
    },
    {
        "code": "C6723",
        "year": 2026,
        "period": "2026",
        "status": "Activo",
        "modality": "Investigación",
        "cluster": "salud-envejecimiento",
        "title": "Análisis de Coyuntura Aplicado al Sistema de Salud Costarricense",
        "plainSummary": "Valida una metodología ágil de inteligencia epidemiológica y alertas estratégicas para traducir series de salud pública en decisiones oportunas.",
        "resultBadge": "Policy Brief IRAG 2019–2026",
        "hasResult": True,
        "outputs": [
            "Policy Brief: Enfermedades Respiratorias Agudas en Costa Rica (evidencia de 396 boletines del Ministerio de Salud).",
            "Identificación de concentración crítica en menores de 5 años y personas de 75+ años.",
            "Propuesta técnica de vigilancia integrada con datos abiertos."
        ],
        "links": [
            {"label": "Policy Brief IRAG 2019–2026 (PDF)", "url": "assets/media/documentos/Policy_Brief_Respiratorias_Costa_Rica_2019_2026_CIOdD_v2.pdf"},
            {"label": "Ver historia visual en 60s", "url": "#datos-60s"}
        ]
    },
    {
        "code": "C6196",
        "year": 2026,
        "period": "2026",
        "status": "Activo",
        "modality": "Investigación",
        "cluster": "ia-datos",
        "title": "Calidad de los Datos y Dimensión Ética en la Inteligencia Artificial",
        "plainSummary": "Evalúa cómo los sesgos, vacíos y estándares de calidad en bases de datos públicas condicionan la confiabilidad y equidad de sistemas basados en IA.",
        "resultBadge": "Marco de auditoría de datos",
        "hasResult": False,
        "outputs": [
            "Criterios técnicos para trazabilidad, documentación y calidad de datasets públicos.",
            "Insumos articulados con la línea de gobernanza digital del CIOdD."
        ],
        "links": []
    },
    {
        "code": "C6779",
        "year": 2026,
        "period": "2026",
        "status": "Activo",
        "modality": "Investigación",
        "cluster": "ia-datos",
        "title": "TIC y Brecha Digital en los Hogares Costarricenses",
        "plainSummary": "Mide las desigualdades territoriales y socioeconómicas en conectividad, dispositivos y aprovechamiento real de tecnologías digitales en Costa Rica.",
        "resultBadge": "Indicadores de brecha digital",
        "hasResult": False,
        "outputs": [
            "Diagnóstico actualizado de acceso y uso de TIC en hogares por región y perfil.",
            "Base para políticas de inclusión digital con enfoque territorial."
        ],
        "links": [
            {"label": "Informe PROSIC Hacia la SIC 2025 (PDF)", "url": "assets/media/documentos/Informe-Prosic-Hacia-la-SIC-2025.pdf"},
            {"label": "Gestión Final PROSIC 2005–2025 (PDF)", "url": "assets/media/documentos/Informe-de-gestion-final-Prosic-2005-2025.pdf"},
            {"label": "Nota PROSIC en Blog", "blogId": "6036"}
        ]
    },
    {
        "code": "C6744",
        "year": 2026,
        "period": "2026",
        "status": "Activo",
        "modality": "Investigación",
        "cluster": "ia-datos",
        "title": "Congreso Internacional RIDIT 2026 sobre Innovación Tecnológica",
        "plainSummary": "Articula la Red de Investigación y Docencia sobre Innovación Tecnológica en un espacio internacional sobre IA, transformación digital y desarrollo.",
        "resultBadge": "Red internacional RIDIT 2026",
        "hasResult": True,
        "outputs": [
            "Encuentro académico y transferencia entre universidades de América Latina y el Caribe.",
            "Sistematización de ponencias sobre innovación y desarrollo."
        ],
        "links": []
    },
    {
        "code": "ED-3698",
        "year": 2024,
        "period": "2024–2026",
        "status": "Activo",
        "modality": "Acción Social",
        "cluster": "ia-datos",
        "title": "Inteligencia Artificial en el Aula: Guía para la Educación Innovadora",
        "plainSummary": "Traduce la investigación en IA a guías prácticas, talleres y recursos educativos interactivos para docentes y estudiantes.",
        "resultBadge": "Guía docente + Talleres activos",
        "hasResult": True,
        "outputs": [
            "Módulos interactivos y materiales pedagógicos abiertos para uso responsable de IA.",
            "Capacitación directa a personal docente universitario."
        ],
        "links": [
            {"label": "Ver iniciativa Ethical AI", "url": "https://ethicalai.ucr.ac.cr/"}
        ]
    },
    {
        "code": "C6319",
        "year": 2026,
        "period": "2026",
        "status": "Activo",
        "modality": "Investigación",
        "cluster": "salud-envejecimiento",
        "title": "Análisis de Coyuntura y Toma de Decisiones Públicas",
        "plainSummary": "Genera conocimiento estratégico oportuno ante desafíos críticos del desarrollo nacional, conectando evidencia empírica con tomadores de decisión.",
        "resultBadge": "Radar de coyuntura nacional",
        "hasResult": True,
        "outputs": [
            "Síntesis rápidas y reportes temáticos de coyuntura para entidades públicas.",
            "Articulación de evidencia multi e interdisciplinaria en formatos accesibles."
        ],
        "links": [
            {"label": "Libro Política Pública Basada en Evidencia (PDF)", "url": "assets/media/documentos/libro.pdf"},
            {"label": "Sondeo Percepciones Políticas 2026 (PDF)", "url": "assets/media/documentos/Sondeo-de-opinion-sobre-percepciones-en-temas-politicos-e-intencion-de-voto-en-las-elecciones-presidenciales-2026-de-Costa-Rica-CIOdD-UCR-Setiembre-2025.pdf"}
        ]
    },
    {
        "code": "C7018",
        "year": 2027,
        "period": "2026–2027",
        "status": "Activo",
        "modality": "Investigación",
        "cluster": "salud-envejecimiento",
        "title": "Gasto Público Dirigido a la Persona Adulta Mayor en Gobiernos Locales (2018–2026)",
        "plainSummary": "Cuantifica cuánto y cómo invierten las municipalidades costarricenses en programas y servicios para el envejecimiento saludable.",
        "resultBadge": "Serie municipal 2018–2026",
        "hasResult": False,
        "outputs": [
            "Mapeo presupuestario local orientado al bienestar de la población adulta mayor.",
            "Continuidad directa del Observatorio del Envejecimiento (C3237)."
        ],
        "links": [
            {"label": "VII Informe ObEn (PDF)", "url": "assets/media/documentos/SETIMO-INFORME-ObEn.pdf"},
            {"label": "VI Informe INSAN-PAM (PDF)", "url": "assets/media/documentos/VI-Informe-INSAN-PAM.pdf"},
            {"label": "Estudio Edadismo (PDF)", "url": "assets/media/documentos/Edadismo.pdf"},
            {"label": "Ver colección completa ObEn (Blog)", "blogId": "5958"}
        ]
    },
    {
        "code": "C6125",
        "year": 2026,
        "period": "2026",
        "status": "Activo",
        "modality": "Investigación",
        "cluster": "territorio-ambiente",
        "title": "Sostenibilidad Ambiental en los Cantones de Costa Rica",
        "plainSummary": "Evalúa desde una perspectiva territorial el desempeño ambiental de los cantones del país para identificar brechas y buenas prácticas locales.",
        "resultBadge": "Métrica ambiental cantonal",
        "hasResult": False,
        "outputs": [
            "Sistema de indicadores comparables de desempeño ambiental municipal.",
            "Visualización territorial para planificación local."
        ],
        "links": []
    },
    {
        "code": "C6124",
        "year": 2026,
        "period": "2026",
        "status": "Activo",
        "modality": "Investigación",
        "cluster": "territorio-ambiente",
        "title": "Gasto Público en Protección Ambiental en Gobiernos Locales",
        "plainSummary": "Analiza la inversión municipal en gestión ambiental, residuos y conservación para orientar financiamiento verde descentralizado.",
        "resultBadge": "Análisis fiscal ambiental",
        "hasResult": False,
        "outputs": [
            "Evidencia sobre capacidad e inversión ambiental de los gobiernos locales.",
            "Complemento económico al índice de sostenibilidad cantonal."
        ],
        "links": []
    },
    {
        "code": "C5257",
        "year": 2025,
        "period": "2025–2026",
        "status": "Activo",
        "modality": "Investigación",
        "cluster": "territorio-ambiente",
        "title": "Planificación para el Desarrollo Sostenible en Cantones y Ciudades hacia el 2050",
        "plainSummary": "Proyecta escenarios urbanos y territoriales de largo plazo para apoyar planes reguladores y ciudades más resilientes en Costa Rica.",
        "resultBadge": "Informe técnico en expediente",
        "hasResult": True,
        "outputs": [
            "Documento base de planificación territorial sostenible con horizonte 2050.",
            "Metodología de diagnóstico para gobiernos locales."
        ],
        "links": [
            {"label": "Tablero Territorio Vivo (Power BI)", "url": "https://app.powerbi.com/view?r=eyJrIjoiNGQyOTk0Y2ItMTdhMS00NTY5LTg3YWMtNDViODFhNzY3NDcwIiwidCI6ImFkNjNmZDZmLWE4OTctNDljZS1hZWU5LTRmYzYxNzY1NjY4YSJ9&pageName=ReportSectiond2475ec0d1d52c555a38"},
            {"label": "IDH Cantonal Ajustado 2023 (PDF)", "url": "assets/media/documentos/Indice-de-Desarrollo-Humano-Cantonal-y-su-Ajustes-por-el-PIB-Ajuste-datos-al-2023.pdf"}
        ]
    },
    {
        "code": "TC-771",
        "year": 2025,
        "period": "2025–2028",
        "status": "Activo",
        "modality": "Acción Social",
        "cluster": "territorio-ambiente",
        "title": "Espacios Educativos Comunitarios para los Objetivos de Desarrollo Sostenible 2030",
        "plainSummary": "Trabajo Comunal Universitario que lleva la Agenda 2030 a comunidades y centros educativos mediante talleres participativos.",
        "resultBadge": "TCU activo en comunidades",
        "hasResult": True,
        "outputs": [
            "Procesos formativos comunitarios con participación estudiantil UCR.",
            "Materiales didácticos accesibles sobre sostenibilidad local."
        ],
        "links": []
    },
    {
        "code": "C3721",
        "year": 2024,
        "period": "Vigente",
        "status": "Activo",
        "modality": "Asociado",
        "cluster": "territorio-ambiente",
        "title": "Red GUIAS: Gestión Integrada de Agua Potable y Saneamiento",
        "plainSummary": "Red universitaria interdisciplinaria dedicada a investigar acceso al agua potable, saneamiento y gestión integrada del recurso hídrico.",
        "resultBadge": "Red interdisciplinaria UCR",
        "hasResult": True,
        "outputs": [
            "Articulación científica entre centros y escuelas UCR en recurso hídrico."
        ],
        "links": []
    },
    {
        "code": "C6120",
        "year": 2026,
        "period": "2026",
        "status": "Activo",
        "modality": "Investigación",
        "cluster": "juventudes-gobernanza",
        "title": "Costa Rica: 22 Años de Participación Política Electoral en Clave Juventudes (2002–2024)",
        "plainSummary": "Examina dos décadas de participación, representación y tendencias electorales de las personas jóvenes en comicios nacionales y locales.",
        "resultBadge": "Serie histórica 2002–2024",
        "hasResult": True,
        "outputs": [
            "Continuidad de los hallazgos publicados en Kérwá sobre elecciones municipales 2024.",
            "Base de datos longitudinal sobre participación juvenil."
        ],
        "links": [
            {"label": "Artículo en Kérwá (2026)", "url": "https://hdl.handle.net/10669/104394"},
            {"label": "Sondeo Elecciones 2026 (PDF)", "url": "assets/media/documentos/Sondeo-de-opinion-sobre-percepciones-en-temas-politicos-e-intencion-de-voto-en-las-elecciones-presidenciales-2026-de-Costa-Rica-CIOdD-UCR-Setiembre-2025.pdf"}
        ]
    },
    {
        "code": "C7017",
        "year": 2027,
        "period": "2026–2027",
        "status": "Activo",
        "modality": "Investigación",
        "cluster": "juventudes-gobernanza",
        "title": "Arquitectura del Bienestar Local en Gobiernos Locales (2023–2024)",
        "plainSummary": "Investiga cómo las municipalidades institucionalizan políticas sociales para reducir desigualdades territoriales.",
        "resultBadge": "Estudio de política social local",
        "hasResult": False,
        "outputs": [
            "Mapa institucional de programas sociales municipales en Costa Rica."
        ],
        "links": []
    },
    {
        "code": "C4101",
        "year": 2024,
        "period": "2024–2025",
        "status": "Reciente (Resultado)",
        "modality": "Investigación",
        "cluster": "juventudes-gobernanza",
        "title": "Elecciones Municipales 2024 en Clave Juventudes",
        "plainSummary": "Analizó candidaturas, electividad y representación de personas jóvenes en los gobiernos locales tras los comicios de 2024.",
        "resultBadge": "Artículo Kérwá + Informe final",
        "hasResult": True,
        "outputs": [
            "Artículo original en acceso abierto: 'Representación joven y poder local: elecciones municipales en Costa Rica, 2024'.",
            "Informe final consolidado (complementado por C5166 en 2025)."
        ],
        "links": [
            {"label": "Abrir artículo en Kérwá", "url": "https://hdl.handle.net/10669/104394"}
        ]
    },
    {
        "code": "C4102",
        "year": 2024,
        "period": "2024",
        "status": "Reciente (Resultado)",
        "modality": "Investigación",
        "cluster": "juventudes-gobernanza",
        "title": "Agenda Nacional y Política Sectorial MiPyME en el Ámbito Local",
        "plainSummary": "Evaluó cómo aterrizan las políticas nacionales de apoyo a micro, pequeñas y medianas empresas en los ecosistemas locales.",
        "resultBadge": "Informe final completado",
        "hasResult": True,
        "outputs": [
            "Informe de resultados sobre articulación nacional-local para MiPyMEs."
        ],
        "links": []
    },
    {
        "code": "C7029",
        "year": 2027,
        "period": "2026–2027",
        "status": "Activo",
        "modality": "Investigación",
        "cluster": "economia-movilidad",
        "title": "La Regla Fiscal: Efectos en el Presupuesto Nacional de Costa Rica (2020–2026)",
        "plainSummary": "Estima empíricamente el impacto de la regla fiscal sobre la inversión pública, servicios esenciales y presupuesto nacional.",
        "resultBadge": "Evaluación fiscal 2020–2026",
        "hasResult": False,
        "outputs": [
            "Modelado cuantitativo de partidas presupuestarias bajo regla fiscal.",
            "Insumos técnicos para debate público presupuestario."
        ],
        "links": []
    },
    {
        "code": "C4746",
        "year": 2024,
        "period": "2024",
        "status": "Reciente (Resultado)",
        "modality": "Investigación",
        "cluster": "economia-movilidad",
        "title": "Hoja de Ruta del Observatorio de Movilidad (OMOVI-UCR)",
        "plainSummary": "Diseñó la arquitectura técnica e institucional para crear un observatorio universitario de movilidad sostenible y seguridad vial.",
        "resultBadge": "Hoja de ruta OMOVI-UCR",
        "hasResult": True,
        "outputs": [
            "Hoja de ruta metodológica y de gobernanza para OMOVI-UCR.",
            "Complementado por C5140 (Estimación del costo de los accidentes de tránsito, 2025)."
        ],
        "links": []
    },
    {
        "code": "C5140",
        "year": 2025,
        "period": "2025",
        "status": "Reciente (Resultado)",
        "modality": "Investigación",
        "cluster": "economia-movilidad",
        "title": "Estimación del Costo de los Accidentes de Tránsito en Costa Rica",
        "plainSummary": "Calcula el impacto económico y social de la siniestralidad vial para fundamentar políticas de prevención y seguridad en carretera.",
        "resultBadge": "Informe de estimación 2025",
        "hasResult": True,
        "outputs": [
            "Informe técnico de cuantificación económica de accidentes viales."
        ],
        "links": []
    },
    {
        "code": "ED-3661",
        "year": 2025,
        "period": "2025–2027",
        "status": "Activo",
        "modality": "Acción Social",
        "cluster": "economia-movilidad",
        "title": "Inclusión Financiera por Medio de la Empresariedad Femenina",
        "plainSummary": "Programa de educación continua que fortalece capacidades financieras, digitales y de gestión en emprendimientos liderados por mujeres.",
        "resultBadge": "Educación Continua activa",
        "hasResult": True,
        "outputs": [
            "Ciclos de formación práctica en inclusión financiera en alianza externa.",
            "Vigencia renovada 2025–2027."
        ],
        "links": []
    }
]

# ---------------------------------------------------------------------------
# 5. Arquitectura de Red Neuronal (Observatorios -> Capas Temáticas -> Proyectos -> Estructuras de Destino)
# ---------------------------------------------------------------------------
neural_layers = [
    {
        "id": "input",
        "title": "CAPA 1 · OBSERVATORIOS",
        "subtitle": "Fuentes y monitoreo vivo",
        "nodes": [
            {
                "id": "in-ia",
                "label": "IA Ética UCR",
                "sub": "Erasmus+ · Gobernanza",
                "cluster": "ia-datos",
                "projects": ["C4522", "C6196", "C6779", "ED-3698"],
                "summary": "Plataforma abierta de inteligencia artificial responsable, calidad de datos y formación docente universitaria.",
                "targetAction": {"label": "Abrir Plataforma Ethical AI ↗", "url": "https://ethicalai.ucr.ac.cr/"},
                "secondaryAction": {"label": "Ver eje en Visualizador de proyectos →", "clusterJump": "ia-datos"}
            },
            {
                "id": "in-env",
                "label": "Obs. Envejecimiento",
                "sub": "Medicina + Cátedra",
                "cluster": "salud-envejecimiento",
                "projects": ["C7018", "C6723", "C6319"],
                "summary": "Seguimiento interdisciplinario de personas adultas mayores, gasto municipal y vigilancia en salud pública.",
                "targetAction": {"label": "Ver colección ObEn en Blog →", "url": "#blog-ciodd"},
                "secondaryAction": {"label": "Ver eje en Visualizador de proyectos →", "clusterJump": "salud-envejecimiento"}
            },
            {
                "id": "in-terr",
                "label": "Radar Territorial",
                "sub": "84 Cantones · ODS",
                "cluster": "territorio-ambiente",
                "projects": ["C6125", "C6124", "C5257", "TC-771", "C3721"],
                "summary": "Métricas ambientales cantonales, gestión hídrica (Red GUIAS) y planificación urbana sostenible hacia 2050.",
                "targetAction": {"label": "Explorar eje Territorio 2050 →", "clusterJump": "territorio-ambiente"},
                "secondaryAction": {"label": "Ver Flujo de impacto →", "vizJump": "sankey"}
            },
            {
                "id": "in-omovi",
                "label": "Movilidad OMOVI",
                "sub": "Vialidad y Economía",
                "cluster": "economia-movilidad",
                "projects": ["C4746", "C5140", "C7029", "ED-3661"],
                "summary": "Hoja de ruta del Observatorio de Movilidad, costo de siniestralidad vial, regla fiscal e inclusión financiera.",
                "targetAction": {"label": "Explorar eje Economía y Movilidad →", "clusterJump": "economia-movilidad"},
                "secondaryAction": {"label": "Ver cronograma 2024–2027 →", "vizJump": "timeline"}
            }
        ]
    },
    {
        "id": "hidden1",
        "title": "CAPA 2 · TEMAS CLAVE",
        "subtitle": "Estructuras temáticas activas",
        "nodes": [
            {
                "id": "h1-ia",
                "label": "IA y Brecha Digital",
                "sub": "5 proyectos activos",
                "cluster": "ia-datos",
                "projects": ["C4522", "C6196", "C6779", "C6744", "ED-3698"],
                "summary": "Estructura temática centrada en ética algorítmica, calidad de datos públicos, TIC en hogares y congreso RIDIT 2026.",
                "targetAction": {"label": "Abrir en Visualizador de proyectos →", "clusterJump": "ia-datos"},
                "secondaryAction": {"label": "Abrir ficha C4522 →", "projectModal": "C4522"}
            },
            {
                "id": "h1-salud",
                "label": "Salud y Coyuntura",
                "sub": "3 proyectos activos",
                "cluster": "salud-envejecimiento",
                "projects": ["C6723", "C6319", "C7018"],
                "summary": "Alertas tempranas epidemiológicas, análisis de coyuntura para política pública e inversión municipal en envejecimiento.",
                "targetAction": {"label": "Ver Historia de Salud en 60s →", "url": "#datos-60s"},
                "secondaryAction": {"label": "Abrir ficha C6723 →", "projectModal": "C6723"}
            },
            {
                "id": "h1-terr",
                "label": "Sostenibilidad 2050",
                "sub": "5 iniciativas",
                "cluster": "territorio-ambiente",
                "projects": ["C6125", "C6124", "C5257", "TC-771", "C3721"],
                "summary": "Desempeño ambiental municipal, gasto verde, recurso hídrico y trabajo comunal ODS 2030.",
                "targetAction": {"label": "Explorar proyectos de Territorio →", "clusterJump": "territorio-ambiente"},
                "secondaryAction": {"label": "Abrir ficha C6125 →", "projectModal": "C6125"}
            },
            {
                "id": "h1-juv",
                "label": "Juventudes y Local",
                "sub": "4 iniciativas",
                "cluster": "juventudes-gobernanza",
                "projects": ["C6120", "C7017", "C4101", "C4102"],
                "summary": "22 años de participación electoral juvenil, arquitectura de política social local y agenda MiPyME.",
                "targetAction": {"label": "Explorar proyectos de Juventudes →", "clusterJump": "juventudes-gobernanza"},
                "secondaryAction": {"label": "Leer artículo en Kérwá ↗", "url": "https://hdl.handle.net/10669/104394"}
            },
            {
                "id": "h1-econ",
                "label": "Fiscal y Movilidad",
                "sub": "4 iniciativas",
                "cluster": "economia-movilidad",
                "projects": ["C7029", "C4746", "C5140", "ED-3661"],
                "summary": "Impacto de la regla fiscal 2020–2026, seguridad vial, OMOVI-UCR y empresariedad femenina.",
                "targetAction": {"label": "Explorar proyectos de Economía →", "clusterJump": "economia-movilidad"},
                "secondaryAction": {"label": "Abrir ficha C7029 →", "projectModal": "C7029"}
            }
        ]
    },
    {
        "id": "hidden2",
        "title": "CAPA 3 · PROYECTOS",
        "subtitle": "Nodos emblemáticos 2024–2027",
        "nodes": [
            {
                "id": "h2-c4522",
                "label": "C4522 · IA Ética",
                "sub": "+ ED-3698 Aula",
                "cluster": "ia-datos",
                "projects": ["C4522", "ED-3698"],
                "summary": "Toolkit docente, talleres 2026 y recomendaciones formales a las Vicerrectorías de Investigación y Docencia.",
                "targetAction": {"label": "Abrir ficha completa C4522 →", "projectModal": "C4522"},
                "secondaryAction": {"label": "Ir a ethicalai.ucr.ac.cr ↗", "url": "https://ethicalai.ucr.ac.cr/"}
            },
            {
                "id": "h2-c6723",
                "label": "C6723 · Salud IRAG",
                "sub": "396 boletines",
                "cluster": "salud-envejecimiento",
                "projects": ["C6723", "C6319"],
                "summary": "Policy Brief epidemiológico 2019–2026 con prioridades de vigilancia en menores de 5 años y 75+.",
                "targetAction": {"label": "Abrir ficha completa C6723 →", "projectModal": "C6723"},
                "secondaryAction": {"label": "Ver gráfico interactivo →", "url": "#datos-60s"}
            },
            {
                "id": "h2-c6125",
                "label": "C6125 · Cantones",
                "sub": "+ C5257 2050",
                "cluster": "territorio-ambiente",
                "projects": ["C6125", "C5257", "C6124"],
                "summary": "Evaluación ambiental municipal, inversión verde y planificación territorial sostenible hacia 2050.",
                "targetAction": {"label": "Abrir ficha completa C6125 →", "projectModal": "C6125"},
                "secondaryAction": {"label": "Ver eje en Visualizador de proyectos →", "clusterJump": "territorio-ambiente"}
            },
            {
                "id": "h2-c6120",
                "label": "C6120 · Juventudes",
                "sub": "+ C4101 Kérwá",
                "cluster": "juventudes-gobernanza",
                "projects": ["C6120", "C4101", "C7017"],
                "summary": "Serie electoral 2002–2024 y artículo arbitrado sobre representación joven en poder local.",
                "targetAction": {"label": "Abrir ficha completa C6120 →", "projectModal": "C6120"},
                "secondaryAction": {"label": "Leer en Kérwá ↗", "url": "https://hdl.handle.net/10669/104394"}
            },
            {
                "id": "h2-c7029",
                "label": "C7029 · Regla Fiscal",
                "sub": "+ C4746 OMOVI",
                "cluster": "economia-movilidad",
                "projects": ["C7029", "C4746", "C5140"],
                "summary": "Efectos fiscales en el presupuesto nacional 2020–2026, hoja de ruta OMOVI y costo vial.",
                "targetAction": {"label": "Abrir ficha completa C7029 →", "projectModal": "C7029"},
                "secondaryAction": {"label": "Abrir ficha OMOVI →", "projectModal": "C4746"}
            }
        ]
    },
    {
        "id": "output",
        "title": "CAPA 4 · SALIDAS",
        "subtitle": "Destino e impacto público",
        "nodes": [
            {
                "id": "out-ia",
                "label": "Plataformas y Toolkits",
                "sub": "ethicalai.ucr.ac.cr",
                "cluster": "ia-datos",
                "projects": ["C4522", "ED-3698", "C6196"],
                "summary": "Herramientas digitales abiertas y guías aplicables en aulas y gestión universitaria.",
                "targetAction": {"label": "Ir a Plataforma Ethical AI ↗", "url": "https://ethicalai.ucr.ac.cr/"},
                "secondaryAction": {"label": "Ver Flujo de impacto →", "vizJump": "sankey"}
            },
            {
                "id": "out-pb",
                "label": "Policy Briefs y Alertas",
                "sub": "Decisión pública",
                "cluster": "salud-envejecimiento",
                "projects": ["C6723", "C6319", "C7018", "C7029"],
                "summary": "Síntesis visuales y recomendaciones técnicas directas para ministerios, municipalidades y rectoría.",
                "targetAction": {"label": "Ir a Datos en 60 segundos →", "url": "#datos-60s"},
                "secondaryAction": {"label": "Abrir ficha C6723 →", "projectModal": "C6723"}
            },
            {
                "id": "out-kerwa",
                "label": "Repositorio Kérwá",
                "sub": "Acceso abierto UCR",
                "cluster": "juventudes-gobernanza",
                "projects": ["C4101", "C6120", "C5257", "C4746"],
                "summary": "Artículos científicos, libros e informes institucionales preservados con identificador permanente Handle.",
                "targetAction": {"label": "Abrir Repositorio Kérwá ↗", "url": "https://www.kerwa.ucr.ac.cr/"},
                "secondaryAction": {"label": "Consultar Archivo Histórico (153)", "dialog": "historicalDialog"}
            },
            {
                "id": "out-nodo",
                "label": "Nodo Comunicación VI",
                "sub": "Vicerrectoría de Investigación · UCR",
                "cluster": "territorio-ambiente",
                "projects": ["TC-771", "ED-3661", "C6744", "C3721"],
                "summary": "Articulación con el Nodo de Comunicación de la Vicerrectoría de Investigación para la divulgación interactiva y accesible de resultados.",
                "targetAction": {"label": "Ver canales y redes →", "url": "#comunidad-redes"},
                "secondaryAction": {"label": "Conocer El Centro y Gobernanza", "dialog": "centerDialog"}
            }
        ]
    }
]

neural_edges = [
    # Capa 1 -> Capa 2
    ("in-ia", "h1-ia"), ("in-ia", "h1-juv"),
    ("in-env", "h1-salud"), ("in-env", "h1-juv"),
    ("in-terr", "h1-terr"), ("in-terr", "h1-econ"),
    ("in-omovi", "h1-econ"), ("in-omovi", "h1-terr"),
    # Capa 2 -> Capa 3
    ("h1-ia", "h2-c4522"), ("h1-ia", "h2-c6723"),
    ("h1-salud", "h2-c6723"),
    ("h1-terr", "h2-c6125"), ("h1-terr", "h2-c6120"),
    ("h1-juv", "h2-c6120"), ("h1-juv", "h2-c4522"),
    ("h1-econ", "h2-c7029"), ("h1-econ", "h2-c6125"),
    # Capa 3 -> Capa 4
    ("h2-c4522", "out-ia"), ("h2-c4522", "out-nodo"),
    ("h2-c6723", "out-pb"), ("h2-c6723", "out-nodo"),
    ("h2-c6125", "out-kerwa"), ("h2-c6125", "out-nodo"),
    ("h2-c6120", "out-kerwa"), ("h2-c6120", "out-pb"),
    ("h2-c7029", "out-pb"), ("h2-c7029", "out-kerwa"),
]

collab_units = [
    {"unit": k.title(), "count": v}
    for k, v in list(dash["people"].get("collaborator_units", {}).items())[:8]
]

# ---------------------------------------------------------------------------
# 6. Migración estructurada desde SitioOriginal/indice/ (Nosotros, Blog, Proyectos y Documentos)
# ---------------------------------------------------------------------------
equipo_idx = json.loads((INDICE / "equipo_y_valores.json").read_text(encoding="utf-8"))
news_idx = json.loads((INDICE / "noticias_y_publicaciones.json").read_text(encoding="utf-8"))
proj_orig_idx = json.loads((INDICE / "proyectos_sitio_original.json").read_text(encoding="utf-8"))
cat_idx = json.loads((INDICE / "catalogo_multimedia_y_documentos.json").read_text(encoding="utf-8"))

# 6.1 Nosotros: Estructura del Observatorio, Gobernanza, Investigadores(as), Valores y Alianzas
group_defs = [
    ("investigadores", "Personas Investigadoras", "Dirección y equipo académico interdisciplinario que ejecuta proyectos de investigación y acción social."),
    ("direccion_apoyo", "Dirección y Apoyo", "Dirección, Subdirección (en proceso), Jefatura Administrativa y gestión informática (GTI)."),
    ("consejo_cientifico", "Consejo Científico", "Órgano colegiado encargado de orientar la excelencia metodológica y las agendas de investigación."),
    ("consejo_asesor", "Consejo Asesor", "Instancia estratégica que articula prioridades institucionales y vinculación nacional."),
    ("exdirectores", "Exdirectores (1997–2026)", "Trayectoria de liderazgo que consolidó al Observatorio y su paso a Centro de Investigación."),
]

type_to_group = {
    "inv": "investigadores",
    "": "investigadores",
    "perApo": "direccion_apoyo",
    "conCie": "consejo_cientifico",
    "conAse": "consejo_asesor",
    "exDir": "exdirectores",
}

# Bajas confirmadas del equipo (ya no forman parte del CIOdD)
EXCLUDED_MEMBERS = {
    "carolina ovares sanchez",
    "valeria castro obando",
    "alejandro amador zamora",
}

# Estandarización oficial de títulos académicos y ortografía
NAME_NORMALIZATION = {
    "victoria e. hernandez mora": "M.Sc. Victoria E. Hernández Mora",
    "carlos murillo zamora": "Dr. Carlos Murillo Zamora",
    "johanna tenorio quesada": "M.Sc. Johanna Tenorio Quesada",
    "bernal calderon boza": "Lic. Bernal Calderón Boza",
    "karina warner cordero": "M.Sc. Karina Warner Cordero",
    "monserrat alfaro moscoso": "M.Sc. Monserrat Alfaro Moscoso",
    "henry lizano mora": "Lic. Henry Lizano Mora",
    "agustin gomez melendez": "MSI. Agustín Gómez Meléndez",
    "ariana coca barrera": "Licda. Ariana Coca Barrera",
    "carlos leonardo chacon rodriguez": "Lic. Carlos Leonardo Chacón Rodríguez",
    "emiliana rivera meza": "M.Sc. Emiliana Rivera Meza",
    "paula maria ramirez alfaro": "Mag. Paula María Ramírez Alfaro",
    "adrian lara petitdemange": "Dr. Adrián Lara Petitdemange",
    "juan jose alvarado barrientos": "Dr. Juan José Alvarado Barrientos",
    "shu wei chou chen": "Dr. Shu Wei Chou Chen",
    "edgar e. guiterrez espeleta": "Dr. Edgar E. Gutiérrez Espeleta",
    "edgar e. gutierrez espeleta": "Dr. Edgar E. Gutiérrez Espeleta",
    "anabelle ulate quiros": "M.Sc. Anabelle Ulate Quirós",
    "pablo sauma fiatt": "Dr. Pablo Sauma Fiatt",
    "felipe montoya greenheck": "Dr. Felipe Montoya Greenheck",
}

TITLE_PREFIX_RE = re.compile(r"^(?:dr\.|dra\.|m\.?sc\.?|msi\.|mag\.|licda\.|lic\.)\s+", re.I)


def strip_accents_lower(text: str) -> str:
    return unicodedata.normalize("NFKD", text or "").encode("ascii", "ignore").decode("ascii").lower().strip()


def base_person_key(raw_name: str) -> str:
    cleaned = TITLE_PREFIX_RE.sub("", (raw_name or "").strip())
    return re.sub(r"\s+", " ", strip_accents_lower(cleaned))


grouped_members = {gid: [] for gid, _, _ in group_defs}
for m in equipo_idx["miembros"]:
    gid = type_to_group.get(m.get("tipo_de_miembro", ""), "investigadores")
    bkey = base_person_key(m["nombre"])
    if bkey in EXCLUDED_MEMBERS:
        continue

    # Dr. Carlos Murillo Zamora concluyó su periodo como Director el 16 de diciembre de 2026
    # y pasa a Exdirectores (se mantiene como Catedrático en Personas Investigadoras)
    if bkey == "carlos murillo zamora" and gid in ("direccion_apoyo", "consejo_cientifico", "consejo_asesor"):
        continue

    std_name = NAME_NORMALIZATION.get(bkey, m["nombre"].strip())
    role = (m.get("puesto") or "").strip()
    period = (m.get("periodo") or "").strip()
    sort_rank = 2  # 0=Directora, 1=Subdirección, 2=Investigadores/Apoyo alfabético

    if bkey == "victoria e. hernandez mora":
        role = "Directora"
        sort_rank = 0
    elif gid == "exdirectores":
        if bkey == "carlos murillo zamora":
            role = "Exdirector"
            period = "2020 – 16 dic. 2026"
        elif bkey == "edgar e. guiterrez espeleta" or bkey == "edgar e. gutierrez espeleta":
            role = "Exdirector (Fundador)"
        elif bkey == "anabelle ulate quiros":
            role = "Exdirectora"
        else:
            role = "Exdirector"
    elif bkey == "carlos murillo zamora" and gid == "investigadores":
        role = "Catedrático · Investigador"
    elif not role:
        role = "Investigador(a)"

    foto_rel = (m.get("foto") or {}).get("relative_path", "")
    grouped_members[gid].append({
        "id": m["id"],
        "name": std_name,
        "role": role,
        "unit": m.get("unidad_base") or "Centro de Investigación Observatorio del Desarrollo",
        "specialty": m.get("especialidad") or "",
        "period": period,
        "email": m.get("contacto") or "",
        "photo": local_media(foto_rel),
        "_rank": sort_rank,
        "_alpha": base_person_key(std_name),
    })

# Incorporaciones adicionales confirmadas al equipo investigador
grouped_members["investigadores"].append({
    "id": "emiliana-rivera-meza",
    "name": "M.Sc. Emiliana Rivera Meza",
    "role": "Investigadora",
    "unit": "Centro de Investigación Observatorio del Desarrollo",
    "specialty": "Envejecimiento",
    "period": "",
    "email": "emiliana.rivera@ucr.ac.cr",
    "photo": "assets/media/equipo/Emiliana-Rivera-Meza.jpg",
    "_rank": 2,
    "_alpha": base_person_key("M.Sc. Emiliana Rivera Meza"),
})

# Agregar tarjeta institucional de Subdirección en proceso de nombramiento en orden jerárquico
for gid in ("investigadores", "direccion_apoyo", "consejo_cientifico", "consejo_asesor"):
    grouped_members[gid].append({
        "id": f"subdireccion-{gid}",
        "name": "Subdirección del Centro",
        "role": "En proceso de nombramiento",
        "unit": "Centro de Investigación Observatorio del Desarrollo",
        "specialty": "",
        "period": "",
        "email": "ciodd@ucr.ac.cr",
        "photo": "",
        "isVacancy": True,
        "_rank": 1,
        "_alpha": "",
    })

# Ordenar: Directora (0) -> Subdirección (1) -> Resto en orden alfabético por nombre propio (2)
for gid in ("investigadores", "direccion_apoyo", "consejo_cientifico", "consejo_asesor"):
    grouped_members[gid].sort(key=lambda item: (item["_rank"], item["_alpha"]))

# Ordenar exdirectores cronológicamente del más reciente al fundador
def _period_key(item):
    m = re.search(r"(\d{4})", item.get("period", ""))
    return -(int(m.group(1)) if m else 0)

grouped_members["exdirectores"].sort(key=_period_key)

# Limpiar llaves internas de ordenamiento
for gid in grouped_members:
    for item in grouped_members[gid]:
        item.pop("_rank", None)
        item.pop("_alpha", None)

nosotros_groups = [
    {
        "id": gid,
        "label": label,
        "description": desc,
        "members": grouped_members[gid],
    }
    for gid, label, desc in group_defs
]

alliances_list = [
    {"name": "CIDICER · Sede de Occidente UCR", "url": "https://cidicer.so.ucr.ac.cr/", "logo": local_media("uploads/2022/10/CIDICER.png")},
    {"name": "CIMAR · UCR", "url": "https://vinv.ucr.ac.cr/es/unidades/centro-de-investigacion-en-ciencias-del-mar-y-limnologia-cimar", "logo": local_media("uploads/2022/10/CIMAR.png")},
    {"name": "Consejo de la Persona Joven (CPJ)", "url": "https://cpj.go.cr/", "logo": local_media("uploads/2022/10/CPJ.png")},
    {"name": "MEIC Costa Rica", "url": "https://www.meic.go.cr/", "logo": local_media("uploads/2022/10/MEIC.png")},
    {"name": "MINAE Costa Rica", "url": "https://minae.go.cr/", "logo": local_media("uploads/2022/10/MINAE.png")},
    {"name": "Ministerio de Salud", "url": "https://www.ministeriodesalud.go.cr/", "logo": local_media("uploads/2022/10/MINISTERIO-DE-SALUD.png")},
    {"name": "OMiPYMEs · UNED", "url": "https://omipymes.uned.ac.cr/", "logo": local_media("uploads/2022/10/OMiPYME.png")},
    {"name": "PNUD Costa Rica", "url": "https://www.undp.org/es", "logo": local_media("uploads/2022/10/PNUD.png")},
    {"name": "Recinto de Guápiles · UCR", "url": "http://guapiles.ucr.ac.cr/", "logo": local_media("uploads/2022/10/RGu.png")},
    {"name": "Universidad de Costa Rica", "url": "https://www.ucr.ac.cr/", "logo": local_media("uploads/2024/10/firma-ucr-300x155-1.png")},
    {"name": "Sede de Occidente · UCR", "url": "https://www.so.ucr.ac.cr/es", "logo": local_media("uploads/2022/10/SO.png")},
    {"name": "Sistema de Estudios de Posgrado (SEP)", "url": "https://www.sep.ucr.ac.cr/", "logo": local_media("uploads/2024/10/POSGRADOS-300x131-1.jpeg")},
    {"name": "Sede del Sur · UCR", "url": "https://sededelsur.ucr.ac.cr/", "logo": local_media("uploads/2022/10/SSUR.png")},
    {"name": "Vicerrectoría de Investigación · UCR", "url": "https://vinv.ucr.ac.cr/", "logo": local_media("uploads/2024/10/logo-VRI-300x251-1.png")},
    {"name": "York University", "url": "https://www.yorku.ca/", "logo": local_media("uploads/2022/10/YORKU.png")},
    {"name": "Vicerrectoría de Acción Social · UCR", "url": "https://accionsocial.ucr.ac.cr/", "logo": local_media("uploads/2024/10/vas-ucr.png")},
]

nosotros_data = {
    "identity": {
        "founded": 1997,
        "centerUpgrade": "Acuerdo del Consejo Universitario del 16 de diciembre de 2021 (comunicado por Rectoría el 11 de enero de 2022) y Reglamento R-35-2024 (Alcance 18-2024).",
        "history": [
            "El Observatorio del Desarrollo (OdD) se creó en 1997 bajo la dirección del Dr. Edgar Gutiérrez Espeleta como unidad de apoyo a la investigación de la Universidad de Costa Rica, orientada a brindar acceso oportuno a información para la toma de decisiones nacionales.",
            "El 16 de diciembre de 2021 el Consejo Universitario aprobó su transformación en Centro de Investigación Observatorio del Desarrollo (CIOdD), consolidando más de un cuarto de siglo de evolución desde estudios económicos específicos hacia el desarrollo sostenible y el desarrollo integral.",
            "Hoy el CIOdD articula investigación multi, inter y transdisciplinaria, acción social, observatorios especializados e inteligencia artificial ética al servicio de Costa Rica y Centroamérica."
        ],
        "mission": "Contribuir a la creación, gestión y transmisión de conocimiento innovador multi, inter y transdisciplinario, por medio de índices y métricas para la definición y orientación de políticas, con el fin de incidir en el bienestar y desarrollo integral del país.",
        "vision": "Ser referentes en el desarrollo y uso de índices y métricas, que permitan orientar la toma de decisiones en políticas para el bienestar nacional.",
        "objectives": [
            "Desarrollar nuevas y novedosas metodologías para la gestión de información que promuevan una visión holística del desarrollo costarricense.",
            "Apoyar mecanismos ágiles y eficaces de difusión de información (preferiblemente georreferenciada) para especialistas y público en general.",
            "Articular proyectos y actividades de investigación y acción social orientados al uso de evidencia en el sector público y la sociedad civil.",
            "Difundir y democratizar el conocimiento producido desde la investigación, la acción social y la docencia como bien común.",
            "Generar productos y recursos digitales para el fortalecimiento de la gestión de información institucional.",
            "Promover convenios de cooperación internos en la UCR y con instituciones nacionales e internacionales.",
            "Ejecutar proyectos de investigación y acción social a escala nacional, regional y municipal en temas emergentes del desarrollo integral."
        ],
        "organigramaDesktop": local_media("uploads/2022/08/Organigrama-Desktop.svg"),
        "organigramaMobile": local_media("uploads/2022/10/organigrama-mobile.svg"),
        "reglamentoUrl": "https://www.cu.ucr.ac.cr/gacetas/2024/a18-2024.pdf",
        "modalities": {
            "investigacion": {
                "title": "Investigación (Vicerrectoría de Investigación)",
                "intro": "Un proyecto de investigación corresponde a una propuesta de solución técnica, metodológica y estratégicamente guiada de un problema teóricamente formulado, conduciendo a productos reconocidos por la comunidad científica y útiles para la política pública.",
                "items": [
                    {"name": "Proyectos de investigación (Básica y Aplicada)", "desc": "Planificación, ejecución, obtención de datos, difusión de resultados y rendición de cuentas académica."},
                    {"name": "Actividades de apoyo a la investigación", "desc": "Procesos académicos de capacitación, educación continua, congresos, seminarios y gestión del conocimiento."},
                    {"name": "Vínculo externo remunerado", "desc": "Actividad académica con el sector público o privado mediante acuerdos formales (Ley N.° 7169) para generar bienes y servicios de investigación."}
                ]
            },
            "accionSocial": {
                "title": "Acción Social (Vicerrectoría de Acción Social)",
                "intro": "Actividad sustantiva que integra y realimenta permanentemente a la Universidad con la comunidad nacional e internacional para contribuir al mejoramiento de la calidad de vida en el país.",
                "items": [
                    {"name": "Extensión Docente (ED)", "desc": "Actividades docentes extracurriculares de difusión, actualización y complementación dirigidas a distintos sectores sociales."},
                    {"name": "Extensión Cultural (EC)", "desc": "Iniciativas de difusión cultural, audiovisual y artística que acercan el conocimiento a la sociedad."},
                    {"name": "Trabajo Comunal Universitario (TCU)", "desc": "Procesos formativos comunitarios interdisciplinarios con participación estudiantil UCR en territorios y ODS 2030."}
                ]
            }
        },
    },
    "values": [
        {"code": v["codigo"], "title": v["titulo"], "description": v["descripcion"]}
        for v in equipo_idx["valores"]
    ],
    "groups": nosotros_groups,
    "alliances": alliances_list,
    "internships": {
        "graphic": local_media("uploads/2022/09/Pasantia-UCR.svg"),
        "links": [
            {"label": "Requisitos pasantías UCR (OAICE)", "url": "https://oaice.ucr.ac.cr/es/movilidad-estudiantil/pasant%C3%ADas-en-la-ucr-2.html"},
            {"label": "Estudiantes UCR al extranjero", "url": "https://oaice.ucr.ac.cr/es/movilidad-estudiantil/informacion-para-estudiantes-de-la-universidad-de-costa-rica-msuperior.html"},
            {"label": "Estudiantes internacionales", "url": "https://oaice.ucr.ac.cr/es/movilidad-estudiantil/estudiantes-internacionales.html"},
        ],
    },
}

# 6.2 Biblioteca local de los 32 PDFs institucionales
def classify_pdf(fn: str) -> tuple[str, str, list[str]]:
    low = fn.lower()
    if "oben" in low or "envejecimiento" in low or "pam" in low or "edadismo" in low:
        return ("Observatorio del Envejecimiento", "salud-envejecimiento", ["C7018"])
    if "respiratorias" in low or "covid" in low or "mascarilla" in low:
        return ("Salud Pública y Epidemiología", "salud-envejecimiento", ["C6723"])
    if "prosic" in low or "memoria-completa" in low:
        return ("PROSIC · Sociedad de la Información", "ia-datos", ["C6779"])
    if "encuesta" in low or "sondeo" in low:
        return ("Opinión Pública y Coyuntura", "juventudes-gobernanza", ["C6319", "C6120"])
    if "ucrea" in low:
        return ("Convocatorias UCREA", "ia-datos", [])
    return ("Desarrollo Cantonal y Política Pública", "territorio-ambiente", ["C5257", "C6319"])

pretty_pdf_names = {
    "Policy_Brief_Respiratorias_Costa_Rica_2019_2026_CIOdD_v2.pdf": "Policy Brief: Enfermedades Respiratorias Agudas en Costa Rica (2019–2026)",
    "PRIMER-INFORME-ObEn.pdf": "Observatorio del Envejecimiento · I Informe",
    "SEGUNDO-INFORME-ObEn.pdf": "Observatorio del Envejecimiento · II Informe (Edición compilada)",
    "TERCER-INFORME-ObEn.pdf": "Observatorio del Envejecimiento · III Informe (Edición compilada)",
    "CUARTO-INFORME-ObEn.pdf": "Observatorio del Envejecimiento · IV Informe (Edición compilada)",
    "QUINTO-INFORME-ObEn.pdf": "Observatorio del Envejecimiento · V Informe",
    "VI-Informe-INSAN-PAM.pdf": "VI Informe ObEn: Inseguridad Alimentaria y Nutricional en PAM (2026)",
    "SETIMO-INFORME-ObEn.pdf": "Observatorio del Envejecimiento · VII Informe",
    "ANEXO-2-VII-INFORME-ObEn.pdf": "Anexo 2 · VII Informe Observatorio del Envejecimiento",
    "Edadismo.pdf": "Edadismo en Costa Rica: evidencia desde un sondeo de opinión",
    "Informe-Prosic-Hacia-la-SIC-2025.pdf": "Informe PROSIC: Hacia la Sociedad de la Información y el Conocimiento 2025",
    "Informe-de-Gestion-Prosic-2024.pdf": "Informe de Gestión PROSIC 2024",
    "Informe-de-gestion-final-Prosic-2005-2025.pdf": "Informe de Gestión Final PROSIC (2005–2025)",
    "Memoria-completa_version-final.pdf": "Memoria Completa PROSIC · Versión Final (2026)",
    "A-Farewell-to-Arms-The-Peace-Dividend-of-Costa-Rica-s-Army-Abolition.pdf": "A Farewell to Arms: The Peace Dividend of Costa Rica's Army Abolition (2025)",
    "libro.pdf": "Libro: Formulación de Política Pública Basada en Evidencia para Centroamérica (2024)",
    "Indice-de-Desarrollo-Humano-Cantonal-y-su-Ajustes-por-el-PIB-Ajuste-datos-al-2023.pdf": "Índice de Desarrollo Humano Cantonal y Ajustes por PIB (Datos al 2023)",
    "Reporte-Epidemiologico-No03-2023-CIOdDUCR-3-anos-del-Covid-19-en-CR-1.pdf": "Reporte Epidemiológico N.° 03: 3 años del COVID-19 en Costa Rica (2023)",
    "Informe-para-15-Junio-2023-Situacion-PAM.pdf": "Informe Situación de la Persona Adulta Mayor (15 junio 2023)",
    "Andragogia.pdf": "Andragogía y formación en población adulta mayor (2025)",
}

documents_library = []
for f in cat_idx["pdfs"]:
    fn = f["filename"]
    local_path = local_media(f["relative_path"])
    if not local_path:
        continue
    collection, cluster_id, proj_codes = classify_pdf(fn)
    m_yr = re.search(r"(202\d)", f["relative_path"])
    year = int(m_yr.group(1)) if m_yr else 2024
    title = pretty_pdf_names.get(fn, clean_pdf_title(fn))
    if "Sondeo-de-opin" in fn:
        title = "Sondeo de opinión: percepciones políticas e intención de voto Elecciones 2026 (Set 2025)"
    documents_library.append({
        "id": Path(local_path).stem,
        "title": title,
        "filename": Path(local_path).name,
        "collection": collection,
        "cluster": cluster_id,
        "year": year,
        "sizeKb": f["size_kb"],
        "localUrl": local_path,
        "projectCodes": proj_codes,
        "usedBy": f.get("used_by", []),
    })
documents_library.sort(key=lambda x: (-x["year"], x["collection"], x["title"]))

# 6.3 Blog migrado (22 entradas publicadas + 7 destacados del carrusel)
def infer_blog_axis(post: dict) -> str:
    cats = [c for c in post.get("categories", []) if c and c != "Uncategorized"]
    title_low = post.get("title", "").lower()
    if any(k in title_low for k in ("inteligencia artificial", "ethical", "toolkit", "ia ", "ia:", "café digital", "gobernanza")):
        return "Inteligencia Artificial"
    if "sociedad de la información" in title_low or "prosic" in title_low:
        return "Sociedad de la Información"
    if "envejecimiento" in title_low or "adulta mayor" in title_low:
        return "Observatorio del Envejecimiento"
    if "sondeo" in title_low or "elecciones" in title_low:
        return "Opinión Pública y Democracia"
    if cats:
        return cats[0]
    return "Bienestar integral y calidad de vida"

blog_posts = []
for p in news_idx["posts"]:
    if p.get("status") != "publish":
        continue
    fi = p.get("featured_image") or {}
    local_img = local_media(fi.get("relative_path", ""))
    docs = []
    for lp in p.get("linked_pdfs", []):
        lpath = local_media(lp.get("relative_path", ""))
        if lpath:
            docs.append({
                "label": lp.get("label") or pretty_pdf_names.get(Path(lp["relative_path"]).name, clean_pdf_title(lp["relative_path"])),
                "url": lpath,
            })
    # Enlaces externos útiles (excluye PDFs ya locales y autorreferencias al dominio antiguo)
    ext_links = [
        {"label": lk.get("label") or lk.get("url"), "url": lk["url"]}
        for lk in p.get("links", [])
        if lk.get("url", "").startswith("http")
        and "/wp-content/uploads/" not in lk.get("url", "")
        and "ciodd.ucr.ac.cr" not in lk.get("url", "").lower()
    ]
    paragraphs = [ln.strip() for ln in (p.get("content_text") or "").splitlines() if ln.strip()]
    axis = infer_blog_axis(p)
    blog_posts.append({
        "id": p["id"],
        "title": p["title"],
        "slug": p["slug"],
        "date": p["date"],
        "year": int(p["date"][:4]) if p["date"][:4].isdigit() else 2025,
        "axis": axis,
        "originalCategories": p.get("categories", []),
        "tags": p.get("tags", []),
        "author": p.get("acf_autor") or "CIOdD · UCR",
        "researcher": p.get("acf_investigador") or "",
        "quote": p.get("acf_cita_investigador") or "",
        "image": local_img,
        "excerpt": p.get("excerpt") or (paragraphs[0][:240] if paragraphs else ""),
        "paragraphs": paragraphs,
        "documents": docs,
        "externalLinks": ext_links,
    })

blog_highlights = []
for sl in news_idx["slider_highlights"]:
    att = sl.get("archivo_adjunto") or {}
    im = sl.get("imagen") or {}
    local_pdf = local_media(att.get("relative_path", ""))
    ext = sl.get("archivo_externo") or ""
    if not ext and sl.get("links_en_texto"):
        ext = sl["links_en_texto"][0].get("url", "")
    blog_highlights.append({
        "id": sl["id"],
        "title": sl["title"],
        "date": sl["date"],
        "summary": sl.get("informacion") or "",
        "localPdf": local_pdf,
        "externalUrl": ext,
        "image": local_media(im.get("relative_path", "")),
    })

blog_axes = sorted({p["axis"] for p in blog_posts})

# 6.4 Catálogo unificado interactivo de Proyectos con sus Documentos (Activos 2024–2027 + Migrados WP deduplicados)
eje_to_cluster = {
    "Inteligencia Artificial": "ia-datos",
    "Bienestar integral y calidad de vida": "salud-envejecimiento",
    "Sostenibilidad y salud ambiental": "territorio-ambiente",
    "Desarrollo rural integral": "territorio-ambiente",
    "Ciudades sostenibles y vivibles": "territorio-ambiente",
    "Economías emergentes": "economia-movilidad",
}

kerwa_by_code = {}
for k in kerwa:
    c = (k.get("projectCode") or "").strip().upper()
    if c:
        kerwa_by_code.setdefault(c, []).append({"label": f"Kérwá ({k.get('year') or 's.f.'}): {k['title'][:64]}", "url": k["handle"], "kind": "kerwa"})

docs_by_code = {}
for d in documents_library:
    for pc in d.get("projectCodes", []):
        docs_by_code.setdefault(pc.upper(), []).append({"label": d["title"], "url": d["localUrl"], "sizeKb": d["sizeKb"], "kind": "pdf"})

projects_catalog = []
seen_catalog_codes = set()

# Primero: los 21 proyectos activos/recientes 2024–2027 con sus documentos locales + Kérwá
for p in active_projects:
    c_up = p["code"].upper()
    seen_catalog_codes.add(c_up)
    proj_docs = []
    seen_u = set()
    for l in p.get("links", []):
        u = l.get("url", "")
        if u and u.endswith(".pdf") and u not in seen_u:
            seen_u.add(u)
            proj_docs.append({"label": l["label"], "url": u, "kind": "pdf"})
    for d in docs_by_code.get(c_up, []):
        if d["url"] not in seen_u:
            seen_u.add(d["url"])
            proj_docs.append(d)
    for k in kerwa_by_code.get(c_up, []):
        if k["url"] not in seen_u:
            seen_u.add(k["url"])
            proj_docs.append(k)
    for l in p.get("links", []):
        u = l.get("url", "")
        if u and not u.endswith(".pdf") and not u.startswith("#") and u not in seen_u:
            seen_u.add(u)
            proj_docs.append({"label": l["label"], "url": u, "kind": "web"})
        elif l.get("blogId"):
            proj_docs.append({"label": l["label"], "blogId": l["blogId"], "kind": "blog"})

    projects_catalog.append({
        "id": f"v2-{p['code']}",
        "code": p["code"],
        "title": p["title"],
        "summary": p["plainSummary"],
        "period": p["period"],
        "year": p["year"],
        "status": "Vigente" if p["status"] == "Activo" else "Reciente",
        "modality": p["modality"],
        "cluster": p["cluster"],
        "source": "Cartera 2024–2027",
        "resultBadge": p["resultBadge"],
        "outputs": p["outputs"],
        "researchers": [],
        "sigproUrl": f"https://vinv.ucr.ac.cr/sigpro/web/projects/{p['code']}" if re.match(r"^[A-Z]\d", p["code"]) else "",
        "documents": proj_docs,
    })

# Segundo: proyectos migrados de SitioOriginal (deduplicados por código/título, con descripciones reales y enlaces SIGPRO)
seen_titles_norm = {re.sub(r"[^a-z0-9]+", "", p["title"].lower())[:60] for p in projects_catalog}
for mp in proj_orig_idx["projects"]:
    if mp.get("status_wp") != "publish":
        continue
    code = (mp.get("code") or "").strip()
    c_up = code.upper()
    t_key = re.sub(r"[^a-z0-9]+", "", mp["title"].lower())[:60]
    if (c_up and c_up in seen_catalog_codes) or t_key in seen_titles_norm:
        continue
    if c_up:
        seen_catalog_codes.add(c_up)
    seen_titles_norm.add(t_key)

    ejes = mp.get("ejes_clasificacion") or []
    cl_id = eje_to_cluster.get(ejes[0], "territorio-ambiente") if ejes else "territorio-ambiente"
    sy = int(mp["start_year"]) if str(mp.get("start_year", "")).isdigit() else 0
    ey = mp.get("end_year") or ""
    period = f"{sy}–{ey}" if sy and ey else (str(sy) if sy else "Histórico")
    mod = "Acción Social" if mp.get("tipo_proyecto") == "p_accion_social" else "Investigación"
    st = "Vigente" if (mp.get("estado_proyecto") or "").upper() == "VIGENTE" else "Histórico"

    proj_docs = []
    seen_u = set()
    for k in kerwa_by_code.get(c_up, []):
        if k["url"] not in seen_u:
            seen_u.add(k["url"])
            proj_docs.append(k)
    sig_url = mp.get("link_externo") or ""
    if sig_url:
        if "programa-observatorio-del-envejecimiento" in sig_url:
            for d in docs_by_code.get("C7018", []):
                proj_docs.append(d)
        elif "ethicalai" in sig_url.lower():
            proj_docs.append({"label": "Sitio Ethical AI UCR", "url": "https://ethicalai.ucr.ac.cr/", "kind": "web"})
        elif "sigpro" in sig_url:
            proj_docs.append({"label": f"Ficha oficial SIGPRO ({code or 'UCR'})", "url": sig_url, "kind": "sigpro"})

    # Asociar PDFs temáticos por palabras clave evidentes
    t_low = mp["title"].lower()
    if "covid-19" in t_low and "espacial" in t_low:
        p_cov = local_media("uploads/2023/03/Reporte-Epidemiologico-No03-2023-CIOdDUCR-3-anos-del-Covid-19-en-CR-1.pdf")
        if p_cov:
            proj_docs.insert(0, {"label": "Reporte Epidemiológico: 3 años del COVID-19 en CR (PDF)", "url": p_cov, "kind": "pdf"})
    if "políticas públicas basadas en evidencia" in t_low or "política pública" in t_low:
        p_lib = local_media("uploads/2024/10/libro.pdf")
        if p_lib:
            proj_docs.insert(0, {"label": "Libro: Formulación de Política Pública Basada en Evidencia (PDF)", "url": p_lib, "kind": "pdf"})

    res_list = [r for r in [mp.get("responsable", "")] + list(mp.get("investigadores", [])) if r]
    # Deduplicar preservando orden
    res_list = list(dict.fromkeys(res_list))

    projects_catalog.append({
        "id": f"orig-{mp['id']}",
        "code": code or f"WP-{mp['id']}",
        "title": mp["title"],
        "summary": mp.get("descripcion") or "Proyecto registrado en el catálogo histórico del sitio oficial del CIOdD-UCR.",
        "period": period,
        "year": sy or 2020,
        "status": st,
        "modality": mod,
        "cluster": cl_id,
        "source": "Catálogo Sitio Original",
        "resultBadge": ejes[0] if ejes else "Archivo CIOdD",
        "outputs": [],
        "researchers": res_list,
        "sigproUrl": sig_url if "sigpro" in sig_url else "",
        "documents": proj_docs,
    })

# 6.4B Enriquecimiento visual uniforme para las 151 fichas de proyectos (gráficos reales, fotos y diagramas SVG)
PROJECT_VISUAL_MAP = {
    "C4522": ("assets/media/blog/Foto-grupal_taller-docente.jpeg", "photo", "Taller docente de implementación del Toolkit IA Ética UCR"),
    "WP-5837": ("assets/media/blog/WhatsApp-Image-2025-08-25-at-3.10.11-PM.jpeg", "photo", "Lanzamiento oficial del proyecto EthicalAI Erasmus+"),
    "ED-3698": ("assets/media/blog/taller-ucr_enero-26.jpeg", "photo", "Taller práctico sobre Inteligencia Artificial en el aula"),
    "C6196": ("assets/media/informes/2026/thumbs/CIOdD_Informe_2621_ILIA_Inteligencia_Artificial_fig1.png", "chart", "Posición y brechas de Costa Rica en gobernanza y datos de IA (ILIA)"),
    "C6779": ("assets/media/informes/2026/thumbs/CIOdD_Informe_2615_Brecha_Digital_fig1.png", "chart", "Resultados de brecha digital y equipamiento TIC en hogares (ENAHO)"),
    "WP-6034": ("assets/media/informes/2026/thumbs/CIOdD_Informe_2625_Sociedad_Conocimiento_fig1.png", "chart", "Indicadores históricos hacia la Sociedad del Conocimiento"),
    "C6744": ("assets/media/informes/2026/thumbs/CIOdD_Informe_2618_Indice_Innovacion_GII_fig1.png", "chart", "Desempeño de Costa Rica en innovación tecnológica (GII)"),
    "C6723": ("assets/media/informes/2026/thumbs/CIOdD_Informe_2602_Enfermedades_Respiratorias_fig1.png", "chart", "Tendencias de enfermedades respiratorias agudas en Costa Rica"),
    "C6319": ("assets/media/informes/2026/thumbs/CIOdD_Boletin_2601_Tendencias_Epidemiologicas_fig1.png", "chart", "Síntesis comparada de señales prioritarias de coyuntura"),
    "C7018": ("assets/media/informes/2026/thumbs/CIOdD_Articulo_2602_Tres_Vejeces_PAM_fig1.png", "chart", "Indicadores de protección y bienestar de personas adultas mayores"),
    "WP-5972": ("assets/media/blog/manos-scaled.png", "photo", "Programa Observatorio del Envejecimiento CIOdD-UCR"),
    "C6125": ("assets/media/informes/2026/thumbs/CIOdD_Informe_2623_Desempeno_Ambiental_EPI_fig1.png", "chart", "Indicadores de sostenibilidad y desempeño ambiental"),
    "C6124": ("assets/media/informes/2026/thumbs/CIOdD_Informe_2605_Biodiversidad_Ambiente_fig1.png", "chart", "Diagnóstico de biodiversidad y gestión ambiental"),
    "C5257": ("assets/media/informes/2026/thumbs/CIOdD_Informe_2614_Perfiles_Cantonales_fig1.png", "chart", "Mapa y perfiles de desarrollo de los 82 cantones de Costa Rica"),
    "C3002": ("assets/media/informes/2026/thumbs/CIOdD_Articulo_2601_IDH_Cantonal_fig1.png", "chart", "Heterogeneidad territorial y desarrollo humano cantonal"),
    "C7029": ("assets/media/informes/2026/thumbs/CIOdD_Informe_2619_Presupuesto_Nacional_fig1.png", "chart", "Evolución del Presupuesto Nacional y reasignaciones fiscales"),
    "C4746": ("assets/media/informes/2026/thumbs/CIOdD_Informe_2612_Movilidad_Segura_fig1.png", "chart", "Indicadores de movilidad segura e infraestructura vial"),
    "C5140": ("assets/media/informes/2026/thumbs/CIOdD_Informe_2601_Congestion_Vial_Waze_fig1.png", "chart", "Evaluación económica de la congestión y costos viales"),
    "C4102": ("assets/media/informes/2026/thumbs/CIOdD_Informe_2606_Parque_Empresarial_fig1.png", "chart", "Estructura del parque empresarial y MiPyMEs en Costa Rica"),
    "C4101": ("assets/media/blog/WhatsApp-Image-2025-09-02-at-07.39.04.jpeg", "photo", "Análisis electoral y participación política en Costa Rica"),
    "C6120": ("assets/media/informes/2026/thumbs/CIOdD_Informe_2626_Empleo_Joven_fig1.png", "chart", "Indicadores generacionales de personas jóvenes en Costa Rica"),
    "C0245-22": ("assets/media/blog/covid-19.png", "chart", "Simulación espacial y análisis cantonal de la pandemia COVID-19"),
    "C2097": ("assets/media/blog/blog-2.png", "chart", "Seguimiento territorial de COVID-19 y desarrollo rural"),
    "B9336": ("assets/media/informes/2026/thumbs/CIOdD_Informe_2611_Evolucion_Agropecuario_fig1.png", "chart", "Evolución de la producción agropecuaria y sostenibilidad rural"),
}

CLUSTER_TO_DIAGRAM = {
    "ia-datos": "network",
    "salud-envejecimiento": "timeseries",
    "territorio-ambiente": "map",
    "juventudes-gobernanza": "bars",
    "economia-movilidad": "flow",
}

blog_image_by_id = {str(b["id"]): b.get("image", "") for b in blog_posts if b.get("image")}

for proj in projects_catalog:
    code = proj.get("code", "")
    vis = PROJECT_VISUAL_MAP.get(code)
    cover_img = ""
    cover_kind = "diagram"
    cover_caption = proj.get("resultBadge") or "Diagrama de resultado e impacto"

    if vis and (V2 / vis[0]).exists():
        cover_img, cover_kind, cover_caption = vis
    else:
        for d_item in proj.get("documents", []):
            bid = str(d_item.get("blogId") or "")
            if bid and blog_image_by_id.get(bid):
                cover_img = blog_image_by_id[bid]
                cover_kind = "photo"
                cover_caption = d_item.get("label") or cover_caption
                break

    proj["coverImage"] = cover_img
    proj["coverKind"] = cover_kind
    proj["coverCaption"] = cover_caption
    proj["diagramType"] = CLUSTER_TO_DIAGRAM.get(proj.get("cluster", ""), "flow")

# 6.5 Datos de contacto reales, WhatsApp y Waze verificados desde SitioOriginal
contact_data = {
    "direccion": {"label": "Dirección", "email": "ciodd@ucr.ac.cr", "phone": "(506) 2511-1488", "telHref": "tel:+50625111488"},
    "administracion": {"label": "Administración", "person": "M.Sc. Johanna Tenorio Quesada", "email": "johanna.tenorio@ucr.ac.cr", "phone": "(506) 2511-4878", "telHref": "tel:+50625114878"},
    "prensa": {"label": "Prensa y Comunicación", "email": "ciodd@ucr.ac.cr", "phone": "(506) 2511-4878", "telHref": "tel:+50625114878"},
    "whatsapp": {"label": "WhatsApp Institucional", "display": "+506 2511-4857", "url": "https://wa.me/50625114857"},
    "location": {
        "short": "San Pedro de Montes de Oca, San José · UCR",
        "address": "Montes de Oca, San Pedro, San José. De la Fuente de la Hispanidad 100 metros al este, 100 metros norte, 100 metros este y 25 metros norte. Universidad de Costa Rica.",
        "wazeUrl": "https://ul.waze.com/ul?place=ChIJMcV1BpjjoI8RCvBGyYgUByw&ll=9.93400710%2C-84.05327710&navigate=yes&utm_campaign=default&utm_source=waze_website&utm_medium=lm_share_location",
        "googleMapsUrl": "https://www.google.com/maps/search/?api=1&query=9.9340071,-84.0532771",
        "coords": {"lat": 9.9340071, "lng": -84.0532771},
    },
}

reports_showcase = build_reports_showcase(documents_library)

data_v2 = {
    "meta": {
        "officialName": "Centro de Investigación Observatorio del Desarrollo de la Universidad de Costa Rica",
        "shortName": "CIOdD · UCR",
        "updated": "11 de diciembre de 2026",
        "cutoff": "11 de diciembre de 2026",
        "activeCount": sum(1 for p in active_projects if p["status"] == "Activo"),
        "recentWindowCount": len(active_projects),
        "resultsCount": sum(1 for p in active_projects if p["hasResult"]),
        "historicalTotal": dash["research"]["projects"],
        "catalogTotal": len(projects_catalog),
        "documentsTotal": len(documents_library),
        "reportsTotal": reports_showcase["totalReports"],
        "latestReportsYear": reports_showcase["latestYear"],
        "latestAiReportsTotal": reports_showcase["latestAiTotal"],
        "blogTotal": len(blog_posts),
        "teamTotal": len(equipo_idx["miembros"]),
        "kerwaTotal": len(kerwa),
        "collaboratorUnitsCount": len(dash["people"].get("collaborator_units", {})),
    },
    "costaRicaMap": {
        "viewBox": f"0 0 {int(VB_W)} {int(VB_H)}",
        "hub": {"x": p_gam[0], "y": p_gam[1]},
        "provinces": costa_rica_provinces
    },
    "clusters": clusters,
    "activeProjects": active_projects,
    "projectsCatalog": projects_catalog,
    "documentsLibrary": documents_library,
    "reportsShowcase": reports_showcase,
    "blog": {
        "axes": blog_axes,
        "highlights": blog_highlights,
        "posts": blog_posts,
    },
    "nosotros": nosotros_data,
    "historicalResearch": dash["research"]["items"],
    "kerwa": kerwa,
    "collabUnits": collab_units,
    "neural": {
        "layers": neural_layers,
        "edges": neural_edges
    },
    "contact": contact_data,
    "socials": [
        {"name": "Facebook", "handle": "CIOdD.UCR", "desc": "Eventos, foros y divulgación", "url": "https://www.facebook.com/CIOdD.UCR", "icon": "facebook"},
        {"name": "Instagram", "handle": "@ciobdesarrollo", "desc": "Datos en 60 segundos e infografías", "url": "https://www.instagram.com/ciobdesarrollo/", "icon": "instagram"},
        {"name": "X", "handle": "@CIOdDUCR", "desc": "Análisis de coyuntura y prensa", "url": "https://www.twitter.com/CIOdDUCR", "icon": "x"},
        {"name": "YouTube", "handle": "CIOdD UCR", "desc": "Talleres de IA y cápsulas de datos", "url": "https://www.youtube.com/channel/UC6Kz7-OMjFg4zwNDehxs2jQ", "icon": "youtube"},
        {"name": "LinkedIn", "handle": "obdesarrollo", "desc": "Redes académicas y política pública", "url": "https://www.linkedin.com/company/obdesarrollo/", "icon": "linkedin"},
        {"name": "WhatsApp", "handle": "2511-4857", "desc": "Atención directa CIOdD", "url": "https://wa.me/50625114857", "icon": "whatsapp"},
        {"name": "Waze", "handle": "Cómo llegar", "desc": "San Pedro, Montes de Oca · UCR", "url": contact_data["location"]["wazeUrl"], "icon": "waze"},
        {"name": "Correo", "handle": "ciodd@ucr.ac.cr", "desc": "Tel. (506) 2511-1488 / 4878", "url": "mailto:ciodd@ucr.ac.cr", "icon": "mail"}
    ]
}

payload = json.dumps(data_v2, ensure_ascii=False, indent=2)
(ASSETS / "data.json").write_text(payload + "\n", encoding="utf-8")
(ASSETS / "data.js").write_text("window.CIODD_V2 = " + payload + ";\n", encoding="utf-8")

logo_src = ROOT / "ciodd-dashboard" / "assets" / "ciodd-ucr-logo.svg"
if logo_src.exists():
    (ASSETS / "ciodd-ucr-logo.svg").write_bytes(logo_src.read_bytes())

print(
    f"Built v2.4 migrated data: {len(costa_rica_provinces)} CR provinces, "
    f"{len(projects_catalog)} catalog projects, {len(documents_library)} local PDFs, "
    f"{reports_showcase['totalReports']} showcase reports ({reports_showcase['latestAiTotal']} AI-{reports_showcase['latestYear']}), "
    f"{len(blog_posts)} blog posts, {len(equipo_idx['miembros'])} team profiles, "
    f"{len(alliances_list)} alliances."
)
