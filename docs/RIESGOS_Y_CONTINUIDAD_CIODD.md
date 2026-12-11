# Protocolo de Análisis de Riesgos y Continuidad TIC · Portal Web CIOdD-UCR

**Alineado con:**
* `CI-URS-M01` — Metodología de Análisis y Gestión de Riesgos de TIC (V1.0)
* `CI-URS-D01` — Metodología del Proceso de Continuidad de TIC (V2.0)
* `CI-ADS-L01` — Lineamientos Generales para la Gestión de la Seguridad de la Información (V2.0)
* `CI-ACP-L01` — Lineamiento para la Implementación de Accesibilidad Web y Documentos Digitales (V1.0)

**Unidad responsable:** Centro de Investigación Observatorio del Desarrollo (CIOdD) · UCR  
**Versión:** 1.0 · **Fecha:** 11 de diciembre de 2026  

---

## 1. Análisis de Impacto del Negocio (BIA simplificado · `CI-URS-D01 §7.1.1`)

| Atributo | Definición para el Portal CIOdD (`ciodd-web-v2`) |
|---|---|
| **Proceso institucional soportado** | Divulgación pública de resultados de investigación, vitrina anual de informes PDF, catálogo SIGPRO/Kérwá y transparencia activa (Ley N.° 10554). |
| **Naturaleza del sistema** | Portal web informativo **100% estático** (HTML/CSS/JS/JSON/SVG/PDF). No procesa autenticación, pagos ni bases de datos con datos personales o sensibles. |
| **Clasificación de criticidad** | **Media-Baja (Informativo / Divulgación institucional)** — su interrupción temporal no detiene procesos financieros ni matrícula, pero afecta visibilidad pública, acceso ciudadano y prensa. |
| **Objetivo de Tiempo de Recuperación (RTO)** | **≤ 2 horas** hábiles (re-despliegue directo de archivos estáticos desde repositorio Git + respaldo de `assets/media/`). |
| **Objetivo de Punto de Recuperación (RPO)** | **≤ 24 horas** (o último corte publicado en Git + copia de respaldo del repositorio local/institucional). |
| **Dependencias críticas** | Servidor de hospedaje web institucional (CDI), resolución DNS `*.ucr.ac.cr`, certificado TLS institucional y enlaces externos a Kérwá/SIGPRO/Power BI. |

---

## 2. Matriz de Análisis y Gestión de Riesgos (`CI-URS-M01`)

| ID | Riesgo identificado | Dimensión | Prob. | Impacto | Nivel | Controles implementados / mitigación | Responsable |
|---|---|---|---|---|---|---|---|
| **R-01** | Publicación accidental de un informe interno o confidencial (ej. *Crucitas*). | Confidencialidad | Baja | Alto | **Medio** | Lista de exclusión obligatoria `excludedFiles` en `scripts/informes_config.json`; borrado automático de PDFs residuales en `convert_reports_to_pdf.py`; verificación automatizada (`crucitas=0`) en `audit_ci_standards.py`. | Dirección / Investigador responsable |
| **R-02** | Exposición de datos personales o sensibles (Ley N.° 8968 / `CI-ADS-L01 §4.7`). | Confidencialidad | Baja | Alto | **Medio** | Privacidad por diseño: solo correos institucionales `@ucr.ac.cr` y teléfonos oficiales de oficina; validación automatizada (`non_ucr=0`) antes de cada despliegue. | RID / Administración |
| **R-03** | Inyección de código (XSS), *clickjacking* o alteración del lado cliente. | Integridad | Baja | Alto | **Medio** | Portal estático sin backend ni formularios que persistan datos; `0` scripts inline (`onclick=0`); escape sistemático (`esc()`) en renderizado; política CSP estricta y encabezados en `.htaccess`. | RID CIOdD / CI-CDI |
| **R-04** | Caída del servidor web o pérdida de archivos en hospedaje. | Disponibilidad | Baja | Medio | **Bajo** | Código versionado en Git (`CI-AID-T02`) + respaldo periódico fuera del servidor (copia completa `index.html`, `.htaccess`, `assets/` y carpetas fuente `Informes CIOdD <AÑO>/`). Restauración completa en < 30 min. | RID CIOdD / AGS-CI |
| **R-05** | Degradación de accesibilidad WCAG 2.2 AA o publicación de PDFs sin etiquetar (`CI-ACP-L01`). | Cumplimiento | Media | Medio | **Medio** | Ejecución obligatoria de `audit_ci_standards.py` antes de cada publicación (valida 100% PDFs etiquetados del año vigente, jerarquía `H1–H3`, contraste y contacto oficial) + evaluación manual anual. | RID CIOdD |
| **R-06** | Modificación no autorizada (*defacement*) en el servidor de producción. | Integridad | Baja | Alto | **Medio** | Acceso de escritura restringido únicamente al RID y personal autorizado por Dirección (`CI-ADS-L01 §4.5`); comparación de hashes contra repositorio Git y reporte inmediato a `ci5000@ucr.ac.cr`. | RID CIOdD / URS-CI |
| **R-07** | Ruptura de enlaces externos (SIGPRO, Kérwá, Power BI *Territorio Vivo*). | Disponibilidad | Media | Bajo | **Bajo** | Los informes PDF, blog y catálogo de proyectos viven en almacenamiento local autónomo (no dependen de enlaces externos para abrir contenido principal); revisión semestral de URLs externas. | Apoyo editorial / RID |
| **R-08** | Desactualización anual o pérdida de continuidad al cambiar personal. | Continuidad | Media | Medio | **Medio** | Flujo 100% documentado (`README.md`, `DEPLOY_CI_UCR.md`) y automatizado con 3 scripts reproducibles en Python; nombramiento formal de respaldo operativo. | Dirección / Administración |

---

## 3. Protocolo de Recuperación ante Incidentes (`CI-URS-D02`)

Ante caída del sitio, corrupción de archivos o sospecha de alteración no autorizada:

1. **Detección y notificación inmediata (0–15 min):**
   * Reportar al Centro de Informática vía `ci5000@ucr.ac.cr` o extensión **`2511-5000`** (`CI-ADS-L01 §4.6`), copiando a la Dirección del CIOdD (`ciodd@ucr.ac.cr`).
2. **Contención (15–30 min):**
   * Si hay sospecha de alteración no autorizada, solicitar al CDI la suspensión temporal del directorio afectado y preservación de bitácoras de acceso para análisis de URS-CI.
3. **Reconstrucción verificada desde fuentes confiables (30–90 min):**
   * Clonar la última etiqueta aprobada del repositorio Git institucional (`CI-AID-T02`).
   * Restaurar `assets/media/` desde el respaldo verificado más reciente (o regenerar con `migrate_sitio_original.py`, `convert_reports_to_pdf.py` y `build_v2_data.py`).
   * Ejecutar `python3 scripts/audit_ci_standards.py` y confirmar `10/10` controles en `PASS`.
4. **Restauración y verificación post-incidente (90–120 min):**
   * Publicar el paquete validado en el servidor CDI, comprobar encabezados HTTP (`.htaccess` / CSP), accesibilidad, descarga de PDFs y documentar lecciones aprendidas.

---

## 4. Árbol de Llamadas y Escalamiento (`CI-URS-D01 §5`)

| Nivel | Rol | Persona / Unidad | Contacto oficial |
|---|---|---|---|
| **1 · Operación técnica** | Apoyo Informático / RID | Lic. Bernal Calderón Boza | `ciodd@ucr.ac.cr` · `(506) 2511-4878` |
| **2 · Gestión administrativa** | Jefatura Administrativa | M.Sc. Johanna Tenorio Quesada | `johanna.tenorio@ucr.ac.cr` · `(506) 2511-4878` |
| **3 · Autoridad de la unidad** | Dirección CIOdD | M.Sc. Victoria E. Hernández Mora | `ciodd@ucr.ac.cr` · `(506) 2511-1488` |
| **4 · Soporte e incidentes TI** | Centro de Informática (UCR) | Atención de Usuarios / URS | `ci5000@ucr.ac.cr` · `(506) 2511-5000` |

---

## 5. Programa de Respaldos y Pruebas Anuales (`CI-URS-D03` y `CI-ACP-L01 §6.1`)

* **Respaldo de código y datos estructurados:** cada cambio aprobado se registra con *commit* y etiqueta semántica (`v2.x.y`) en Git institucional.
* **Respaldo de archivos binarios (`assets/media/` y carpetas `Informes CIOdD <AÑO>/`):** copia trimestral (y tras cada publicación masiva anual) en almacenamiento institucional independiente del servidor web.
* **Prueba anual de continuidad y accesibilidad (noviembre/diciembre de cada año):**
  1. Simulacro local de restauración limpia desde Git + respaldo de medios y verificación del tiempo total (< 30 min).
  2. Ejecución de `audit_ci_standards.py` + revisión manual por teclado y lector de pantalla (NVDA / VoiceOver), actualizando la fecha de evaluación en `#accessibilityDialog`.
