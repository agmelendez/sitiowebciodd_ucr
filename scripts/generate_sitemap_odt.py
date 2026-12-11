#!/usr/bin/env python3
"""Genera el Mapa de Sitio y Esquema de Información del Portal CIOdD en formato
OpenDocument Text (.odt) conforme a CI-ACP-T01 y CI-ACP-F03 del Centro de Informática UCR.
"""
from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape
import zipfile

V2 = Path(__file__).resolve().parents[1]
OUT_ODT = V2 / "docs" / "Mapa_Sitio_Portal_CIOdD_2026_CI-ACP-F03.odt"

MIMETYPE = "application/vnd.oasis.opendocument.text"

MANIFEST_XML = """<?xml version="1.0" encoding="UTF-8"?>
<manifest:manifest xmlns:manifest="urn:oasis:names:tc:opendocument:xmlns:manifest:1.0" manifest:version="1.2">
  <manifest:file-entry manifest:full-path="/" manifest:version="1.2" manifest:media-type="application/vnd.oasis.opendocument.text"/>
  <manifest:file-entry manifest:full-path="content.xml" manifest:media-type="text/xml"/>
  <manifest:file-entry manifest:full-path="styles.xml" manifest:media-type="text/xml"/>
  <manifest:file-entry manifest:full-path="meta.xml" manifest:media-type="text/xml"/>
</manifest:manifest>
"""

META_XML = """<?xml version="1.0" encoding="UTF-8"?>
<office:document-meta xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0"
  xmlns:dc="http://purl.org/dc/elements/1.1/"
  xmlns:meta="urn:oasis:names:tc:opendocument:xmlns:meta:1.0" office:version="1.2">
  <office:meta>
    <dc:title>Mapa de Sitio y Esquema de Información · Portal Web CIOdD-UCR (CI-ACP-F03)</dc:title>
    <dc:creator>Centro de Investigación Observatorio del Desarrollo (CIOdD-UCR)</dc:creator>
    <dc:subject>Estructura jerárquica de contenidos conforme a CI-ACP-T01 y CI-ACP-F03</dc:subject>
    <dc:language>es-CR</dc:language>
    <meta:creation-date>2026-12-11T11:20:00</meta:creation-date>
  </office:meta>
</office:document-meta>
"""

STYLES_XML = """<?xml version="1.0" encoding="UTF-8"?>
<office:document-styles xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0"
  xmlns:style="urn:oasis:names:tc:opendocument:xmlns:style:1.0"
  xmlns:fo="urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0" office:version="1.2">
  <office:styles>
    <style:style style:name="Standard" style:family="paragraph">
      <style:paragraph-properties fo:margin-bottom="0.14cm" fo:line-height="120%"/>
      <style:text-properties fo:font-family="Arial" fo:font-size="10.5pt" fo:color="#14181f"/>
    </style:style>
    <style:style style:name="TitleDoc" style:family="paragraph" style:parent-style-name="Standard">
      <style:paragraph-properties fo:margin-bottom="0.22cm"/>
      <style:text-properties fo:font-family="Arial" fo:font-size="16pt" fo:font-weight="bold" fo:color="#0c344e"/>
    </style:style>
    <style:style style:name="SubTitleDoc" style:family="paragraph" style:parent-style-name="Standard">
      <style:paragraph-properties fo:margin-bottom="0.35cm"/>
      <style:text-properties fo:font-family="Arial" fo:font-size="10.5pt" fo:color="#4b5563"/>
    </style:style>
    <style:style style:name="Heading1" style:family="paragraph" style:parent-style-name="Standard">
      <style:paragraph-properties fo:margin-top="0.45cm" fo:margin-bottom="0.18cm"/>
      <style:text-properties fo:font-family="Arial" fo:font-size="12.5pt" fo:font-weight="bold" fo:color="#005da4"/>
    </style:style>
    <style:style style:name="Heading2" style:family="paragraph" style:parent-style-name="Standard">
      <style:paragraph-properties fo:margin-top="0.24cm" fo:margin-bottom="0.10cm" fo:margin-left="0.3cm"/>
      <style:text-properties fo:font-family="Arial" fo:font-size="11pt" fo:font-weight="bold" fo:color="#0c344e"/>
    </style:style>
    <style:style style:name="ItemL2" style:family="paragraph" style:parent-style-name="Standard">
      <style:paragraph-properties fo:margin-left="0.85cm" fo:margin-bottom="0.08cm"/>
      <style:text-properties fo:font-family="Arial" fo:font-size="10pt" fo:color="#14181f"/>
    </style:style>
    <style:style style:name="ItemL3" style:family="paragraph" style:parent-style-name="Standard">
      <style:paragraph-properties fo:margin-left="1.45cm" fo:margin-bottom="0.06cm"/>
      <style:text-properties fo:font-family="Arial" fo:font-size="9.5pt" fo:color="#4b5563"/>
    </style:style>
  </office:styles>
</office:document-styles>
"""


def build_content_xml() -> str:
    blocks: list[tuple[str, str]] = [
        ("TitleDoc", "Mapa de Sitio y Esquema de Información — Portal Web CIOdD · UCR"),
        ("SubTitleDoc", "Anexo estructurado conforme a CI-ACP-T01 V2.0 y formulario CI-ACP-F03 del Centro de Informática · Fecha: 11 de diciembre de 2026"),
        ("Heading1", "I. Información General de la Unidad Solicitante (CI-ACP-F03)"),
        ("Standard", "Unidad solicitante: Centro de Investigación Observatorio del Desarrollo (CIOdD), Vicerrectoría de Investigación, Universidad de Costa Rica (Unidad 748)."),
        ("Standard", "Jefatura de la unidad solicitante: M.Sc. Victoria E. Hernández Mora · Correo: ciodd@ucr.ac.cr · Teléfono: (506) 2511-1488."),
        ("Standard", "Jefatura Administrativa: M.Sc. Johanna Tenorio Quesada · Correo: johanna.tenorio@ucr.ac.cr · Teléfono: (506) 2511-4878."),
        ("Standard", "Responsable de Informática Departamental (RID) y Contacto de Accesibilidad (CI-ACP-L01): Lic. Bernal Calderón Boza · Correo: ciodd@ucr.ac.cr · Teléfono: (506) 2511-4878."),
        ("Standard", "Tipo de servicio / modalidad técnica: Rediseño institucional implementado en arquitectura propia 100% estática (HTML5, CSS3, JavaScript nativo, JSON, SVG y PDFs etiquetados), optimizada para Hospedaje Web Institucional en el CDI (CI-AGS-T02) sin dependencia de PHP, WordPress ni bases de datos."),
        ("Standard", "Dominio institucional: ciodd.ucr.ac.cr / odd.ucr.ac.cr (bajo normativa CI-DIR-D15)."),
        ("Standard", "Públicos principales: Comunidad universitaria UCR, personas tomadoras de decisión pública y municipal, prensa nacional, personas investigadoras, estudiantes y ciudadanía general."),

        ("Heading1", "II. Esquema Priorizado de Ítems del Menú Principal (6 secciones · CI-ACP-E01 §2.5.3)"),
        ("Standard", "En orden de prioridad para las personas visitantes, cada uno de los 6 ítems principales incluye al menos tres ítems secundarios:"),

        ("Heading2", "1.- Inicio"),
        ("ItemL2", "1.1.- Buscador inteligente / Copiloto IA de proyectos, informes PDF, blog y Kérwá"),
        ("ItemL2", "1.2.- Mapa Vectorial Interactivo de Costa Rica (7 provincias y 5 ejes activos)"),
        ("ItemL2", "1.3.- Barra de Accesos Rápidos (Informes 2026, Proyectos, Blog, Nosotros, Explorador SVG y Archivo SIGPRO)"),
        ("ItemL2", "1.4.- Vitrina de Portada: Informes Destacados del Año (2026, escalable automáticamente a 2027+)"),

        ("Heading2", "2.- Informes (Vitrina Anual y Temática en PDF Etiquetado)"),
        ("ItemL2", "2.1.- Selector cronológico por año (2026, 2025, 2024, 2023, 2022 y Todos los años)"),
        ("ItemL2", "2.2.- Nota metodológica transparente: Investigación Acelerada con IA (fuentes oficiales y validación UCR)"),
        ("ItemL2", "2.3.- Vitrina por 6 Áreas Temáticas"),
        ("ItemL3", "2.3.1- IA, Sociedad del Conocimiento e Innovación"),
        ("ItemL3", "2.3.2- Educación, Mercado Laboral y Juventudes"),
        ("ItemL3", "2.3.3- Salud Pública, Epidemiología y Envejecimiento"),
        ("ItemL3", "2.3.4- Economía Pública, Presupuesto y Sector Productivo"),
        ("ItemL3", "2.3.5- Territorio, Ambiente y Movilidad"),
        ("ItemL3", "2.3.6- Seguridad Ciudadana y Coyuntura"),
        ("ItemL2", "2.4.- Explorador completo con filtros (búsqueda, tipología documental, solo acelerados con IA)"),
        ("ItemL2", "2.5.- Ficha interactiva de informe (resumen ejecutivo, galería de gráficos, índice, cita APA 7 y descarga PDF)"),

        ("Heading2", "3.- Proyectos (Cartera Activa 2024–2027, Archivo y Biblioteca)"),
        ("ItemL2", "3.1.- Catálogo visual de proyectos (151 proyectos con gráficos/fotografías reales o diagramas SVG de resultado)"),
        ("ItemL3", "3.1.1- Filtros por estado (Vigente, Reciente, Histórico), modalidad (Investigación, Acción Social, Asociado) y eje"),
        ("ItemL3", "3.1.2- Ficha detallada modal con productos verificables, equipo, SIGPRO y Kérwá"),
        ("ItemL2", "3.2.- Biblioteca documental local (32 PDFs institucionales) y enlace a Territorio Vivo (Power BI)"),
        ("ItemL2", "3.3.- Explorador Visual SVG Multivista (Constelación Orbital, Flujo de Impacto Sankey y Línea de Tiempo)"),
        ("ItemL2", "3.4.- Archivo Histórico SIGPRO completo (2001–2027 · 153 registros en tabla simple accesible)"),

        ("Heading2", "4.- Observatorios (Red Neuronal y Datos en 60 segundos)"),
        ("ItemL2", "4.1.- Red Neuronal Interactiva de Observatorios (4 capas: Observatorios, Temas, Proyectos y Salidas)"),
        ("ItemL2", "4.2.- Datos en 60 segundos: Salud Respiratoria (IRAG 2019–2026)"),
        ("ItemL2", "4.3.- Datos en 60 segundos: Cartera Activa 2024–2027"),
        ("ItemL2", "4.4.- Datos en 60 segundos: Red Transdisciplinaria UCR"),

        ("Heading2", "5.- Blog (Actualidad, Estudios y Sala de Prensa)"),
        ("ItemL2", "5.1.- Destacados institucionales (7 publicaciones prioritarias)"),
        ("ItemL2", "5.2.- Archivo de publicaciones (22 notas) con búsqueda y filtro por eje o PDF adjunto"),
        ("ItemL2", "5.3.- Lector modal completo con citas, enlaces oficiales y artículos relacionados"),

        ("Heading2", "6.- Nosotros (Gobernanza, Equipo, Alianzas y Contacto Oficial)"),
        ("ItemL2", "6.1.- Equipo de Dirección, Administración, Apoyo y Personas Investigadoras (32 perfiles)"),
        ("ItemL2", "6.2.- Estructura, Reglamento R-35-2024, Valores Institucionales y Organigrama oficial SVG"),
        ("ItemL2", "6.3.- Alianzas institucionales (16 organizaciones) y Pasantías / Movilidad Académica (OAICE)"),
        ("ItemL2", "6.4.- Contacto oficial, directorio telefónico, WhatsApp institucional, Waze, Google Maps y redes verificadas"),

        ("Heading1", "III. Componentes Transversales de Accesibilidad, Seguridad y Transparencia"),
        ("ItemL2", "T.1.- Cintillo Institucional UCR (#41ADE7) con enlaces a ucr.ac.cr, Vicerrectoría de Investigación, UCR Transparente y Kérwá"),
        ("ItemL2", "T.2.- Barra nativa de controles de accesibilidad sin plugins externos (A−/A/A+, modo claro, alto contraste, pausa de animaciones, subrayado)"),
        ("ItemL2", "T.3.- Declaración Oficial de Accesibilidad (CI-ACP-L01 · WCAG 2.2 AA · contacto RID y mecanismo de retroalimentación)"),
        ("ItemL2", "T.4.- Marco Normativo, Privacidad (Ley N.° 8968) y Reporte de Incidentes de Seguridad (CI-ADS-L01 / ci5000@ucr.ac.cr)"),
        ("ItemL2", "T.5.- Paleta de búsqueda rápida por teclado (Ctrl+K / ⌘K) y navegación íntegra mediante teclado (Tab, Shift+Tab, Enter, Esc)"),
    ]

    body_xml = "\n".join(
        f'      <text:p text:style-name="{style}">{escape(text)}</text:p>'
        for style, text in blocks
    )
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<office:document-content xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0"
  xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0" office:version="1.2">
  <office:body>
    <office:text>
{body_xml}
    </office:text>
  </office:body>
</office:document-content>
"""


def main() -> int:
    OUT_ODT.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(OUT_ODT, "w") as z:
        # El estándar ODF exige que `mimetype` sea la primera entrada sin compresión
        z.writestr("mimetype", MIMETYPE, compress_type=zipfile.ZIP_STORED)
        z.writestr("META-INF/manifest.xml", MANIFEST_XML, compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("meta.xml", META_XML, compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("styles.xml", STYLES_XML, compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("content.xml", build_content_xml(), compress_type=zipfile.ZIP_DEFLATED)
    print(f"Generado: {OUT_ODT} ({OUT_ODT.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
