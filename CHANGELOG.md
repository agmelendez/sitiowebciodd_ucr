# Registro de Cambios (`CHANGELOG.md`) — Portal Web CIOdD · UCR

## [2.5.1] — 2026-12-14

### Actualización de equipo investigador
* Incorporada **M.Sc. Emiliana Rivera Meza** (Investigadora · Especialidad: Envejecimiento · `emiliana.rivera@ucr.ac.cr`) con fotografía oficial en la sección **Nosotros → Personas Investigadoras**.

## [2.5.0] — 2026-12-14

### Rediseño Editorial Claro con Header Azul UCR (`CI-C-11-2016`)
* **Encabezado institucional:** barra principal en **Azul 1 UCR (`#204C6F`)** con logotipo blanco, borde inferior celeste (`#41ADE7`) e indicador de página activa en ámbar institucional (`#EBA71C`).
* **Superficies claras y descansadas:** eliminado el fondo azul oscuro del hero de portada y los bloques negros en *Visualizador de proyectos* y *Observatorios*; todo el portal comparte una paleta editorial clara (`#FFFFFF` y papel cálido `#F7F6F2`) con opción de **Modo oscuro** en la barra de accesibilidad.

### Mejoras de claridad, navegación y consistencia
* **Terminología unificada:** eliminadas todas las menciones visibles a *Constelación*, *Explorador SVG* y *Vitrina*, sustituidas por **Explorador de proyectos**, **Visualizador de proyectos** (*Mapa radial*, *Flujo de impacto*, *Línea de tiempo*) y **Explorar informes**.
* **Portada y buscador:** eliminado el enunciado `Vicerrectoría de Investigación · Estrategia 2027 · Datos Abiertos e IA`; renombrado el botón `Procesar con IA →` a **Buscar** con lenguaje transparente; actualizado `Informes destacados 2026` a **Informes 2026** con conteo real unificado (43 informes en 2026).
* **Menú de Temáticas en Informes:** reemplazadas las 6 tarjetas duplicadas por una barra horizontal de menú interactivo con **`Todas las temáticas`** activa por defecto, ícono, contador y resumen contextual al seleccionar un área.
* **Accesibilidad y navegación:** corregidos roles ARIA `role="tab"` / `aria-selected` en conmutadores de vista, limpiadas flechas direccionales en *Observatorios* y preparado el repositorio para despliegue en **GitHub Pages** (`.nojekyll` e inclusión versionada de `assets/media/`).

## [2.4.0] — 2026-12-11

### Vitrina anual de informes acelerados con IA (PDF etiquetados)
* Agregada la pestaña principal **Informes** con navegación cronológica por año (`2026`, `2025`, `2024`, `2023`, `2022`, `Todos`), 6 áreas temáticas, dos vistas conmutables (*Vitrina temática* y *Explorador completo*) y ficha modal interactiva con resumen ejecutivo, galería de gráficos, índice de contenidos y cita APA 7 copiable.
* Agregada la franja **«Informes destacados 2026»** en la portada (dinámica por año para escalar automáticamente a 2027+).
* Convertidos los **41 informes públicos de 2026** a **PDF etiquetado (100%)** mediante `scripts/convert_reports_to_pdf.py`, excluyendo estrictamente documentos confidenciales (`excludedFiles` en `scripts/informes_config.json`).

### Uniformidad visual en la sección de Proyectos
* Rediseñadas las 151 tarjetas de **Proyectos** y el modal `#projectDialog` con portadas `16:9` uniformes con *Informes*: 24 proyectos vigentes/recientes con gráficos y fotografías reales verificadas y 127 proyectos con diagramas vectoriales SVG de resultado (incluyendo silueta territorial de Costa Rica, curvas de serie temporal, flujos IA, barras comparativas y columnas).

### Cumplimiento normativo Centro de Informática (CI-UCR)
* **Accesibilidad (`CI-ACP-L01` · WCAG 2.2 AA):** agregada la Declaración Oficial de Accesibilidad (`#accessibilityDialog`) con contacto RID (**Lic. Bernal Calderón Boza**), mecanismo de retroalimentación y estado de PDFs; corregida la jerarquía estricta `H1–H3` (0 saltos `H4`); tamaño táctil mínimo `≥ 30–32px`.
* **Seguridad (`CI-ADS-L01` V2.0):** eliminados todos los manejadores JavaScript inline (`onclick=0`), añadida política estricta `Content-Security-Policy` en `index.html` y encabezados HTTP seguros en `.htaccess`, más canal de reporte de incidentes (`ci5000@ucr.ac.cr`).
* **Interfaz gráfica (`CI-ACP-E01` / `CI-C-11-2016`):** compactado el menú principal a **6 ítems** (*Inicio, Informes, Proyectos, Observatorios, Blog, Nosotros*), sustituido el color rojo en categorías no-alerta (*Salud Pública* en azul clínico `#006994` con contraste `≥ 5,4:1`), incorporado favicon institucional SVG (`assets/favicon.svg`) y tablas simples con borde `#666666`.
* **Gobernanza, Git, Riesgos y Continuidad (`CI-AID-T02`, `CI-URS-M01`, `CI-URS-D01`, `CI-ACP-F03`):** añadidos `scripts/audit_ci_standards.py` (10/10 controles), `docs/DEPLOY_CI_UCR.md`, `docs/RIESGOS_Y_CONTINUIDAD_CIODD.md`, `docs/Mapa_Sitio_Portal_CIOdD_2026_CI-ACP-F03.odt`, `.gitignore` y repositorio Git local inicializado en rama `main`.
