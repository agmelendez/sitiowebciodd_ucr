# Guía de Despliegue, Versionamiento y Gobernanza CI-UCR (`ciodd-web-v2`)

**Unidad:** Centro de Investigación Observatorio del Desarrollo (CIOdD) · Universidad de Costa Rica  
**Responsable técnico / RID:** Lic. Bernal Calderón Boza  
**Dirección:** M.Sc. Victoria E. Hernández Mora · **Administración:** M.Sc. Johanna Tenorio Quesada  
**Fecha de corte:** 11 de diciembre de 2026  

---

## 1. Estrategia de hospedaje recomendada ante el Centro de Informática

De acuerdo con los estándares revisados del Centro de Informática (CI):

* **`CI-ACP-T01` / `CI-ACP-F03`** regulan el servicio llave-en-mano de diseño/rediseño programado por el CI sobre **CMS Drupal** (sujeto a cupo de 5 solicitudes por semestre y mantenimiento de actualizaciones Drupal/PHP/BD).
* **`ciodd-web-v2`** es un portal **100% estático (HTML5 + CSS3 + JavaScript nativo + JSON/SVG + PDFs etiquetados)**, sin WordPress, sin PHP, sin base de datos y sin dependencias externas de terceros.

**Ruta recomendada:** gestionar el despliegue bajo **Hospedaje Web Institucional (`CI-AGS-T02`)** en el Centro de Datos Institucional (CDI) con respaldo del RID de la unidad, adjuntando este paquete de cumplimiento (`CI-ACP-L01`, `CI-ADS-L01`, `CI-ACP-E01`, `CI-URS-M01`, `CI-URS-D01`) y el mapa de sitio en formato `.odt` (`docs/Mapa_Sitio_Portal_CIOdD_2026_CI-ACP-F03.odt`). Esta arquitectura reduce drásticamente la superficie de ataque y el costo de mantenimiento respecto a un CMS tradicional.

---

## 2. Flujo de actualización local y verificación previa a despliegue

Antes de cada publicación (o al incorporar un nuevo año de informes):

```bash
# 1. Convertir a PDF etiquetado los nuevos informes DOCX públicos (excluye confidenciales)
python3 ciodd-web-v2/scripts/convert_reports_to_pdf.py

# 2. Reconstruir assets/data.json y assets/data.js (SIGPRO, Kérwá, proyectos, blog e informes)
python3 ciodd-web-v2/scripts/build_v2_data.py

# 3. Ejecutar auditoría obligatoria CI-UCR (debe aprobar 10/10 controles)
python3 ciodd-web-v2/scripts/audit_ci_standards.py
```

### Cómo incorporar un nuevo año (ej. 2027)
1. Crear la carpeta `Informes CIOdD 2027/` junto a `Informes CIOdD 2026/` con los `.docx` públicos.
2. Si existe algún documento interno/confidencial, agregar su nombre exacto a `excludedFiles` en `scripts/informes_config.json`.
3. Ejecutar los 3 comandos anteriores: la portada cambiará automáticamente a **«Informes destacados 2027»** y se creará la pestaña anual `2027` en la vitrina.

---

## 3. Control de versiones institucional (`CI-AID-T02`)

El repositorio local en `ciodd-web-v2/` está configurado con `.gitignore` para versionar exclusivamente el **código fuente, scripts, configuración, datos estructurados y documentación** (~2 MB), evitando saturar el repositorio Git del CDI con los binarios pesados de `assets/media/` (~147 MB).

Cuando el CIOdD habilite el repositorio oficial en el servidor Git institucional del CI (`CI-AID-T02`), solo se enlaza el remoto desde `ciodd-web-v2/`:

```bash
git remote add origin <URL_REPOSITORIO_GIT_UCR>
git push -u origin main
```

Los archivos binarios de `assets/media/` (PDFs, fotografías y miniaturas) se respaldan y sincronizan directamente hacia el servidor de hospedaje del CDI junto con el árbol estático:

```bash
# Ejemplo de paquete autocontenido para entrega o despliegue en CDI
tar -czf ciodd-web-v2-release-2026-12-11.tar.gz \
  index.html .htaccess assets/
```

---

## 4. Configuración en servidor Apache / CDI (`.htaccess`)

El archivo `.htaccess` incluido en la raíz de `ciodd-web-v2/` configura:
* Desactivación de listado de directorios (`Options -Indexes`).
* Encabezados de seguridad (`CI-ADS-L01`): `Content-Security-Policy` estricto sin scripts inline, `X-Content-Type-Options: nosniff`, `X-Frame-Options: SAMEORIGIN`, `Referrer-Policy`, `Permissions-Policy` y `Strict-Transport-Security`.
* Reglas comentadas para redirección forzada a HTTPS (activar según la configuración del proxy/certificado TLS del CDI).
* Caché moderada para activos estáticos (`.css`, `.js`, `.svg`, `.png`, `.jpg`, `.pdf`).

---

## 5. Contactos institucionales y soporte

* **Dirección CIOdD:** M.Sc. Victoria E. Hernández Mora · `ciodd@ucr.ac.cr` · `(506) 2511-1488`
* **Administración CIOdD:** M.Sc. Johanna Tenorio Quesada · `johanna.tenorio@ucr.ac.cr` · `(506) 2511-4878`
* **Apoyo Informático / RID (Accesibilidad y TI):** Lic. Bernal Calderón Boza · `ciodd@ucr.ac.cr` · `(506) 2511-4878`
* **Soporte y reporte de incidentes Centro de Informática:** `ci5000@ucr.ac.cr` · `(506) 2511-5000` · `https://ci.ucr.ac.cr`
