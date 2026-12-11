# Portal Web CIOdD · UCR (`ciodd-web-v2`)

Nuevo portal institucional del **Centro de Investigación Observatorio del Desarrollo de la Universidad de Costa Rica (CIOdD)** construido con arquitectura propia, liviana y 100% local/estática (**HTML5 + CSS3 + JavaScript nativo + JSON/SVG locales**), sin WordPress, sin PHP, sin base de datos externa y sin plugins de terceros.

## Cómo trabajar localmente

Desde la carpeta `ciodd-web-v2/`:

```bash
python3 -m http.server 8765 --bind 127.0.0.1
```

Luego abrir **`http://127.0.0.1:8765/`**.

## Estructura del proyecto

- `index.html`: Maquetación semántica y accesible (WCAG 2.2 AA / `CI-ACP-L01`).
- `assets/styles.css`: Sistema de diseño OCI-UCR con controles nativos de accesibilidad (escala de texto, modo claro, alto contraste, reducción de movimiento, subrayado de enlaces).
- `assets/app.js`: Lógica interactiva nativa (Copiloto IA, Mapa Vectorial de Costa Rica, **Informes destacados por año y Vitrina Temática en 6 áreas**, Explorador SVG Constelación/Sankey/Timeline, Catálogo de Proyectos + Biblioteca PDF, Datos en 60s, Red Neuronal, Blog con lector modal, Nosotros/Equipo/Organigrama/Alianzas, Contacto/WhatsApp/Waze y paleta `⌘K`).
- `assets/data.json` y `assets/data.js`: Datos consolidados generados automáticamente.
- `assets/media/`: Activos locales extraídos del respaldo institucional (`equipo/`, `blog/`, `documentos/`, `alianzas/`, `institucional/`) e informes PDF anuales (`informes/<AÑO>/`).
- `scripts/informes_config.json`: Configuración de las 6 temáticas, informes destacados por año y lista de exclusión de documentos confidenciales (`excludedFiles`).
- `scripts/convert_reports_to_pdf.py`: Convierte a PDF todos los informes públicos ubicados en carpetas `Informes CIOdD <AÑO>/` (omitiendo confidenciales).
- `scripts/build_reports_catalog.py`: Extrae metadatos, resúmenes, índices, citas APA 7 y miniaturas de gráficos para la vitrina anual y temática.
- `scripts/migrate_sitio_original.py`: Extrae/actualiza los 97 activos locales desde `SitioOriginal/.../uploads.zip`.
- `scripts/build_v2_data.py`: Reconstruye `assets/data.json` y `assets/data.js` integrando SIGPRO, Kérwá, GeoJSON de Costa Rica, los informes anuales acelerados con IA y los índices de `SitioOriginal/indice/`.
- `scripts/audit_ci_standards.py`: Auditoría automatizada de cumplimiento técnico CI-UCR (`CI-ACP-L01`, `CI-ADS-L01`, `CI-ACP-E01`).
- `scripts/generate_sitemap_odt.py`: Genera el mapa de sitio en formato `.odt` (`CI-ACP-F03`).
- `.htaccess` y `assets/favicon.svg`: Encabezados de seguridad HTTP (`CI-ADS-L01`) y favicon institucional UCR–CIOdD (`CI-ACP-E01`).
- `docs/`: Paquete de cumplimiento CI-UCR (`DEPLOY_CI_UCR.md`, `RIESGOS_Y_CONTINUIDAD_CIODD.md`, `Mapa_Sitio_Portal_CIOdD_2026_CI-ACP-F03.odt`).

## Agregar informes de un nuevo año (ej. 2027)

1. Crear la carpeta `Informes CIOdD 2027/` en la raíz con los archivos `.docx` públicos (o listar cualquier archivo restringido en `scripts/informes_config.json` bajo `excludedFiles`).
2. Ejecutar:

```bash
python3 scripts/convert_reports_to_pdf.py
python3 scripts/build_v2_data.py
python3 scripts/audit_ci_standards.py
```

El portal actualizará automáticamente la pestaña del nuevo año, las 6 temáticas y la franja de portada **"Informes destacados 2027"**.

## Regenerar datos desde cero

```bash
python3 scripts/migrate_sitio_original.py
python3 scripts/convert_reports_to_pdf.py
python3 scripts/build_v2_data.py
python3 scripts/audit_ci_standards.py
```

## Decisiones de alcance vigentes

- **Tecnología propia y local:** no se reutiliza WordPress, Elementor, ACF ni FacetWP; toda la interfaz, búsqueda, filtrado y accesibilidad corre de forma nativa en el navegador.
- **Fuera de alcance:** el antiguo *Módulo de Gestión Interna* y la *Reservación de Sala Multimedia* (`Booked`) quedan excluidos deliberadamente de este portal.
- **Privacidad (Ley N.° 8968):** solo se publican datos institucionales abiertos y contactos oficiales del CIOdD.
