(() => {
  "use strict";

  const DATA = window.CIODD_V2;
  if (!DATA) return;

  const esc = (v) =>
    String(v ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");

  const norm = (v) =>
    String(v ?? "")
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .toLowerCase();

  // Íconos vectoriales oficiales limpios (Facebook, Instagram, X, YouTube, LinkedIn, WhatsApp, Waze, Correo)
  const OFFICIAL_ICONS = {
    facebook: '<svg width="22" height="22" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M14 13.5h2.5l1-4H14v-2c0-1.03 0-2 2-2h1.5V2.14c-.326-.043-1.557-.14-2.857-.14C11.928 2 10 3.657 10 6.7v2.8H7v4h3V22h4v-8.5z"/></svg>',
    youtube: '<svg width="23" height="23" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M23.5 6.19a3.02 3.02 0 0 0-2.12-2.14C19.5 3.5 12 3.5 12 3.5s-7.5 0-9.38.55A3.02 3.02 0 0 0 .5 6.19 31.6 31.6 0 0 0 0 12a31.6 31.6 0 0 0 .5 5.81 3.02 3.02 0 0 0 2.12 2.14c1.88.55 9.38.55 9.38.55s7.5 0 9.38-.55a3.02 3.02 0 0 0 2.12-2.14A31.6 31.6 0 0 0 24 12a31.6 31.6 0 0 0-.5-5.81zM9.6 15.57V8.43L15.82 12 9.6 15.57z"/></svg>',
    instagram: '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2.8" y="2.8" width="18.4" height="18.4" rx="5.2"/><circle cx="12" cy="12" r="4.2"/><circle cx="17.4" cy="6.6" r="1.15" fill="currentColor" stroke="none"/></svg>',
    linkedin: '<svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M5.4 3.5a2.1 2.1 0 1 1 0 4.2 2.1 2.1 0 0 1 0-4.2zM3.6 9h3.6v11.5H3.6V9zm5.8 0h3.4v1.6h.05c.48-.9 1.66-1.85 3.42-1.85 3.66 0 4.33 2.4 4.33 5.53v6.22h-3.6v-5.52c0-1.32-.03-3.01-1.84-3.01-1.84 0-2.12 1.44-2.12 2.91v5.62H9.4V9z"/></svg>',
    x: '<svg width="19" height="19" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231 5.45-6.231zm-1.161 17.52h1.833L7.084 4.126H5.117L17.083 19.77z"/></svg>',
    whatsapp: '<svg width="21" height="21" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12.04 2a9.9 9.9 0 0 0-8.48 15l-1.1 4.02 4.14-1.08A9.92 9.92 0 1 0 12.04 2zm0 18.1a8.18 8.18 0 0 1-4.18-1.15l-.3-.18-2.46.64.66-2.4-.2-.31a8.2 8.2 0 1 1 6.48 3.4zm4.5-6.14c-.25-.12-1.46-.72-1.68-.8-.23-.08-.39-.12-.56.13-.16.25-.64.8-.79.97-.14.16-.29.18-.54.06a6.7 6.7 0 0 1-1.97-1.22 7.4 7.4 0 0 1-1.36-1.7c-.14-.25-.02-.38.11-.5.11-.11.25-.29.37-.43.12-.14.16-.25.25-.41.08-.17.04-.31-.02-.43-.06-.12-.56-1.34-.77-1.84-.2-.49-.41-.42-.56-.43h-.48c-.16 0-.43.06-.66.31-.23.25-.87.85-.87 2.07s.89 2.4 1.01 2.57c.13.16 1.75 2.67 4.24 3.74.59.26 1.05.41 1.41.52.59.19 1.13.16 1.56.1.48-.07 1.46-.6 1.66-1.17.21-.58.21-1.07.15-1.17-.07-.1-.23-.16-.48-.29z"/></svg>',
    waze: '<svg width="21" height="21" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12.9 3C7.9 3 4.3 6.5 4.3 11c0 1.4-.3 2.4-1.3 3-.5.3-.5 1.1.1 1.4 1.2.6 2.5 1.1 3.7 1.4a2.4 2.4 0 0 0 4.6.4h2.8a2.4 2.4 0 0 0 4.6-.8c1.9-1.1 3.2-3.1 3.2-5.5C22 6.4 18 3 12.9 3zM9.2 18.2a1.1 1.1 0 1 1 0-2.2 1.1 1.1 0 0 1 0 2.2zm7.2 0a1.1 1.1 0 1 1 0-2.2 1.1 1.1 0 0 1 0 2.2zM10.4 9.7a1.1 1.1 0 1 1 0 2.2 1.1 1.1 0 0 1 0-2.2zm5.1 0a1.1 1.1 0 1 1 0 2.2 1.1 1.1 0 0 1 0-2.2zm-2.5 5.4c-1.8 0-3.3-.9-3.9-2.2-.1-.3.1-.6.4-.6h7c.3 0 .5.3.4.6-.6 1.3-2.1 2.2-3.9 2.2z"/></svg>',
    mail: '<svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/></svg>'
  };

  /* ------------------------------------------------------------------------
     0. ENRUTADOR DE VISTAS DEDICADAS (UNA SECCIÓN POR PANTALLA)
     ------------------------------------------------------------------------ */
  const VIEW_TITLES = {
    inicio: "Centro de Investigación Observatorio del Desarrollo · Universidad de Costa Rica",
    informes: "Informes por Año y Temática · CIOdD UCR",
    proyectos: "Explorador de Proyectos y Biblioteca Documental · CIOdD UCR",
    observatorios: "Observatorios y Datos en 60 segundos · CIOdD UCR",
    blog: "Blog y Sala de Prensa · CIOdD UCR",
    nosotros: "Nosotros, Equipo, Alianzas y Contacto · CIOdD UCR"
  };

  const HASH_TO_VIEW = {
    "": { view: "inicio" },
    inicio: { view: "inicio" },
    "copiloto-ia": { view: "inicio" },
    "informes-destacados": { view: "inicio" },
    informes: { view: "informes" },
    "informes-anuales": { view: "informes" },
    proyectos: { view: "proyectos" },
    "proyectos-documentos": { view: "proyectos", projTab: "catalog" },
    "biblioteca-pdf": { view: "proyectos", projTab: "documents" },
    "investigacion-viva": { view: "proyectos", projTab: "svg" },
    observatorios: { view: "observatorios", obsTab: "red" },
    "observatorios-hub": { view: "observatorios", obsTab: "red" },
    "red-neuronal": { view: "observatorios", obsTab: "red" },
    "datos-60s": { view: "observatorios", obsTab: "datos" },
    blog: { view: "blog" },
    "blog-ciodd": { view: "blog" },
    nosotros: { view: "nosotros" },
    "nosotros-observatorio": { view: "nosotros" },
    contacto: { view: "nosotros", scrollTo: "comunidad-redes" },
    "comunidad-redes": { view: "nosotros", scrollTo: "comunidad-redes" }
  };

  function navigateToView(rawTarget, opts = {}) {
    const clean = String(rawTarget || "inicio").replace(/^#/, "").trim().toLowerCase();
    const mapped = HASH_TO_VIEW[clean] || { view: "inicio" };
    const viewId = mapped.view;
    const projTab = opts.projTab || mapped.projTab;
    const obsTab = opts.obsTab || mapped.obsTab;

    document.querySelectorAll(".page-view[data-view]").forEach((el) => {
      const match = el.dataset.view === viewId;
      el.classList.toggle("is-active", match);
      el.hidden = !match;
    });

    document.querySelectorAll(".main-nav a[data-nav-view]").forEach((a) => {
      if (a.dataset.navView === viewId) a.setAttribute("aria-current", "page");
      else a.removeAttribute("aria-current");
    });

    if (viewId === "proyectos" && projTab) {
      window._setProjectsViewTab?.(projTab);
    }
    if (viewId === "observatorios" && obsTab) {
      window._setObsTab?.(obsTab);
    }

    document.title = VIEW_TITLES[viewId] || VIEW_TITLES.inicio;

    const canonicalHash = mapped.scrollTo ? `#${clean}` : obsTab === "datos" ? "#datos-60s" : `#${viewId}`;
    if (!opts.skipHash && window.location.hash !== canonicalHash) {
      history.pushState(null, "", canonicalHash);
    }

    if (mapped.scrollTo) {
      requestAnimationFrame(() => {
        const targetEl = document.getElementById(mapped.scrollTo);
        if (targetEl) targetEl.scrollIntoView({ behavior: "smooth", block: "start" });
      });
      return;
    }

    if (!opts.keepScroll) {
      window.scrollTo({ top: 0, behavior: "instant" });
    }
  }

  window._navigateView = navigateToView;

  function initViewRouter() {
    document.addEventListener("click", (e) => {
      const link = e.target.closest("a[href^='#']");
      if (!link) return;
      const rawHash = link.getAttribute("href");
      if (!rawHash || rawHash === "#contenido") return;
      const clean = rawHash.replace(/^#/, "").trim().toLowerCase();
      if (!(clean in HASH_TO_VIEW)) return;

      e.preventDefault();
      const jumpViz = link.dataset.jumpViz;
      const projTab = jumpViz ? "svg" : link.dataset.projTab;
      navigateToView(clean, { projTab });
      if (jumpViz) {
        window._focusVizCluster?.("all", jumpViz);
      }
    });

    window.addEventListener("hashchange", () => {
      navigateToView(window.location.hash, { skipHash: true });
    });

    navigateToView(window.location.hash || "inicio", { skipHash: true });
  }

  /* ------------------------------------------------------------------------
     1. Accesibilidad Nativa (CI-ACP-L01) + Navegación + Atajos ⌘K
     ------------------------------------------------------------------------ */
  function initAccessibilityAndNav() {
    const html = document.documentElement;
    const toggleBtn = document.getElementById("a11yToggle");
    const bar = document.getElementById("a11yBar");

    const state = {
      scale: Number(localStorage.getItem("ciodd_scale") || "1"),
      theme: localStorage.getItem("ciodd_theme_v4") || "default",
      contrast: localStorage.getItem("ciodd_contrast") || "normal",
      motion: localStorage.getItem("ciodd_motion") || "normal",
      links: localStorage.getItem("ciodd_links") || "normal"
    };

    const applyA11y = () => {
      html.style.setProperty("--font-scale", String(state.scale));
      html.dataset.theme = state.theme;
      html.dataset.contrast = state.contrast;
      html.dataset.motion = state.motion;
      html.dataset.links = state.links;

      const setPressed = (id, val) => {
        const el = document.getElementById(id);
        if (el) el.setAttribute("aria-pressed", String(val));
      };
      setPressed("btnDarkMode", state.theme === "dark");
      setPressed("btnHighContrast", state.contrast === "high");
      setPressed("btnReduceMotion", state.motion === "reduced");
      setPressed("btnUnderlineLinks", state.links === "underline");

      localStorage.setItem("ciodd_scale", String(state.scale));
      localStorage.setItem("ciodd_theme_v4", state.theme);
      localStorage.setItem("ciodd_contrast", state.contrast);
      localStorage.setItem("ciodd_motion", state.motion);
      localStorage.setItem("ciodd_links", state.links);
    };

    applyA11y();

    if (toggleBtn && bar) {
      toggleBtn.addEventListener("click", () => {
        const open = !bar.hidden;
        bar.hidden = open;
        toggleBtn.setAttribute("aria-expanded", String(!open));
      });
    }

    document.getElementById("btnFontDec")?.addEventListener("click", () => { state.scale = Math.max(0.9, +(state.scale - 0.1).toFixed(2)); applyA11y(); });
    document.getElementById("btnFontReset")?.addEventListener("click", () => { state.scale = 1; applyA11y(); });
    document.getElementById("btnFontInc")?.addEventListener("click", () => { state.scale = Math.min(1.3, +(state.scale + 0.1).toFixed(2)); applyA11y(); });
    document.getElementById("btnDarkMode")?.addEventListener("click", () => { state.theme = state.theme === "dark" ? "default" : "dark"; applyA11y(); });
    document.getElementById("btnHighContrast")?.addEventListener("click", () => { state.contrast = state.contrast === "high" ? "normal" : "high"; applyA11y(); });
    document.getElementById("btnReduceMotion")?.addEventListener("click", () => { state.motion = state.motion === "reduced" ? "normal" : "reduced"; applyA11y(); });
    document.getElementById("btnUnderlineLinks")?.addEventListener("click", () => { state.links = state.links === "underline" ? "normal" : "underline"; applyA11y(); });

    const menuBtn = document.getElementById("menuToggle");
    const nav = document.getElementById("mainNav");
    if (menuBtn && nav) {
      menuBtn.addEventListener("click", () => {
        const expanded = menuBtn.getAttribute("aria-expanded") === "true";
        menuBtn.setAttribute("aria-expanded", String(!expanded));
        nav.classList.toggle("open", !expanded);
      });
      nav.querySelectorAll("a").forEach((a) => {
        a.addEventListener("click", () => {
          nav.classList.remove("open");
          menuBtn.setAttribute("aria-expanded", "false");
        });
      });
    }

    document.querySelectorAll("dialog.modal").forEach((dlg) => {
      dlg.addEventListener("click", (e) => {
        if (e.target === dlg) dlg.close();
      });
    });

    document.querySelectorAll("[data-close-dialog]").forEach((btn) => {
      btn.addEventListener("click", () => {
        btn.closest("dialog")?.close();
      });
    });

    // Pestañas internas de la vista Observatorios (Red Neuronal / Datos en 60s)
    const obsNeuralPanel = document.getElementById("obsNeuralPanel");
    const obsDatosPanel = document.getElementById("obsDatosPanel");
    const obsTabBtns = document.querySelectorAll("[data-obs-tab]");
    const setObsTab = (tab) => {
      const target = tab === "datos" ? "datos" : "red";
      if (obsNeuralPanel) obsNeuralPanel.hidden = target !== "red";
      if (obsDatosPanel) obsDatosPanel.hidden = target !== "datos";
      obsTabBtns.forEach((b) => b.setAttribute("aria-selected", String(b.dataset.obsTab === target)));
    };
    obsTabBtns.forEach((b) => b.addEventListener("click", () => setObsTab(b.dataset.obsTab)));
    window._setObsTab = setObsTab;

    const cmdDlg = document.getElementById("commandDialog");
    const openCmd = () => {
      if (cmdDlg && typeof cmdDlg.showModal === "function") {
        cmdDlg.showModal();
        document.getElementById("cmdSearchInput")?.focus();
      }
    };
    document.querySelectorAll("[data-open-cmd]").forEach((b) => b.addEventListener("click", openCmd));
    document.addEventListener("keydown", (e) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        openCmd();
      }
    });

    document.querySelectorAll("[data-open-dialog]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const dlg = document.getElementById(btn.dataset.openDialog);
        if (dlg && typeof dlg.showModal === "function") dlg.showModal();
      });
    });
  }

  /* ------------------------------------------------------------------------
     2. Modales de Detalle: Proyecto (Activo o Catálogo Migrado) y Blog
     ------------------------------------------------------------------------ */
  function openBlogModal(postId) {
    const posts = DATA.blog?.posts || [];
    const post = posts.find((p) => String(p.id) === String(postId));
    const dlg = document.getElementById("blogDialog");
    if (!post || !dlg) return;

    const related = posts
      .filter((p) => p.id !== post.id && p.axis === post.axis)
      .slice(0, 3);

    document.getElementById("blogDialogTitle").textContent = post.title;
    document.getElementById("blogDialogBody").innerHTML = `
      <div class="card-meta-row" style="margin-bottom:0.85rem">
        <span class="tag tag-live">${esc(post.axis)}</span>
        <span class="tag">${esc(post.date)}</span>
        ${post.researcher ? `<span class="tag">Investigación: ${esc(post.researcher)}</span>` : ""}
      </div>
      ${post.image ? `<img class="blog-reader-hero" src="${esc(post.image)}" alt="${esc(post.title)}">` : ""}
      ${post.quote ? `<blockquote class="blog-reader-quote">“${esc(post.quote)}”</blockquote>` : ""}
      <div class="blog-reader-body">
        ${(post.paragraphs || []).map((par) => `<p>${esc(par)}</p>`).join("") || `<p>${esc(post.excerpt)}</p>`}
      </div>
      ${
        (post.documents || []).length
          ? `<div style="margin:1.1rem 0; padding:0.95rem 1.05rem; background:#f8fafc; border:1px solid var(--border-light); border-radius:8px">
              <h3 style="margin:0 0 0.6rem; font-size:0.95rem; color:var(--ucr-marino)">📄 Documentos PDF descargables (${post.documents.length})</h3>
              <div style="display:flex; flex-wrap:wrap; gap:0.5rem">
                ${post.documents
                  .map((d) => `<a class="btn btn-azul btn-sm" href="${esc(d.url)}" target="_blank" rel="noopener noreferrer">📄 ${esc(d.label)} ↗</a>`)
                  .join("")}
              </div>
            </div>`
          : ""
      }
      ${
        (post.externalLinks || []).length
          ? `<div style="display:flex; flex-wrap:wrap; gap:0.45rem; margin-bottom:1rem">
              ${post.externalLinks
                .slice(0, 6)
                .map((l) => `<a class="doc-chip" href="${esc(l.url)}" target="_blank" rel="noopener noreferrer">${esc(l.label.slice(0, 48))} ↗</a>`)
                .join("")}
            </div>`
          : ""
      }
      ${
        related.length
          ? `<div style="margin-top:1.15rem; padding-top:0.95rem; border-top:1px solid var(--border-light)">
              <h3 style="margin:0 0 0.55rem; font-size:0.9rem; color:var(--ink-muted)">Otras publicaciones en ${esc(post.axis)}</h3>
              <div style="display:grid; gap:0.45rem">
                ${related
                  .map((r) => `<button type="button" class="quick-item" data-open-blog-rel="${esc(r.id)}"><strong>${esc(r.title)}</strong><span>${esc(r.date)} →</span></button>`)
                  .join("")}
              </div>
            </div>`
          : ""
      }
    `;

    document.getElementById("blogDialogBody").querySelectorAll("[data-open-blog-rel]").forEach((b) => {
      b.addEventListener("click", () => openBlogModal(b.dataset.openBlogRel));
    });
    if (!dlg.open) dlg.showModal();
  }

  const CLUSTER_STYLE = {
    "ia-datos": { accent: "#005da4", soft: "#e8f4fc", icon: "✦", label: "IA y Datos" },
    "salud-envejecimiento": { accent: "#006994", soft: "#e6f4fa", icon: "✚", label: "Salud y Coyuntura" },
    "territorio-ambiente": { accent: "#166534", soft: "#ecfdf3", icon: "⬡", label: "Territorio 2050" },
    "juventudes-gobernanza": { accent: "#0f6b63", soft: "#e6f5f3", icon: "◈", label: "Juventudes y Local" },
    "economia-movilidad": { accent: "#9a4708", soft: "#fef6e7", icon: "▣", label: "Economía y Movilidad" }
  };

  function hashSeed(str) {
    let h = 2166136261;
    const s = String(str || "ciodd");
    for (let i = 0; i < s.length; i++) {
      h ^= s.charCodeAt(i);
      h = Math.imul(h, 16777619);
    }
    return Math.abs(h);
  }

  function renderProjectDiagramSvg(proj, style) {
    const seed = hashSeed(`${proj.code || ""}-${proj.title || ""}`);
    const accent = style.accent;
    const soft = style.soft;
    const dtype = proj.diagramType || "flow";
    const docsN = (proj.documents || []).length;
    const outsN = (proj.outputs || []).length;
    const badgeRaw = proj.resultBadge || style.label;
    const badgeShort = badgeRaw.length > 46 ? badgeRaw.slice(0, 45).trim() + "…" : badgeRaw;
    const code = proj.code || "CIOdD";
    const metaRight = outsN
      ? `${outsN} ${outsN === 1 ? "hallazgo" : "hallazgos"} · ${docsN} ${docsN === 1 ? "recurso" : "recursos"}`
      : docsN
      ? `${docsN} ${docsN === 1 ? "documento" : "documentos"}`
      : `${proj.modality || "Investigación"}`;

    let bodySvg = "";

    if (dtype === "map" && DATA.costaRicaMap?.provinces?.length) {
      const provs = DATA.costaRicaMap.provinces;
      const hiIdx = seed % provs.length;
      const hiIdx2 = (seed + 2) % provs.length;
      const b1 = 56 + (seed % 34);
      const b2 = 44 + ((seed >> 3) % 42);
      const b3 = 62 + ((seed >> 6) % 28);
      bodySvg = `
        <g transform="translate(22, 34) scale(0.36)">
          ${provs
            .map((pr, idx) => {
              const fill = idx === hiIdx ? accent : idx === hiIdx2 ? "#41ade7" : "#d8e6f0";
              return `<path d="${pr.d}" fill="${fill}" stroke="#ffffff" stroke-width="2.2"/>`;
            })
            .join("")}
        </g>
        <g transform="translate(205, 50)">
          <text x="0" y="10" fill="#64748b" font-size="9" font-weight="700" letter-spacing="0.4">COBERTURA TERRITORIAL · CR</text>
          <text x="0" y="34" fill="#334155" font-size="9.5" font-weight="700">Dimensión cantonal</text>
          <rect x="0" y="40" width="165" height="9" rx="4.5" fill="#e6edf3"/>
          <rect x="0" y="40" width="${Math.round(b1 * 1.65)}" height="9" rx="4.5" fill="${accent}"/>
          <text x="0" y="68" fill="#334155" font-size="9.5" font-weight="700">Indicadores abiertos</text>
          <rect x="0" y="74" width="165" height="9" rx="4.5" fill="#e6edf3"/>
          <rect x="0" y="74" width="${Math.round(b2 * 1.65)}" height="9" rx="4.5" fill="#41ade7"/>
          <text x="0" y="102" fill="#334155" font-size="9.5" font-weight="700">Impacto territorial</text>
          <rect x="0" y="108" width="165" height="9" rx="4.5" fill="#e6edf3"/>
          <rect x="0" y="108" width="${Math.round(b3 * 1.65)}" height="9" rx="4.5" fill="#0c344e"/>
        </g>
      `;
    } else if (dtype === "network") {
      const yShift = (seed % 3) * 4 - 4;
      bodySvg = `
        <g stroke="${accent}" stroke-opacity="0.32" stroke-width="2" fill="none">
          <path d="M98,74 C142,74 148,${96 + yShift} 192,${96 + yShift}"/>
          <path d="M98,118 C142,118 148,${96 + yShift} 192,${96 + yShift}"/>
          <path d="M98,154 C142,154 148,${136 - yShift} 192,${136 - yShift}"/>
          <path d="M208,${96 + yShift} C252,${96 + yShift} 258,108 302,108"/>
          <path d="M208,${136 - yShift} C252,${136 - yShift} 258,108 302,108"/>
        </g>
        <g font-size="9" font-weight="700" text-anchor="middle">
          <rect x="34" y="62" width="66" height="24" rx="6" fill="${soft}" stroke="${accent}" stroke-opacity="0.45"/>
          <text x="67" y="77" fill="${accent}">Datos UCR</text>
          <rect x="34" y="106" width="66" height="24" rx="6" fill="${soft}" stroke="${accent}" stroke-opacity="0.45"/>
          <text x="67" y="121" fill="${accent}">Fuentes CR</text>
          <rect x="34" y="142" width="66" height="24" rx="6" fill="#f1f5f9" stroke="#cbd5e1"/>
          <text x="67" y="157" fill="#475569">Estándar</text>
          <circle cx="200" cy="${96 + yShift}" r="18" fill="${accent}"/>
          <text x="200" y="${99 + yShift}" fill="#ffffff" font-size="9.5">IA</text>
          <circle cx="200" cy="${136 - yShift}" r="14" fill="#0c344e"/>
          <text x="200" y="${139 - yShift}" fill="#bceeff" font-size="8">Ética</text>
          <rect x="296" y="88" width="78" height="40" rx="8" fill="#0c344e"/>
          <text x="335" y="105" fill="#7ce4ff" font-size="8">SALIDA</text>
          <text x="335" y="119" fill="#ffffff" font-size="9.5">${esc(code)}</text>
        </g>
      `;
    } else if (dtype === "timeseries") {
      const pts = [];
      for (let i = 0; i < 8; i++) {
        const x = 36 + i * 47;
        const v = 148 - ((seed * (i + 3) + i * 29) % 74) - (i > 4 ? 14 : 0);
        pts.push([x, Math.max(58, Math.min(156, v))]);
      }
      const lineD = "M" + pts.map((p) => `${p[0]},${p[1]}`).join(" L");
      const areaD = `${lineD} L${pts[pts.length - 1][0]},168 L${pts[0][0]},168 Z`;
      const peak = pts.reduce((a, b) => (b[1] < a[1] ? b : a), pts[0]);
      bodySvg = `
        <g stroke="#e2e8f0" stroke-width="1">
          <line x1="30" y1="68" x2="372" y2="68"/>
          <line x1="30" y1="102" x2="372" y2="102"/>
          <line x1="30" y1="136" x2="372" y2="136"/>
          <line x1="30" y1="168" x2="372" y2="168" stroke="#cbd5e1"/>
        </g>
        <path d="${areaD}" fill="${accent}" fill-opacity="0.12"/>
        <path d="${lineD}" fill="none" stroke="${accent}" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round"/>
        ${pts.map((p) => `<circle cx="${p[0]}" cy="${p[1]}" r="3.4" fill="#ffffff" stroke="${accent}" stroke-width="2"/>`).join("")}
        <circle cx="${peak[0]}" cy="${peak[1]}" r="5.5" fill="${accent}"/>
        <rect x="${Math.min(286, Math.max(36, peak[0] - 42))}" y="${Math.max(40, peak[1] - 24)}" width="86" height="17" rx="4" fill="#0c344e"/>
        <text x="${Math.min(329, Math.max(79, peak[0] + 1))}" y="${Math.max(51.5, peak[1] - 12.5)}" text-anchor="middle" fill="#ffffff" font-size="8.5" font-weight="700">Serie ${esc(proj.period || "")}</text>
      `;
    } else if (dtype === "bars") {
      const labels = ["Juventudes", "Gobernanza", "Territorio", "Política pub."];
      bodySvg = `
        <g transform="translate(26, 52)">
          ${labels
            .map((lb, idx) => {
              const y = idx * 29;
              const w = 92 + ((seed + idx * 53) % 148);
              const fill = idx === 0 ? accent : idx === 1 ? "#005da4" : idx === 2 ? "#41ade7" : "#0c344e";
              return `
                <text x="0" y="${y + 13}" fill="#334155" font-size="9.5" font-weight="700">${lb}</text>
                <rect x="84" y="${y + 2}" width="256" height="14" rx="7" fill="#e9eff5"/>
                <rect x="84" y="${y + 2}" width="${w}" height="14" rx="7" fill="${fill}"/>
              `;
            })
            .join("")}
        </g>
      `;
    } else {
      const bars = [];
      for (let i = 0; i < 6; i++) {
        const h = 38 + ((seed + i * 37) % 72);
        bars.push({ x: 46 + i * 54, h, y: 164 - h });
      }
      const trendD = "M" + bars.map((b) => `${b.x + 14},${b.y - 8}`).join(" L");
      bodySvg = `
        <g stroke="#e2e8f0" stroke-width="1">
          <line x1="34" y1="68" x2="370" y2="68"/>
          <line x1="34" y1="100" x2="370" y2="100"/>
          <line x1="34" y1="132" x2="370" y2="132"/>
          <line x1="34" y1="164" x2="370" y2="164" stroke="#cbd5e1"/>
        </g>
        ${bars
          .map((b, idx) => `<rect x="${b.x}" y="${b.y}" width="28" height="${b.h}" rx="4" fill="${idx === bars.length - 1 ? accent : idx % 2 === 0 ? "#41ade7" : "#005da4"}" fill-opacity="${idx === bars.length - 1 ? "0.95" : "0.75"}"/>`)
          .join("")}
        <path d="${trendD}" fill="none" stroke="#0c344e" stroke-width="2" stroke-dasharray="4 3"/>
        ${bars.map((b) => `<circle cx="${b.x + 14}" cy="${b.y - 8}" r="3" fill="#0c344e"/>`).join("")}
      `;
    }

    return `
      <svg class="proj-diagram-svg" viewBox="0 0 400 225" role="img" aria-label="Diagrama visual de resultado del proyecto ${esc(proj.code)}: ${esc(badgeRaw)}">
        <rect width="400" height="225" fill="#ffffff"/>
        <rect width="400" height="5" fill="${accent}"/>
        ${bodySvg}
        <rect x="0" y="182" width="400" height="43" fill="${soft}"/>
        <line x1="0" y1="182" x2="400" y2="182" stroke="${accent}" stroke-opacity="0.22"/>
        <text x="14" y="200" fill="${accent}" font-size="9.5" font-weight="700">${esc(style.icon)} ${esc(badgeShort)}</text>
        <text x="14" y="215" fill="#475569" font-size="8.5" font-weight="600">${esc(code)} · ${esc(metaRight)}</text>
      </svg>
    `;
  }

  function renderProjectVisualHtml(proj, style) {
    if (proj.coverImage) {
      const cls = proj.coverKind === "chart" ? "proj-cover-chart" : "proj-cover-photo";
      return `<img class="${cls}" src="${esc(proj.coverImage)}" alt="${esc(proj.coverCaption || proj.title)}" loading="lazy">`;
    }
    return renderProjectDiagramSvg(proj, style);
  }

  function openProjectModal(codeOrId) {
    const catalog = DATA.projectsCatalog || [];
    const catItem = catalog.find((p) => p.code === codeOrId || p.id === codeOrId);
    const activeItem = DATA.activeProjects.find((p) => p.code === codeOrId);
    const proj = catItem || activeItem;
    const dlg = document.getElementById("projectDialog");
    if (!proj || !dlg) return;

    const cluster = DATA.clusters.find((c) => c.id === proj.cluster);
    const style = CLUSTER_STYLE[proj.cluster] || CLUSTER_STYLE["ia-datos"];
    const summary = proj.summary || proj.plainSummary || "";
    const docs = proj.documents || (proj.links || []).map((l) => ({
      label: l.label,
      url: l.url,
      blogId: l.blogId,
      kind: l.blogId ? "blog" : (l.url || "").endsWith(".pdf") ? "pdf" : "web"
    }));
    const researchers = proj.researchers || [];

    document.getElementById("projectDialogTitle").textContent = `${proj.code} · ${proj.title}`;
    document.getElementById("projectDialogBody").innerHTML = `
      <div class="card-meta-row" style="display:flex; flex-wrap:wrap; gap:0.4rem; margin-bottom:0.65rem">
        <span class="report-tag report-tag-theme" style="--theme-accent:${esc(style.accent)}; --theme-soft:${esc(style.soft)}">${esc(style.icon)} ${esc(cluster ? cluster.name : style.label)}</span>
        <span class="report-tag">${esc(proj.status)} · ${esc(proj.period)}</span>
        <span class="report-tag">${esc(proj.modality)}</span>
      </div>

      <figure class="proj-modal-hero">
        ${renderProjectVisualHtml(proj, style)}
        <figcaption>${esc(proj.coverCaption || proj.resultBadge || "Resultado visual del proyecto CIOdD-UCR")}</figcaption>
      </figure>

      ${proj.resultBadge ? `<div class="report-modal-highlight" style="border-left-color:${esc(style.accent)}"><strong>Resultado / Eje destacado:</strong> ${esc(proj.resultBadge)}</div>` : ""}

      <div class="report-modal-specs">
        <div class="report-spec-box"><span>Código</span><strong>${esc(proj.code)}</strong></div>
        <div class="report-spec-box"><span>Período</span><strong>${esc(proj.period || "—")}</strong></div>
        <div class="report-spec-box"><span>Estado</span><strong>${esc(proj.status)}</strong></div>
        <div class="report-spec-box"><span>Modalidad</span><strong>${esc(proj.modality)}</strong></div>
        <div class="report-spec-box"><span>Recursos</span><strong>${esc(docs.length)} ${docs.length === 1 ? "enlace" : "enlaces"}</strong></div>
      </div>

      <p style="font-size:0.93rem; line-height:1.58; color:var(--ink)">${esc(summary)}</p>
      ${
        researchers.length
          ? `<p style="font-size:0.86rem; color:var(--ink-muted); margin:0 0 0.85rem"><strong>Equipo / Investigadores(as):</strong> ${esc(researchers.join(" · "))}</p>`
          : ""
      }
      ${
        (proj.outputs || []).length
          ? `<h3 style="margin:0.8rem 0 0.45rem; font-size:0.96rem; color:var(--ucr-marino)">Productos y hallazgos verificables</h3>
             <ul style="margin:0 0 1rem; padding-left:1.2rem; font-size:0.9rem">
               ${proj.outputs.map((o) => `<li style="margin-bottom:0.35rem">${esc(o)}</li>`).join("")}
             </ul>`
          : ""
      }
      ${
        docs.length
          ? `<h3 style="margin:0.8rem 0 0.5rem; font-size:0.95rem; color:var(--ucr-marino)">Documentos, informes y enlaces (${docs.length})</h3>
             <div style="display:flex; flex-wrap:wrap; gap:0.5rem; margin-bottom:0.5rem">
               ${docs
                 .map((d) => {
                   if (d.blogId) {
                     return `<button type="button" class="btn btn-azul btn-sm" data-proj-blog="${esc(d.blogId)}">📰 ${esc(d.label)} →</button>`;
                   }
                   const isPdf = d.kind === "pdf" || (d.url || "").endsWith(".pdf");
                   const ext = (d.url || "").startsWith("http") || isPdf;
                   return `<a class="btn ${isPdf ? "btn-azul" : "btn-cyan"} btn-sm" href="${esc(d.url)}"${ext ? ' target="_blank" rel="noopener noreferrer"' : ' data-close-dialog'}>${isPdf ? "📄 " : ""}${esc(d.label)}${ext ? " ↗" : " →"}</a>`;
                 })
                 .join("")}
             </div>`
          : `<p style="font-size:0.82rem; color:var(--ink-muted)">Proyecto registrado en SIGPRO / catálogo CIOdD-UCR. Consulte documentación adicional en <a href="mailto:ciodd@ucr.ac.cr">ciodd@ucr.ac.cr</a>.</p>`
      }
    `;

    document.getElementById("projectDialogBody").querySelectorAll("[data-close-dialog]").forEach((el) => {
      el.addEventListener("click", () => dlg.close());
    });

    document.getElementById("projectDialogBody").querySelectorAll("[data-proj-blog]").forEach((b) => {
      b.addEventListener("click", () => {
        dlg.close();
        openBlogModal(b.dataset.projBlog);
      });
    });
    dlg.showModal();
  }

  /* ------------------------------------------------------------------------
     3. Buscador / Copiloto IA
     ------------------------------------------------------------------------ */
  function initAiCopilot() {
    const form = document.getElementById("aiForm");
    const input = document.getElementById("aiInput");
    const out = document.getElementById("aiResponse");
    if (!form || !input || !out) return;

    const stopWords = new Set(["de", "del", "la", "las", "el", "los", "en", "y", "o", "a", "con", "por", "para", "que", "como", "sobre", "sus", "una", "uno", "unos", "un", "al", "se"]);

    const runQuery = (rawQuery) => {
      const q = norm(rawQuery.trim());
      if (!q) return;

      const tokens = q.split(/\s+/).filter((t) => t.length >= 2 && !stopWords.has(t));
      const scored = DATA.activeProjects
        .map((p) => {
          const cluster = DATA.clusters.find((c) => c.id === p.cluster);
          const hay = norm(`${p.code} ${p.title} ${p.plainSummary} ${p.resultBadge} ${p.outputs.join(" ")} ${cluster ? cluster.name : ""}`);
          let score = 0;
          tokens.forEach((tk) => {
            if (hay.includes(tk)) score += 2;
            if (norm(p.title).includes(tk) || norm(p.code).includes(tk)) score += 3;
          });
          if ((q.includes("ia") || q.includes("inteligencia artificial") || q.includes("etica")) && p.cluster === "ia-datos") score += 4;
          if ((q.includes("salud") || q.includes("respirat") || q.includes("envejec") || q.includes("adult")) && p.cluster === "salud-envejecimiento") score += 4;
          if ((q.includes("canton") || q.includes("ambient") || q.includes("verde") || q.includes("agua") || q.includes("clima")) && p.cluster === "territorio-ambiente") score += 4;
          if ((q.includes("joven") || q.includes("juvent") || q.includes("eleccion") || q.includes("mipyme") || q.includes("municipal")) && p.cluster === "juventudes-gobernanza") score += 4;
          if ((q.includes("fiscal") || q.includes("movilidad") || q.includes("transito") || q.includes("mujer") || q.includes("econom")) && p.cluster === "economia-movilidad") score += 4;
          return { p, score };
        })
        .filter((x) => x.score > 0)
        .sort((a, b) => b.score - a.score);

      const top = scored.length ? scored.slice(0, 3).map((x) => x.p) : DATA.activeProjects.slice(0, 3);
      const matchedBlog = (DATA.blog?.posts || [])
        .filter((b) => tokens.some((tk) => tk.length >= 3 && norm(`${b.title} ${b.axis} ${b.researcher} ${b.excerpt}`).includes(tk)))
        .slice(0, 2);
      const matchedReports = (DATA.reportsShowcase?.reports || [])
        .map((r) => {
          const hay = norm(`${r.code} ${r.title} ${r.subtitle} ${r.themeName} ${r.docType} ${r.highlight} ${(r.keywords || []).join(" ")}`);
          let s = 0;
          tokens.forEach((tk) => {
            if (hay.includes(tk)) s += 2;
            if (norm(r.title).includes(tk)) s += 3;
          });
          if (r.aiAccelerated && s > 0) s += 1;
          return { r, s };
        })
        .filter((x) => x.s > 0)
        .sort((a, b) => b.s - a.s)
        .slice(0, 3)
        .map((x) => x.r);
      const matchedPdfs = (DATA.documentsLibrary || [])
        .filter((d) => tokens.some((tk) => tk.length >= 3 && norm(`${d.title} ${d.collection}`).includes(tk)))
        .slice(0, 2);
      const matchedKerwa = DATA.kerwa
        .filter((k) => tokens.some((tk) => tk.length >= 3 && norm(`${k.title} ${k.authors} ${k.projectCode}`).includes(tk)))
        .slice(0, 2);

      const intro = scored.length || matchedReports.length
        ? `Se encontraron <strong>${matchedReports.length} informes PDF</strong>, <strong>${scored.length} proyectos</strong> y <strong>${matchedBlog.length} publicaciones del blog</strong> relacionados con tu búsqueda:`
        : `No hubo coincidencia exacta para "${esc(rawQuery)}". Te mostramos <strong>3 líneas activas prioritarias</strong> del CIOdD:`;

      out.hidden = false;
      out.innerHTML = `
        <div class="ai-response-head">
          <span>Resultados de búsqueda · Informes ${esc(DATA.meta.latestReportsYear || 2026)}, Proyectos y Blog</span>
          <button type="button" class="link-btn" id="aiClearBtn" style="font-size:0.76rem">Ocultar</button>
        </div>
        <p>${intro}</p>
        <ul>
          ${matchedReports.map((r) => `<li><strong>[${esc(r.year)} · ${esc(r.docType)}] ${esc(r.title)}:</strong> ${esc(r.highlight)}</li>`).join("")}
          ${top.slice(0, matchedReports.length ? 2 : 3).map((p) => `<li><strong>${esc(p.title)} (${esc(p.code)}):</strong> ${esc(p.plainSummary)} <em>Resultado: ${esc(p.resultBadge)}.</em></li>`).join("")}
        </ul>
        <div class="citation-chips">
          ${matchedReports.map((r) => `<button type="button" class="citation-chip" data-open-report="${esc(r.id)}">✦ [${esc(r.year)}] ${esc(r.title.slice(0, 40))}… →</button>`).join("")}
          ${top.map((p) => `<button type="button" class="citation-chip" data-open-proj="${esc(p.code)}">[${esc(p.code)}] Ver ficha →</button>`).join("")}
          ${matchedPdfs.map((d) => `<a class="citation-chip" href="${esc(d.localUrl)}" target="_blank" rel="noopener noreferrer">📄 ${esc(d.title.slice(0, 42))}… ↗</a>`).join("")}
          ${matchedBlog.map((b) => `<button type="button" class="citation-chip" data-open-blog="${esc(b.id)}">📰 ${esc(b.title.slice(0, 38))}… →</button>`).join("")}
          ${matchedKerwa.map((k) => `<a class="citation-chip" href="${esc(k.handle)}" target="_blank" rel="noopener noreferrer">[Kérwá ${esc(k.year || "")}] ${esc(k.title.slice(0, 34))}… ↗</a>`).join("")}
        </div>
      `;

      out.querySelectorAll("[data-open-report]").forEach((b) => {
        b.addEventListener("click", () => openReportModal(b.dataset.openReport));
      });
      out.querySelectorAll("[data-open-proj]").forEach((b) => {
        b.addEventListener("click", () => openProjectModal(b.dataset.openProj));
      });
      out.querySelectorAll("[data-open-blog]").forEach((b) => {
        b.addEventListener("click", () => openBlogModal(b.dataset.openBlog));
      });
      document.getElementById("aiClearBtn")?.addEventListener("click", () => { out.hidden = true; });
    };

    form.addEventListener("submit", (e) => { e.preventDefault(); runQuery(input.value); });
    document.querySelectorAll("[data-ai-prompt]").forEach((btn) => {
      btn.addEventListener("click", () => {
        input.value = btn.dataset.aiPrompt;
        runQuery(btn.dataset.aiPrompt);
      });
    });
  }

  /* ------------------------------------------------------------------------
     4. DIAGRAMA SVG #1: MAPA REAL VECTORIAL DE COSTA RICA (7 PROVINCIAS)
     ------------------------------------------------------------------------ */
  function initCostaRicaSvgMap() {
    const provGroup = document.getElementById("crMapProvinces");
    const beamsGroup = document.getElementById("crMapBeams");
    const nodesGroup = document.getElementById("crMapNodes");
    const hud = document.getElementById("mapHud");
    if (!provGroup || !hud || !DATA.costaRicaMap) return;

    let activeId = DATA.clusters[0].id;
    const hub = DATA.costaRicaMap.hub;

    const findClusterForProvince = (provName) =>
      DATA.clusters.find((c) => (c.provinces || []).includes(provName)) || DATA.clusters[0];

    const renderMap = () => {
      const activeCluster = DATA.clusters.find((c) => c.id === activeId) || DATA.clusters[0];
      const activeProvs = new Set(activeCluster.provinces || []);

      provGroup.innerHTML = DATA.costaRicaMap.provinces
        .map((pr) => {
          const isAct = activeProvs.has(pr.name);
          return `<path class="cr-prov ${isAct ? "active" : ""}" d="${pr.d}" data-prov="${esc(pr.name)}" filter="${isAct ? "url(#glowCyan)" : ""}">
            <title>Provincia de ${esc(pr.name)}</title>
          </path>`;
        })
        .join("");

      beamsGroup.innerHTML = DATA.clusters
        .map((c) => {
          const isAct = c.id === activeId;
          return `<line x1="${hub.x}" y1="${hub.y}" x2="${c.mapX}" y2="${c.mapY}"
            stroke="${isAct ? "#204c6f" : "rgba(32,76,111,0.22)"}"
            stroke-width="${isAct ? "2.1" : "1.1"}"
            stroke-dasharray="${isAct ? "5 3" : "2 4"}"/>`;
        })
        .join("");

      const labelPos = {
        "ia-datos": { dx: 0, dy: 20, anchor: "middle" },
        "salud-envejecimiento": { dx: 0, dy: -16, anchor: "middle" },
        "territorio-ambiente": { dx: -14, dy: 4, anchor: "end" },
        "juventudes-gobernanza": { dx: 14, dy: -4, anchor: "start" },
        "economia-movilidad": { dx: 14, dy: 4, anchor: "start" }
      };

      nodesGroup.innerHTML = DATA.clusters
        .map((c) => {
          const isAct = c.id === activeId;
          const p = labelPos[c.id] || { dx: 14, dy: 4, anchor: "start" };
          return `<g class="map-node ${isAct ? "active" : ""}" tabindex="0" role="button"
              aria-label="${esc(c.name)}: ${esc(c.metric)}" data-cluster-node="${esc(c.id)}">
            ${isAct ? `<circle class="map-pulse" cx="${c.mapX}" cy="${c.mapY}" r="11" fill="none" stroke="#eba71c" stroke-width="2.2"/>` : ""}
            <circle cx="${c.mapX}" cy="${c.mapY}" r="11" fill="${isAct ? "rgba(235,167,28,0.22)" : "rgba(32,76,111,0.12)"}"/>
            <circle class="core" cx="${c.mapX}" cy="${c.mapY}" r="${isAct ? 6.5 : 4.8}" fill="${isAct ? "#eba71c" : "#204c6f"}" stroke="#ffffff" stroke-width="1.8"/>
            <text class="map-node-label" x="${c.mapX + p.dx}" y="${c.mapY + p.dy}" text-anchor="${p.anchor}">${esc(c.short)}</text>
          </g>`;
        })
        .join("");

      const count = DATA.activeProjects.filter((p) => p.cluster === activeCluster.id).length;
      const provText = (activeCluster.provinces || []).join(" · ");

      hud.innerHTML = `
        <div class="map-hud-top">
          <h2>${esc(activeCluster.name)}</h2>
          <span class="tag tag-live">${esc(activeCluster.metric)}</span>
        </div>
        <p>${esc(activeCluster.headline)}</p>
        <p style="font-size:0.81rem; margin-bottom:0.75rem"><strong style="color:var(--ucr-azul)">Resultado destacado:</strong> ${esc(activeCluster.keyResult)}</p>
        <div style="display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:0.5rem">
          <span style="font-size:0.77rem; color:var(--ink-muted)">Foco en mapa: ${esc(provText)} · ${count} proyectos</span>
          <button type="button" class="btn btn-azul btn-sm" id="jumpToClusterBtn">Ver en Visualizador de proyectos →</button>
        </div>
      `;

      document.getElementById("jumpToClusterBtn")?.addEventListener("click", () => {
        window._focusVizCluster?.(activeCluster.id, "constellation");
        navigateToView("proyectos", { projTab: "svg" });
      });

      provGroup.querySelectorAll("[data-prov]").forEach((el) => {
        el.addEventListener("click", () => {
          activeId = findClusterForProvince(el.dataset.prov).id;
          renderMap();
        });
      });

      nodesGroup.querySelectorAll("[data-cluster-node]").forEach((g) => {
        const activate = () => { activeId = g.dataset.clusterNode; renderMap(); };
        g.addEventListener("click", activate);
        g.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); activate(); } });
      });
    };

    renderMap();
  }

  /* ------------------------------------------------------------------------
     5. EXPLORADOR VISUAL MULTIVISTA SVG (CONSTELACIÓN / SANKEY / TIMELINE)
     ------------------------------------------------------------------------ */
  function initResearchVizExplorer() {
    const container = document.getElementById("mainVizContainer");
    const inspector = document.getElementById("vizInspector");
    const clusterBar = document.getElementById("clusterFilterBar");
    const hintEl = document.getElementById("vizLegendHint");
    const modeBtns = Array.from(document.querySelectorAll("[data-viz-mode]"));
    if (!container || !inspector || !clusterBar) return;

    const clusterColors = {
      "ia-datos": "#204c6f",
      "salud-envejecimiento": "#006994",
      "territorio-ambiente": "#3f6212",
      "juventudes-gobernanza": "#0f6b63",
      "economia-movilidad": "#9a4708"
    };

    let mode = "constellation";
    let activeCluster = "all";
    let selectedCode = "C4522";
    let selectedFlowKey = "ia-datos";

    clusterBar.innerHTML =
      `<button type="button" class="pill-btn" data-cluster="all" aria-pressed="true">Todos los ejes (${DATA.activeProjects.length})</button>` +
      DATA.clusters
        .map((c) => {
          const n = DATA.activeProjects.filter((p) => p.cluster === c.id).length;
          return `<button type="button" class="pill-btn" data-cluster="${esc(c.id)}" aria-pressed="false">${esc(c.short)} (${n})</button>`;
        })
        .join("");

    const getVisibleProjects = () =>
      activeCluster === "all" ? DATA.activeProjects : DATA.activeProjects.filter((p) => p.cluster === activeCluster);

    const renderProjectInspector = (code) => {
      const list = getVisibleProjects();
      const idx = Math.max(0, list.findIndex((p) => p.code === code));
      const p = list[idx] || DATA.activeProjects[0];
      selectedCode = p.code;
      const c = DATA.clusters.find((x) => x.id === p.cluster);
      const badgeCls = p.modality === "Acción Social" ? "tag tag-social" : p.status === "Activo" ? "tag tag-live" : "tag tag-result";

      inspector.innerHTML = `
        <div class="card-meta-row">
          <span class="${badgeCls}">${p.status === "Activo" ? "● " : "✓ "}${esc(p.modality === "Acción Social" ? "Acción Social" : p.status)}</span>
          <span class="inspector-sub">${esc(p.code)} · ${esc(p.period)}</span>
        </div>
        <h3>${esc(p.title)}</h3>
        <p>${esc(p.plainSummary)}</p>
        <ul class="inspector-list">
          <li><strong>✦ Resultado destacado</strong>${esc(p.resultBadge)}</li>
          ${p.outputs.slice(0, 2).map((o) => `<li><strong>◈ Evidencia verificable</strong>${esc(o)}</li>`).join("")}
        </ul>
        <div style="display:flex; flex-wrap:wrap; gap:0.45rem; margin-bottom:0.85rem">
          <button type="button" class="btn btn-azul btn-sm" data-open-proj="${esc(p.code)}">Ficha completa y enlaces →</button>
          ${p.links[0] ? `<a class="btn btn-ghost-light btn-sm" href="${esc(p.links[0].url)}"${p.links[0].url.startsWith("http") ? ' target="_blank" rel="noopener noreferrer"' : ""}>${esc(p.links[0].label)} ↗</a>` : ""}
        </div>
        <div class="inspector-nav">
          <button type="button" class="btn btn-ghost-light btn-sm" id="prevProjBtn" aria-label="Proyecto anterior">← Anterior</button>
          <span class="inspector-sub">${idx + 1} / ${list.length} · ${esc(c ? c.short : "")}</span>
          <button type="button" class="btn btn-ghost-light btn-sm" id="nextProjBtn" aria-label="Siguiente proyecto">Siguiente →</button>
        </div>
      `;

      inspector.querySelector("[data-open-proj]")?.addEventListener("click", () => openProjectModal(p.code));
      document.getElementById("prevProjBtn")?.addEventListener("click", () => {
        selectedCode = list[(idx - 1 + list.length) % list.length].code;
        renderViz();
      });
      document.getElementById("nextProjBtn")?.addEventListener("click", () => {
        selectedCode = list[(idx + 1) % list.length].code;
        renderViz();
      });
    };

    const renderConstellation = () => {
      hintEl.textContent = "Anillo interno: Activos 2026–2027 · Medio: Estratégicos / Acción Social · Externo: Resultados 2024–2025";
      const cx = 370, cy = 258;
      const sectorIndex = Object.fromEntries(DATA.clusters.map((c, i) => [c.id, i]));
      const sectorSpan = (Math.PI * 2) / DATA.clusters.length;

      const bucketCounts = {};
      const placed = DATA.activeProjects.map((p) => {
        const sIdx = sectorIndex[p.cluster] ?? 0;
        const orbit = p.status !== "Activo" ? 2 : p.modality === "Acción Social" || p.modality === "Asociado" || p.year <= 2025 ? 1 : 0;
        const key = `${sIdx}-${orbit}`;
        bucketCounts[key] = bucketCounts[key] || 0;
        const posInBucket = bucketCounts[key]++;
        return { p, sIdx, orbit, posInBucket, key };
      });

      const radii = [104, 162, 214];
      const nodes = placed.map((item) => {
        const totalInBucket = bucketCounts[item.key];
        const baseAngle = -Math.PI / 2 + item.sIdx * sectorSpan;
        const spread = sectorSpan * 0.72;
        const frac = totalInBucket === 1 ? 0 : item.posInBucket / (totalInBucket - 1) - 0.5;
        const angle = baseAngle + frac * spread;
        const r = radii[item.orbit];
        return { ...item, x: +(cx + Math.cos(angle) * r).toFixed(1), y: +(cy + Math.sin(angle) * r).toFixed(1) };
      });

      const sectorLabels = DATA.clusters
        .map((c, i) => {
          const angle = -Math.PI / 2 + i * sectorSpan;
          const lx = +(cx + Math.cos(angle) * 242).toFixed(1);
          const ly = +(cy + Math.sin(angle) * 238).toFixed(1);
          const anchor = Math.cos(angle) > 0.25 ? "start" : Math.cos(angle) < -0.25 ? "end" : "middle";
          const isAct = activeCluster === "all" || activeCluster === c.id;
          return `<text class="svg-label-muted" x="${lx}" y="${ly}" text-anchor="${anchor}" font-size="11.5" font-weight="700" opacity="${isAct ? "1" : "0.35"}">${esc(c.short.toUpperCase())}</text>`;
        })
        .join("");

      const spokes = DATA.clusters
        .map((_, i) => {
          const angle = -Math.PI / 2 + (i - 0.5) * sectorSpan;
          return `<line x1="${cx}" y1="${cy}" x2="${(cx + Math.cos(angle) * 226).toFixed(1)}" y2="${(cy + Math.sin(angle) * 226).toFixed(1)}" stroke="rgba(32,76,111,0.12)" stroke-dasharray="3 5"/>`;
        })
        .join("");

      const selectedNode = nodes.find((n) => n.p.code === selectedCode) || nodes[0];

      const beams = nodes
        .map((n) => {
          const inFilter = activeCluster === "all" || n.p.cluster === activeCluster;
          const isSel = n.p.code === selectedNode.p.code;
          return `<line class="kg-link ${isSel ? "active" : inFilter ? "" : "dimmed"}" x1="${cx}" y1="${cy}" x2="${n.x}" y2="${n.y}"/>`;
        })
        .join("");

      const nodeEls = nodes
        .map((n) => {
          const inFilter = activeCluster === "all" || n.p.cluster === activeCluster;
          const isSel = n.p.code === selectedNode.p.code;
          const fill = isSel ? "#eba71c" : n.p.hasResult ? "#204c6f" : "#41ade7";
          const stroke = isSel ? "#204c6f" : clusterColors[n.p.cluster] || "#204c6f";
          const rad = isSel ? 11.5 : n.p.hasResult ? 9 : 7.5;
          const labelY = n.y + (n.y < cy ? (isSel ? -18 : -14) : (isSel ? 24 : 20));
          return `<g class="kg-node ${isSel ? "active" : ""} ${inFilter ? "" : "dimmed"}" tabindex="0" role="button"
              aria-label="${esc(n.p.code)}: ${esc(n.p.title)}" data-orbit-code="${esc(n.p.code)}">
            ${isSel ? `<circle class="map-pulse" cx="${n.x}" cy="${n.y}" r="14" fill="none" stroke="#eba71c" stroke-width="2.2"/>` : ""}
            <circle cx="${n.x}" cy="${n.y}" r="${rad}" fill="${fill}" stroke="${stroke}" stroke-width="${isSel ? 2.8 : 1.6}"/>
            <text class="svg-label-main" x="${n.x}" y="${labelY}" text-anchor="middle" font-size="${isSel ? "12" : "10.5"}" font-weight="${isSel ? "700" : "600"}">${esc(n.p.code)}</text>
          </g>`;
        })
        .join("");

      container.innerHTML = `
        <svg class="knowledge-svg" viewBox="0 0 740 530" role="img" aria-label="Mapa radial interactivo con los 21 proyectos activos y recientes del CIOdD">
          <g fill="none" stroke="rgba(32,76,111,0.16)">
            <circle cx="${cx}" cy="${cy}" r="104" stroke-dasharray="4 4"/>
            <circle cx="${cx}" cy="${cy}" r="162" stroke-dasharray="4 6"/>
            <circle cx="${cx}" cy="${cy}" r="214"/>
          </g>
          ${spokes}
          ${beams}
          ${sectorLabels}
          ${nodeEls}
          <g>
            <circle cx="${cx}" cy="${cy}" r="42" fill="rgba(65,173,231,0.14)"/>
            <circle cx="${cx}" cy="${cy}" r="33" fill="#204c6f" stroke="#41ade7" stroke-width="2.4"/>
            <text x="${cx}" y="${cy - 3}" text-anchor="middle" fill="#ffffff" font-size="13" font-weight="700">CIOdD</text>
            <text x="${cx}" y="${cy + 12}" text-anchor="middle" fill="#b8e4f9" font-size="9.5" font-weight="700">2024–2027</text>
          </g>
          <g font-size="11">
            <circle cx="24" cy="512" r="5.5" fill="#204c6f"/><text class="svg-label-muted" x="35" y="516">Con resultado publicado</text>
            <circle cx="198" cy="512" r="5.5" fill="#41ade7" stroke="#204c6f"/><text class="svg-label-muted" x="209" y="516">En desarrollo activo</text>
            <circle cx="352" cy="512" r="6" fill="#eba71c" stroke="#204c6f" stroke-width="2"/><text class="svg-label-muted" x="364" y="516">Seleccionado</text>
          </g>
        </svg>
      `;

      container.querySelectorAll("[data-orbit-code]").forEach((g) => {
        const pick = () => { selectedCode = g.dataset.orbitCode; renderViz(); };
        g.addEventListener("click", pick);
        g.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); pick(); } });
      });

      renderProjectInspector(selectedCode);
    };

    const renderSankey = () => {
      hintEl.textContent = "Hacé clic en cualquier bloque o flujo curvo para rastrear cómo la investigación genera resultados.";
      const leftNodes = DATA.clusters.map((c, i) => ({
        id: c.id, label: c.short, y: 52 + i * 86,
        count: DATA.activeProjects.filter((p) => p.cluster === c.id).length
      }));
      const midNodes = [
        { id: "m-inv-act", label: "Investigación Activa", y: 80, match: (p) => p.modality === "Investigación" && p.status === "Activo" },
        { id: "m-inv-rec", label: "Resultados 2024–2025", y: 196, match: (p) => p.modality === "Investigación" && p.status !== "Activo" },
        { id: "m-social", label: "Acción Social (ED/TCU)", y: 312, match: (p) => p.modality === "Acción Social" },
        { id: "m-asoc", label: "Red Asociada UCR", y: 410, match: (p) => p.modality === "Asociado" }
      ];
      const rightNodes = [
        { id: "r-ia", label: "Toolkits y Plataformas IA", y: 65, match: (p) => ["C4522", "ED-3698", "C6196", "C6744"].includes(p.code) },
        { id: "r-pb", label: "Policy Briefs y Coyuntura", y: 162, match: (p) => ["C6723", "C6319", "C7029", "C7018"].includes(p.code) },
        { id: "r-kerwa", label: "Artículos Kérwá y Datos", y: 260, match: (p) => ["C4101", "C6120", "C6779", "C7017"].includes(p.code) },
        { id: "r-terr", label: "Indicadores y Hojas de Ruta", y: 358, match: (p) => ["C6125", "C6124", "C5257", "C4746", "C5140", "C4102"].includes(p.code) },
        { id: "r-com", label: "Formación y Redes UCR", y: 444, match: (p) => ["TC-771", "ED-3661", "C3721"].includes(p.code) }
      ];

      if (activeCluster !== "all") selectedFlowKey = activeCluster;

      const isProjectHighlighted = (p) => {
        if (leftNodes.some((n) => n.id === selectedFlowKey)) return p.cluster === selectedFlowKey;
        const m = midNodes.find((n) => n.id === selectedFlowKey);
        if (m) return m.match(p);
        const r = rightNodes.find((n) => n.id === selectedFlowKey);
        if (r) return r.match(p);
        return true;
      };

      const matchedProjects = DATA.activeProjects.filter(isProjectHighlighted);
      const ribbons = [];
      leftNodes.forEach((ln) => {
        midNodes.forEach((mn) => {
          const shared = DATA.activeProjects.filter((p) => p.cluster === ln.id && mn.match(p));
          if (!shared.length) return;
          const active = shared.some(isProjectHighlighted);
          ribbons.push(`<path class="sankey-ribbon ${active ? "active" : "dimmed"}" d="M198,${ln.y + 22} C270,${ln.y + 22} 270,${mn.y + 22} 342,${mn.y + 22}" stroke-width="${Math.min(18, 4 + shared.length * 3.2)}" data-flow-key="${esc(ln.id)}"/>`);
        });
      });
      midNodes.forEach((mn) => {
        rightNodes.forEach((rn) => {
          const shared = DATA.activeProjects.filter((p) => mn.match(p) && rn.match(p));
          if (!shared.length) return;
          const active = shared.some(isProjectHighlighted);
          ribbons.push(`<path class="sankey-ribbon ${active ? "active" : "dimmed"}" d="M524,${mn.y + 22} C594,${mn.y + 22} 594,${rn.y + 20} 664,${rn.y + 20}" stroke-width="${Math.min(18, 4 + shared.length * 3)}" data-flow-key="${esc(rn.id)}"/>`);
        });
      });

      const drawBox = (x, y, w, h, id, title, count, fillBase, isLightBase = false) => {
        const isSel = selectedFlowKey === id;
        const bg = isSel ? "#204c6f" : fillBase;
        const border = isSel ? "#eba71c" : isLightBase ? "#bfd3e2" : "#204c6f";
        const titleColor = isSel || !isLightBase ? "#ffffff" : "#0c344e";
        const subColor = isSel ? "#d5eefb" : !isLightBase ? "#cfe9f9" : "#4b5563";
        return `<g class="kg-node ${isSel ? "active" : ""}" tabindex="0" role="button" aria-label="${esc(title)}: ${count}" data-flow-key="${esc(id)}">
          <rect x="${x}" y="${y}" width="${w}" height="${h}" rx="8" fill="${bg}" stroke="${border}" stroke-width="${isSel ? 2.4 : 1.2}"/>
          <text x="${x + 12}" y="${y + 20}" fill="${titleColor}" font-size="11.5" font-weight="700">${esc(title)}</text>
          <text x="${x + 12}" y="${y + 35}" fill="${subColor}" font-size="10">${count} ${count === 1 ? "iniciativa" : "iniciativas"}</text>
        </g>`;
      };

      container.innerHTML = `
        <svg class="knowledge-svg" viewBox="0 0 880 510" role="img" aria-label="Diagrama de flujo de impacto desde ejes de investigación hasta resultados">
          <text class="svg-label-muted" x="16" y="28" font-size="11" font-weight="700">1. EJES DE INVESTIGACIÓN</text>
          <text class="svg-label-muted" x="342" y="28" font-size="11" font-weight="700">2. MODALIDAD UCR</text>
          <text class="svg-label-muted" x="664" y="28" font-size="11" font-weight="700">3. RESULTADOS Y PRODUCTOS</text>
          ${ribbons.join("")}
          ${leftNodes.map((n) => drawBox(16, n.y, 182, 44, n.id, n.label, n.count, "#f4f8fb", true)).join("")}
          ${midNodes.map((n) => drawBox(342, n.y, 182, 44, n.id, n.label, DATA.activeProjects.filter(n.match).length, "#2980b9", false)).join("")}
          ${rightNodes.map((n) => drawBox(664, n.y, 200, 42, n.id, n.label, DATA.activeProjects.filter(n.match).length, "#f8fafc", true)).join("")}
        </svg>
      `;

      container.querySelectorAll("[data-flow-key]").forEach((el) => {
        const pick = () => {
          selectedFlowKey = el.dataset.flowKey;
          activeCluster = leftNodes.some((n) => n.id === selectedFlowKey) ? selectedFlowKey : "all";
          syncClusterPills();
          renderSankey();
        };
        el.addEventListener("click", pick);
        el.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); pick(); } });
      });

      const currentLabel = leftNodes.find((n) => n.id === selectedFlowKey)?.label || midNodes.find((n) => n.id === selectedFlowKey)?.label || rightNodes.find((n) => n.id === selectedFlowKey)?.label || "Flujo";
      inspector.innerHTML = `
        <span class="tag tag-live">⟿ Flujo activo · ${matchedProjects.length} iniciativas</span>
        <h3>${esc(currentLabel)}</h3>
        <p>Proyectos conectados en esta ruta de generación y transferencia de conocimiento:</p>
        <ul class="inspector-list" style="max-height:19rem; overflow:auto">
          ${matchedProjects.map((p) => `<li><div style="display:flex; justify-content:space-between; gap:0.5rem; align-items:center"><strong>${esc(p.code)} · ${esc(p.title.slice(0, 48))}${p.title.length > 48 ? "…" : ""}</strong><button type="button" class="link-btn" style="font-size:0.78rem; white-space:nowrap" data-open-proj="${esc(p.code)}">Ver →</button></div><span>✦ ${esc(p.resultBadge)}</span></li>`).join("")}
        </ul>
      `;
      inspector.querySelectorAll("[data-open-proj]").forEach((b) => b.addEventListener("click", () => openProjectModal(b.dataset.openProj)));
    };

    const renderTimeline = () => {
      hintEl.textContent = "Cada cápsula representa una iniciativa 2024–2027. Tocá cualquiera para inspeccionar su resultado.";
      const visible = getVisibleProjects();
      const years = [2024, 2025, 2026, 2027];
      const xForYear = (yr) => 220 + ((yr - 2024) / 3) * 590;
      const parseRange = (p) => {
        if (norm(p.period).includes("vigente")) return [2024, 2027];
        const nums = (p.period || String(p.year)).match(/\d{4}/g)?.map(Number) || [p.year];
        const s = Math.max(2024, Math.min(2027, nums[0] || 2024));
        const e = Math.max(s, Math.min(2027, nums[nums.length - 1] || s));
        return [s, e];
      };
      const rowH = 22, topPad = 54, totalH = Math.max(460, topPad + visible.length * rowH + 36);

      container.innerHTML = `
        <svg class="knowledge-svg" viewBox="0 0 880 ${totalH}" role="img" aria-label="Línea de tiempo interactiva de proyectos activos y recientes 2024 a 2027">
          ${years.map((yr) => `<g><line x1="${Math.round(xForYear(yr))}" y1="36" x2="${Math.round(xForYear(yr))}" y2="${totalH - 18}" stroke="rgba(32,76,111,0.16)" stroke-dasharray="4 4"/><text class="svg-label-main" x="${Math.round(xForYear(yr))}" y="24" text-anchor="middle" font-size="12" font-weight="700">${yr}</text></g>`).join("")}
          ${visible.map((p, idx) => {
            const y = topPad + idx * rowH;
            const [s, e] = parseRange(p);
            const x1 = Math.round(xForYear(s));
            const x2 = Math.max(x1 + 58, Math.round(xForYear(e)));
            const isSel = p.code === selectedCode;
            const fill = isSel ? "#eba71c" : p.hasResult ? "#204c6f" : "#41ade7";
            const txtFill = isSel || !p.hasResult ? "#0c344e" : "#ffffff";
            return `<g class="kg-node ${isSel ? "active" : ""}" tabindex="0" role="button" aria-label="${esc(p.code)} ${esc(p.title)}" data-tl-code="${esc(p.code)}">
              <text class="svg-label-muted" x="12" y="${y + 13}" font-size="10.5" font-weight="${isSel ? "700" : "500"}">${esc(p.code)} · ${esc(p.title.slice(0, 24))}…</text>
              <rect x="${x1}" y="${y}" width="${x2 - x1}" height="17" rx="8.5" fill="${fill}" stroke="${isSel ? "#204c6f" : "#204c6f"}" stroke-opacity="${isSel ? "1" : "0.28"}" stroke-width="${isSel ? 2 : 1}"/>
              <text x="${x1 + 10}" y="${y + 12}" fill="${txtFill}" font-size="9.5" font-weight="700">${p.hasResult ? "✦ " : "● "}${esc(p.period)}</text>
            </g>`;
          }).join("")}
        </svg>
      `;

      container.querySelectorAll("[data-tl-code]").forEach((g) => {
        const pick = () => { selectedCode = g.dataset.tlCode; renderTimeline(); };
        g.addEventListener("click", pick);
        g.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); pick(); } });
      });
      renderProjectInspector(selectedCode);
    };

    const syncClusterPills = () => clusterBar.querySelectorAll("[data-cluster]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.cluster === activeCluster)));
    const syncModeTabs = () => modeBtns.forEach((b) => b.setAttribute("aria-selected", String(b.dataset.vizMode === mode)));

    const renderViz = () => {
      syncModeTabs();
      syncClusterPills();
      if (mode === "sankey") renderSankey();
      else if (mode === "timeline") renderTimeline();
      else renderConstellation();
    };

    modeBtns.forEach((btn) => btn.addEventListener("click", () => { mode = btn.dataset.vizMode; renderViz(); }));
    clusterBar.addEventListener("click", (e) => {
      const btn = e.target.closest("[data-cluster]");
      if (!btn) return;
      activeCluster = btn.dataset.cluster;
      if (activeCluster !== "all") {
        selectedFlowKey = activeCluster;
        const first = DATA.activeProjects.find((p) => p.cluster === activeCluster);
        if (first) selectedCode = first.code;
      }
      renderViz();
    });
    document.querySelectorAll("[data-jump-viz]").forEach((a) => a.addEventListener("click", () => { mode = a.dataset.jumpViz; renderViz(); }));

    window._focusVizCluster = (cid, targetMode = "constellation") => {
      mode = targetMode;
      activeCluster = cid;
      selectedFlowKey = cid;
      const first = DATA.activeProjects.find((p) => p.cluster === cid);
      if (first) selectedCode = first.code;
      renderViz();
    };
    window._focusVizMode = (targetMode) => { mode = targetMode; renderViz(); };

    renderViz();
  }

  /* ------------------------------------------------------------------------
     6. BLOQUE 4 (ARENA EDITORIAL): DATOS EN 60 SEGUNDOS (RESULTADOS ACCESIBLES)
     ------------------------------------------------------------------------ */
  function initVisualStoriesSvg() {
    const svgBox = document.getElementById("storySvgWrap");
    const copyBox = document.getElementById("storyCopyBox");
    const tabBtns = Array.from(document.querySelectorAll("[data-story-tab]"));
    if (!svgBox || !copyBox) return;

    const renderSaludStory = () => {
      const groups = [
        { label: "< 5 años", pct: 86, highlight: true, note: "Alta concentración de infecciones respiratorias agudas graves (IRAG) y hospitalizaciones pediátricas." },
        { label: "5–19 años", pct: 24, highlight: false, note: "Menor severidad relativa frente a extremos de la vida; enfoque preventivo escolar." },
        { label: "20–44 años", pct: 32, highlight: false, note: "Incidencia ambulatoria moderada con menor proporción de hospitalización." },
        { label: "45–64 años", pct: 46, highlight: false, note: "Incremento progresivo asociado a factores de riesgo y comorbilidades." },
        { label: "65–74 años", pct: 62, highlight: false, note: "Zona de transición crítica que requiere vigilancia y vacunación prioritaria." },
        { label: "75+ años", pct: 92, highlight: true, note: "Mayor riesgo de neumonía grave y mortalidad; prioridad máxima para vigilancia integrada." }
      ];
      let focusIdx = 0;

      const draw = () => {
        const g = groups[focusIdx];
        const rows = groups
          .map((item, idx) => {
            const y = 38 + idx * 42;
            const w = Math.round(item.pct * 3.1);
            const active = idx === focusIdx;
            const fill = item.highlight ? (active ? "#005da4" : "#41ade7") : active ? "#41ade7" : "#c4ccd4";
            return `<g class="kg-node" tabindex="0" role="button" aria-label="${esc(item.label)}: riesgo relativo ${item.pct}" data-age-idx="${idx}">
              <text x="10" y="${y + 16}" fill="#14181f" font-size="12.5" font-weight="${item.highlight || active ? "700" : "500"}">${esc(item.label)}</text>
              <rect x="95" y="${y}" width="320" height="24" rx="12" fill="#e9e8e2"/>
              <rect x="95" y="${y}" width="${w}" height="24" rx="12" fill="${fill}"/>
              ${item.highlight ? `<text x="${105 + w}" y="${y + 16}" fill="#005da4" font-size="11.5" font-weight="700">Prioritario</text>` : ""}
            </g>`;
          })
          .join("");

        svgBox.innerHTML = `
          <svg viewBox="0 0 510 292" role="img" aria-label="Gráfico SVG comparativo de vulnerabilidad respiratoria por grupo de edad">
            <text x="10" y="20" fill="#005da4" font-size="11.5" font-weight="700">PATRÓN DE VULNERABILIDAD POR EDAD (CLIC EN CADA BARRA)</text>
            ${rows}
          </svg>
          <p class="story-note"><strong>${esc(g.label)}:</strong> ${esc(g.note)}</p>
        `;

        svgBox.querySelectorAll("[data-age-idx]").forEach((el) => {
          const pick = () => { focusIdx = Number(el.dataset.ageIdx); draw(); };
          el.addEventListener("click", pick);
          el.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); pick(); } });
        });
      };

      draw();
      copyBox.innerHTML = `
        <span class="tag tag-result">Resultado accesible · 60 segundos · Proyecto C6723</span>
        <h3>¿Quiénes son más vulnerables ante virus respiratorios en Costa Rica?</h3>
        <p>Este diagrama resume de forma clara y accesible el hallazgo central de <strong>396 boletines epidemiológicos (2019–2026)</strong> del Ministerio de Salud analizados por el CIOdD.</p>
        <ul class="takeaway-list">
          <li><strong>Extremos de la vida:</strong> Menores de 5 años y personas de 75+ concentran la mayor carga de IRAG y neumonías.</li>
          <li><strong>Acción recomendada:</strong> Priorizar vigilancia integrada con datos abiertos y estrategias diferenciadas por edad y territorio.</li>
          <li><strong>Interactividad:</strong> Tocá cualquier barra del gráfico SVG para leer la implicación de cada grupo etario.</li>
        </ul>
        <button type="button" class="btn btn-azul btn-sm" data-open-proj="C6723">Ver ficha del proyecto C6723 →</button>
      `;
      copyBox.querySelector("[data-open-proj]")?.addEventListener("click", () => openProjectModal("C6723"));
    };

    const renderCarteraStory = () => {
      const counts = DATA.clusters.map((c) => ({ ...c, count: DATA.activeProjects.filter((p) => p.cluster === c.id).length }));
      const total = counts.reduce((s, x) => s + x.count, 0);
      const colors = ["#005da4", "#41ade7", "#0c344e", "#00c0f3", "#3d7ea6"];
      let selected = 0;

      const draw = () => {
        const radius = 92, circ = 2 * Math.PI * radius;
        let offset = 0;
        const arcs = counts
          .map((item, idx) => {
            const dash = (item.count / total) * circ;
            const isSel = idx === selected;
            const el = `<circle class="kg-node" tabindex="0" role="button" aria-label="${esc(item.name)}: ${item.count}" data-slice="${idx}" cx="155" cy="145" r="${radius}" fill="none" stroke="${colors[idx % colors.length]}" stroke-width="${isSel ? 34 : 26}" stroke-dasharray="${dash - 3} ${circ}" stroke-dashoffset="${-offset}" transform="rotate(-90 155 145)"/>`;
            offset += dash;
            return el;
          })
          .join("");

        const legend = counts
          .map((item, idx) => {
            const y = 52 + idx * 42;
            const isSel = idx === selected;
            return `<g class="kg-node" tabindex="0" role="button" data-slice="${idx}">
              <rect x="285" y="${y - 12}" width="215" height="32" rx="6" fill="${isSel ? "#edf7fd" : "transparent"}" stroke="${isSel ? "#005da4" : "none"}"/>
              <circle cx="300" cy="${y + 4}" r="6" fill="${colors[idx % colors.length]}"/>
              <text x="314" y="${y + 8}" fill="#14181f" font-size="12" font-weight="${isSel ? "700" : "500"}">${esc(item.short)} (${item.count})</text>
            </g>`;
          })
          .join("");

        const cur = counts[selected];
        svgBox.innerHTML = `
          <svg viewBox="0 0 510 295" role="img" aria-label="Gráfico de anillo interactivo con la distribución de proyectos activos 2024-2027">
            ${arcs}
            <text x="155" y="138" text-anchor="middle" fill="#14181f" font-size="30" font-weight="700">${cur.count}</text>
            <text x="155" y="160" text-anchor="middle" fill="#005da4" font-size="11.5" font-weight="700">${esc(cur.short)}</text>
            <text x="155" y="177" text-anchor="middle" fill="#4b5563" font-size="10">de ${total} iniciativas</text>
            ${legend}
          </svg>
        `;

        svgBox.querySelectorAll("[data-slice]").forEach((el) => {
          const pick = () => { selected = Number(el.dataset.slice); draw(); };
          el.addEventListener("click", pick);
          el.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); pick(); } });
        });
      };

      draw();
      copyBox.innerHTML = `
        <span class="tag tag-live">Cartera Viva · 2024–2027</span>
        <h3>¿En qué está investigando hoy el CIOdD?</h3>
        <p>Este anillo interactivo presenta de manera accesible los 5 ejes que concentran la agenda vigente del Centro.</p>
        <ul class="takeaway-list">
          <li><strong>${DATA.meta.activeCount} proyectos activos</strong> en ejecución hoy entre investigación y acción social.</li>
          <li><strong>${DATA.meta.resultsCount} iniciativas con productos tangibles</strong> (toolkits, policy briefs, Kérwá y hojas de ruta).</li>
          <li><strong>Memoria histórica preservada:</strong> los 153 proyectos 2001–2027 siguen disponibles en el Archivo Histórico.</li>
        </ul>
        <a class="btn btn-azul btn-sm" href="#investigacion-viva">Abrir Visualizador de proyectos →</a>
      `;
    };

    const renderRedStory = () => {
      const units = DATA.collabUnits;
      const max = Math.max(...units.map((u) => u.count), 1);
      svgBox.innerHTML = `
        <svg viewBox="0 0 510 305" role="img" aria-label="Gráfico SVG de unidades académicas UCR que colaboran con el CIOdD">
          <text x="10" y="18" fill="#005da4" font-size="11.5" font-weight="700">UNIDADES UCR ARTICULADAS CON EL CIOdD (INVESTIGACIÓN ASOCIADA)</text>
          ${units.map((u, idx) => {
            const y = 32 + idx * 33;
            const w = Math.round((u.count / max) * 210);
            return `<g>
              <text x="10" y="${y + 15}" fill="#14181f" font-size="11.5" font-weight="600">${esc(u.unit.slice(0, 32))}${u.unit.length > 32 ? "…" : ""}</text>
              <rect x="235" y="${y}" width="220" height="20" rx="10" fill="#e9e8e2"/>
              <rect x="235" y="${y}" width="${w}" height="20" rx="10" fill="${idx < 3 ? "#005da4" : "#41ade7"}"/>
              <text x="${243 + w}" y="${y + 14}" fill="#14181f" font-size="11.5" font-weight="700">${u.count}</text>
            </g>`;
          }).join("")}
        </svg>
      `;
      copyBox.innerHTML = `
        <span class="tag tag-social">Red Transdisciplinaria UCR</span>
        <h3>Un centro que conecta toda la Universidad</h3>
        <p>El CIOdD articula especialistas de <strong>${DATA.meta.collaboratorUnitsCount} escuelas, centros, programas y sedes regionales</strong> de la Universidad de Costa Rica.</p>
        <ul class="takeaway-list">
          <li><strong>Ciencia de datos y ciencias sociales:</strong> Economía, Estadística, Computación (ECCI), Ingeniería Industrial, Ciencias Políticas y Trabajo Social.</li>
          <li><strong>Presencia regional:</strong> Colaboración continua con Sedes Regionales de Occidente y del Caribe.</li>
        </ul>
        <button type="button" class="btn btn-azul btn-sm" data-open-dialog="centerDialog">Ver gobernanza y equipo →</button>
      `;
      copyBox.querySelector("[data-open-dialog]")?.addEventListener("click", () => document.getElementById("centerDialog")?.showModal());
    };

    const runners = { salud: renderSaludStory, cartera: renderCarteraStory, red: renderRedStory };
    tabBtns.forEach((btn) => btn.addEventListener("click", () => {
      tabBtns.forEach((b) => b.setAttribute("aria-selected", String(b === btn)));
      runners[btn.dataset.storyTab]?.();
    }));
    renderSaludStory();
  }

  /* ------------------------------------------------------------------------
     7. BLOQUE 5 (NEGRO IA): RED NEURONAL INTERACTIVA DE OBSERVATORIOS Y TEMAS
     ------------------------------------------------------------------------ */
  function initNeuralNetworkSvg() {
    const svg = document.getElementById("neuralSvg");
    const inspector = document.getElementById("neuralInspector");
    if (!svg || !inspector || !DATA.neural) return;

    const layers = DATA.neural.layers;
    const edges = DATA.neural.edges;

    // Calcular coordenadas de las 4 columnas (capas neuronales)
    const colX = [108, 338, 578, 808];
    const nodeMap = {};
    layers.forEach((layer, lIdx) => {
      const count = layer.nodes.length;
      const topY = 82;
      const availH = 365;
      const step = count > 1 ? availH / (count - 1) : 0;
      layer.nodes.forEach((n, nIdx) => {
        nodeMap[n.id] = {
          ...n,
          layerIndex: lIdx,
          layerTitle: layer.title,
          x: colX[lIdx],
          y: Math.round(topY + nIdx * step)
        };
      });
    });

    let selectedId = "in-ia";

    // Propagación de activación (forward + backward) desde la neurona seleccionada
    const computeActivated = (startId) => {
      const activeNodes = new Set([startId]);
      const activeEdges = new Set();

      // Forward pass
      let frontier = [startId];
      while (frontier.length) {
        const next = [];
        edges.forEach(([a, b], idx) => {
          if (frontier.includes(a) && !activeEdges.has(idx)) {
            activeEdges.add(idx);
            activeNodes.add(b);
            next.push(b);
          }
        });
        frontier = next;
      }

      // Backward pass
      frontier = [startId];
      while (frontier.length) {
        const prev = [];
        edges.forEach(([a, b], idx) => {
          if (frontier.includes(b) && !activeEdges.has(idx)) {
            activeEdges.add(idx);
            activeNodes.add(a);
            prev.push(a);
          }
        });
        frontier = prev;
      }

      return { activeNodes, activeEdges };
    };

    const runAction = (act) => {
      if (!act) return;
      if (act.url) {
        if (act.url.startsWith("http")) window.open(act.url, "_blank", "noopener,noreferrer");
        else navigateToView(act.url);
      } else if (act.clusterJump) {
        window._focusVizCluster?.(act.clusterJump, "constellation");
        navigateToView("proyectos", { projTab: "svg" });
      } else if (act.vizJump) {
        window._focusVizMode?.(act.vizJump);
        navigateToView("proyectos", { projTab: "svg" });
      } else if (act.projectModal) {
        openProjectModal(act.projectModal);
      } else if (act.dialog) {
        document.getElementById(act.dialog)?.showModal();
      }
    };

    const renderNeural = () => {
      const { activeNodes, activeEdges } = computeActivated(selectedId);
      const sel = nodeMap[selectedId];

      const headersSvg = layers
        .map((l, idx) => `<g>
          <text class="svg-label-main" x="${colX[idx]}" y="26" text-anchor="middle" font-size="10.5" font-weight="700">${esc(l.title)}</text>
          <text class="svg-label-muted" x="${colX[idx]}" y="42" text-anchor="middle" font-size="9.5">${esc(l.subtitle)}</text>
        </g>`)
        .join("");

      const edgesSvg = edges
        .map(([a, b], idx) => {
          const na = nodeMap[a], nb = nodeMap[b];
          const isAct = activeEdges.has(idx);
          const x1 = na.x + 82, y1 = na.y, x2 = nb.x - 82, y2 = nb.y;
          const mx = (x1 + x2) / 2;
          return `<path class="nn-edge ${isAct ? "active" : "dimmed"}" d="M${x1},${y1} C${mx},${y1} ${mx},${y2} ${x2},${y2}"/>`;
        })
        .join("");

      const nodesSvg = Object.values(nodeMap)
        .map((n) => {
          const isSel = n.id === selectedId;
          const isAct = activeNodes.has(n.id);
          const fill = isSel ? "#204c6f" : isAct ? "#e8f4fc" : "#ffffff";
          const stroke = isSel ? "#eba71c" : isAct ? "#204c6f" : "#cfd9e2";
          const titleFill = isSel ? "#ffffff" : "#0c344e";
          const subFill = isSel ? "#d5eefb" : "#4b5563";
          return `<g class="nn-node ${isAct ? "" : "dimmed"}" tabindex="0" role="button"
              aria-label="${esc(n.layerTitle)}: ${esc(n.label)}" data-nn-id="${esc(n.id)}">
            ${isSel ? `<rect x="${n.x - 85}" y="${n.y - 27}" width="170" height="54" rx="12" fill="none" stroke="rgba(235,167,28,0.55)" stroke-width="2.2"/>` : ""}
            <rect x="${n.x - 82}" y="${n.y - 24}" width="164" height="48" rx="9" fill="${fill}" stroke="${stroke}" stroke-width="${isSel ? 2.4 : 1.3}"/>
            <circle cx="${n.x - 68}" cy="${n.y}" r="4.5" fill="${isSel ? "#eba71c" : isAct ? "#41ade7" : "#94a3b8"}"/>
            <text x="${n.x - 56}" y="${n.y - 3}" fill="${titleFill}" font-size="11" font-weight="700">${esc(n.label)}</text>
            <text x="${n.x - 56}" y="${n.y + 12}" fill="${subFill}" font-size="9.5">${esc(n.sub)}</text>
          </g>`;
        })
        .join("");

      svg.innerHTML = `
        <title>Red de Observatorios y Conocimiento del CIOdD UCR</title>
        ${headersSvg}
        ${edgesSvg}
        ${nodesSvg}
      `;

      // Proyectos vinculados a este nodo
      const linkedProjects = (sel.projects || [])
        .map((code) => DATA.activeProjects.find((p) => p.code === code))
        .filter(Boolean);

      inspector.innerHTML = `
        <div class="card-meta-row">
          <span class="tag tag-live">${esc(sel.layerTitle)}</span>
          <span class="inspector-sub">${activeNodes.size} nodos conectados</span>
        </div>
        <h3>${esc(sel.label)}</h3>
        <p>${esc(sel.summary)}</p>
        <ul class="inspector-list">
          ${linkedProjects.slice(0, 4).map((p) => `<li>
            <div style="display:flex; justify-content:space-between; gap:0.5rem; align-items:center">
              <strong>${esc(p.code)} · ${esc(p.title.slice(0, 44))}${p.title.length > 44 ? "…" : ""}</strong>
              <button type="button" class="link-btn" style="font-size:0.78rem; white-space:nowrap" data-open-proj="${esc(p.code)}">Ver →</button>
            </div>
            <span>✦ ${esc(p.resultBadge)}</span>
          </li>`).join("")}
        </ul>
        <div style="margin-top:auto; display:flex; flex-direction:column; gap:0.5rem">
          <button type="button" class="btn btn-azul btn-sm" id="nnPrimaryAct">${esc(sel.targetAction.label)}</button>
          ${sel.secondaryAction ? `<button type="button" class="btn btn-ghost-light btn-sm" id="nnSecondaryAct">${esc(sel.secondaryAction.label)}</button>` : ""}
        </div>
      `;

      svg.querySelectorAll("[data-nn-id]").forEach((g) => {
        const pick = () => { selectedId = g.dataset.nnId; renderNeural(); };
        g.addEventListener("click", pick);
        g.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); pick(); } });
      });

      inspector.querySelectorAll("[data-open-proj]").forEach((b) => b.addEventListener("click", () => openProjectModal(b.dataset.openProj)));
      document.getElementById("nnPrimaryAct")?.addEventListener("click", () => runAction(sel.targetAction));
      document.getElementById("nnSecondaryAct")?.addEventListener("click", () => runAction(sel.secondaryAction));
    };

    renderNeural();
  }

  /* ------------------------------------------------------------------------
     8. SECCIÓN INTERACTIVA DE PROYECTOS (151) + BIBLIOTECA PDF LOCAL (32)
     ------------------------------------------------------------------------ */
  function initProjectsAndDocuments() {
    const catalogPanel = document.getElementById("projectsCatalogPanel");
    const docsPanel = document.getElementById("documentsLibraryPanel");
    const svgPanel = document.getElementById("svgExplorerPanel");
    const grid = document.getElementById("projCatalogGrid");
    const search = document.getElementById("projCatalogSearch");
    const statusSel = document.getElementById("projStatusFilter");
    const modSel = document.getElementById("projModalityFilter");
    const docsOnly = document.getElementById("projDocsOnlyToggle");
    const pillsWrap = document.getElementById("projClusterPills");
    const countEl = document.getElementById("projCatalogCount");
    const moreWrap = document.getElementById("projCatalogMoreWrap");
    const moreBtn = document.getElementById("projCatalogMoreBtn");
    if (!grid || !DATA.projectsCatalog) return;

    let activeCluster = "all";
    let limit = 12;

    const clusterOptions = [{ id: "all", short: "Todos los ejes" }, ...DATA.clusters];
    if (pillsWrap) {
      pillsWrap.innerHTML = clusterOptions
        .map((c) => `<button type="button" class="pill-btn" data-pcat-cluster="${esc(c.id)}" aria-pressed="${c.id === "all" ? "true" : "false"}">${esc(c.short)}</button>`)
        .join("");
      pillsWrap.querySelectorAll("[data-pcat-cluster]").forEach((btn) => {
        btn.addEventListener("click", () => {
          activeCluster = btn.dataset.pcatCluster;
          limit = 12;
          pillsWrap.querySelectorAll("[data-pcat-cluster]").forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
          renderCatalog();
        });
      });
    }

    const renderCatalog = () => {
      const q = norm(search?.value.trim() || "");
      const st = statusSel?.value || "all";
      const mod = modSel?.value || "all";
      const onlyD = Boolean(docsOnly?.checked);

      const list = DATA.projectsCatalog.filter((p) => {
        if (activeCluster !== "all" && p.cluster !== activeCluster) return false;
        if (st !== "all" && p.status !== st) return false;
        if (mod !== "all" && p.modality !== mod) return false;
        if (onlyD && !(p.documents && p.documents.length)) return false;
        if (q) {
          const hay = norm(`${p.code} ${p.title} ${p.summary} ${(p.researchers || []).join(" ")} ${p.resultBadge} ${(p.documents || []).map((d) => d.label).join(" ")}`);
          if (!hay.includes(q)) return false;
        }
        return true;
      });

      if (countEl) {
        countEl.textContent = `Mostrando ${Math.min(limit, list.length)} de ${list.length} proyectos`;
      }

      if (!list.length) {
        grid.innerHTML = `<p style="grid-column:1/-1; color:var(--ink-muted)">No se encontraron proyectos con esos filtros. Probá limpiar la búsqueda o cambiar de eje.</p>`;
        if (moreWrap) moreWrap.hidden = true;
        return;
      }

      grid.innerHTML = list
        .slice(0, limit)
        .map((p) => {
          const style = CLUSTER_STYLE[p.cluster] || CLUSTER_STYLE["ia-datos"];
          const docs = p.documents || [];
          const primaryDoc =
            docs.find((d) => d.kind === "pdf" || (d.url || "").endsWith(".pdf")) ||
            docs.find((d) => d.kind === "kerwa") ||
            docs.find((d) => d.url && d.url.startsWith("http"));
          const primaryLabel = primaryDoc
            ? (primaryDoc.kind === "pdf" || (primaryDoc.url || "").endsWith(".pdf"))
              ? "PDF ↗"
              : primaryDoc.kind === "kerwa"
              ? "Kérwá ↗"
              : primaryDoc.kind === "sigpro"
              ? "SIGPRO ↗"
              : "Enlace ↗"
            : "";

          const statusCls =
            p.status === "Vigente"
              ? "is-vigente"
              : p.status === "Reciente"
              ? "is-reciente"
              : "is-historico";

          const chips = docs
            .slice(0, 2)
            .map((d) => {
              if (d.blogId) {
                return `<button type="button" class="doc-chip doc-btn" data-open-blog-chip="${esc(d.blogId)}">📰 ${esc(d.label.slice(0, 24))}</button>`;
              }
              const isPdf = d.kind === "pdf" || (d.url || "").endsWith(".pdf");
              return `<a class="doc-chip ${isPdf ? "doc-pdf" : ""}" href="${esc(d.url)}" target="_blank" rel="noopener noreferrer">${isPdf ? "📄 PDF" : d.kind === "kerwa" ? "📚 Kérwá" : d.kind === "sigpro" ? "🔗 SIGPRO" : "🌐 Enlace"}</a>`;
            })
            .join("");

          return `<article class="proj-card" style="--theme-accent:${esc(style.accent)}; --theme-soft:${esc(style.soft)}">
            <div class="proj-cover" data-open-cat-proj="${esc(p.id)}" role="button" tabindex="0" aria-label="Ver ficha y resultado de ${esc(p.title)}">
              ${renderProjectVisualHtml(p, style)}
              <div class="report-cover-badges">
                <span class="report-pill-year">${esc(p.period)}</span>
                <span class="proj-pill-status ${statusCls}">${p.status === "Vigente" ? "● Vigente" : p.status === "Reciente" ? "★ Reciente" : "Archivo"}</span>
              </div>
            </div>
            <div class="proj-body">
              <div class="report-meta-tags">
                <span class="report-tag report-tag-theme">${esc(style.icon)} ${esc(style.label)}</span>
                <span class="report-tag">${esc(p.modality)}</span>
                <span class="report-tag">${esc(p.code)}</span>
              </div>
              <h3 class="report-title">
                <button type="button" data-open-cat-proj="${esc(p.id)}">${esc(p.title)}</button>
              </h3>
              <p class="report-highlight">${esc(p.summary)}</p>
              ${chips ? `<div class="proj-docs-chips">${chips}${docs.length > 2 ? `<span class="doc-chip">+${docs.length - 2} más</span>` : ""}</div>` : ""}
              <div class="proj-card-foot">
                <span class="report-specs">${docs.length ? `${docs.length} ${docs.length === 1 ? "recurso" : "recursos"}` : esc(p.code)}</span>
                <div class="report-actions">
                  <button type="button" class="btn btn-ghost-light btn-sm" data-open-cat-proj="${esc(p.id)}">Vista previa</button>
                  ${primaryDoc ? `<a class="btn btn-azul btn-sm" href="${esc(primaryDoc.url)}" target="_blank" rel="noopener noreferrer" aria-label="Abrir ${esc(primaryLabel)} de ${esc(p.title)}">${esc(primaryLabel)}</a>` : ""}
                </div>
              </div>
            </div>
          </article>`;
        })
        .join("");

      grid.querySelectorAll("[data-open-cat-proj]").forEach((el) => {
        const open = () => openProjectModal(el.dataset.openCatProj);
        el.addEventListener("click", open);
        if (el.getAttribute("role") === "button") {
          el.addEventListener("keydown", (e) => {
            if (e.key === "Enter" || e.key === " ") {
              e.preventDefault();
              open();
            }
          });
        }
      });
      grid.querySelectorAll("[data-open-blog-chip]").forEach((b) => {
        b.addEventListener("click", () => openBlogModal(b.dataset.openBlogChip));
      });

      if (moreWrap && moreBtn) {
        moreWrap.hidden = list.length <= limit;
        moreBtn.textContent = `Cargar más proyectos (${list.length - limit} restantes) ↓`;
      }
    };

    search?.addEventListener("input", () => { limit = 12; renderCatalog(); });
    statusSel?.addEventListener("change", () => { limit = 12; renderCatalog(); });
    modSel?.addEventListener("change", () => { limit = 12; renderCatalog(); });
    docsOnly?.addEventListener("change", () => { limit = 12; renderCatalog(); });
    moreBtn?.addEventListener("click", () => { limit += 15; renderCatalog(); });
    renderCatalog();

    // Biblioteca local de 32 PDFs
    const docsGrid = document.getElementById("docsLibraryGrid");
    const docsSearch = document.getElementById("docsSearchInput");
    const docsPills = document.getElementById("docsCollectionPills");
    const docsCount = document.getElementById("docsLibraryCount");
    const allDocs = DATA.documentsLibrary || [];
    let activeCollection = "all";

    if (docsGrid && docsPills) {
      const collections = ["all", ...Array.from(new Set(allDocs.map((d) => d.collection)))];
      docsPills.innerHTML = collections
        .map((col) => `<button type="button" class="pill-btn" data-doc-col="${esc(col)}" aria-pressed="${col === "all" ? "true" : "false"}">${esc(col === "all" ? `Todas (${allDocs.length})` : col)}</button>`)
        .join("");

      const renderDocs = () => {
        const q = norm(docsSearch?.value.trim() || "");
        const filtered = allDocs.filter((d) => {
          if (activeCollection !== "all" && d.collection !== activeCollection) return false;
          if (q && !norm(`${d.title} ${d.collection} ${d.filename} ${d.year}`).includes(q)) return false;
          return true;
        });
        if (docsCount) docsCount.textContent = `${filtered.length} documentos PDF locales disponibles`;
        docsGrid.innerHTML = filtered
          .map((d) => `<article class="doc-row-card">
            <div>
              <div class="card-meta-row">
                <span class="tag">${esc(d.collection)}</span>
                <span class="tag">${esc(d.year)}</span>
                <span class="tag">${esc(Math.round(d.sizeKb))} KB</span>
              </div>
              <h3>${esc(d.title)}</h3>
            </div>
            <div class="doc-row-actions">
              <span style="font-size:0.75rem; color:var(--ink-muted)">${esc(d.filename)}</span>
              <div style="display:flex; gap:0.45rem">
                <a class="btn btn-azul btn-sm" href="${esc(d.localUrl)}" target="_blank" rel="noopener noreferrer">Abrir PDF ↗</a>
                <a class="doc-chip" href="${esc(d.localUrl)}" download="${esc(d.filename)}">Descargar ↓</a>
              </div>
            </div>
          </article>`)
          .join("");
      };

      docsPills.querySelectorAll("[data-doc-col]").forEach((btn) => {
        btn.addEventListener("click", () => {
          activeCollection = btn.dataset.docCol;
          docsPills.querySelectorAll("[data-doc-col]").forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
          renderDocs();
        });
      });
      docsSearch?.addEventListener("input", renderDocs);
      renderDocs();
    }

    // Switcher Proyectos / Biblioteca PDF / Visualizador de proyectos
    const setProjectsViewTab = (mode) => {
      document.querySelectorAll("[data-projview-tab]").forEach((b) => {
        b.setAttribute("aria-selected", String(b.dataset.projviewTab === mode));
      });
      if (catalogPanel) catalogPanel.hidden = mode !== "catalog";
      if (docsPanel) docsPanel.hidden = mode !== "documents";
      if (svgPanel) svgPanel.hidden = mode !== "svg";
    };
    window._setProjectsViewTab = setProjectsViewTab;

    document.querySelectorAll("[data-projview-tab]").forEach((btn) => {
      btn.addEventListener("click", () => setProjectsViewTab(btn.dataset.projviewTab));
    });
  }

  /* ------------------------------------------------------------------------
     9. BLOG Y DESTACADOS MIGRADOS (CONTENIDO + LÓGICA DE FILTRADO)
     ------------------------------------------------------------------------ */
  function initBlogSection() {
    const hlWrap = document.getElementById("blogHighlightsRail");
    const grid = document.getElementById("blogGrid");
    const search = document.getElementById("blogSearchInput");
    const pdfOnly = document.getElementById("blogPdfOnlyToggle");
    const axisPills = document.getElementById("blogAxisPills");
    const countEl = document.getElementById("blogCount");
    const moreWrap = document.getElementById("blogMoreWrap");
    const moreBtn = document.getElementById("blogMoreBtn");
    if (!grid || !DATA.blog) return;

    if (hlWrap) {
      hlWrap.innerHTML = (DATA.blog.highlights || [])
        .map((h) => {
          const href = h.localPdf || h.externalUrl || "#blog-ciodd";
          const cta = h.localPdf ? "Abrir PDF local ↗" : h.externalUrl ? "Abrir recurso ↗" : "Ver detalle";
          return `<article class="highlight-card">
            <span class="tag">${esc(h.date)}</span>
            <h3>${esc(h.title)}</h3>
            ${h.summary ? `<p>${esc(h.summary)}</p>` : ""}
            <div class="hl-foot">
              <span>${h.localPdf ? "📄 Documento local" : "🌐 Plataforma"}</span>
              <a href="${esc(href)}" target="_blank" rel="noopener noreferrer" style="font-weight:700">${esc(cta)}</a>
            </div>
          </article>`;
        })
        .join("");
    }

    let activeAxis = "all";
    let limit = 9;
    const axes = ["all", ...(DATA.blog.axes || [])];

    if (axisPills) {
      axisPills.innerHTML = axes
        .map((ax) => `<button type="button" class="pill-btn" data-blog-axis="${esc(ax)}" aria-pressed="${ax === "all" ? "true" : "false"}">${esc(ax === "all" ? "Todos los temas" : ax)}</button>`)
        .join("");
      axisPills.querySelectorAll("[data-blog-axis]").forEach((btn) => {
        btn.addEventListener("click", () => {
          activeAxis = btn.dataset.blogAxis;
          limit = 9;
          axisPills.querySelectorAll("[data-blog-axis]").forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
          renderBlog();
        });
      });
    }

    const renderBlog = () => {
      const q = norm(search?.value.trim() || "");
      const onlyP = Boolean(pdfOnly?.checked);
      const list = (DATA.blog.posts || []).filter((p) => {
        if (activeAxis !== "all" && p.axis !== activeAxis) return false;
        if (onlyP && !(p.documents && p.documents.length)) return false;
        if (q) {
          const hay = norm(`${p.title} ${p.axis} ${p.researcher} ${p.author} ${p.excerpt} ${(p.tags || []).join(" ")}`);
          if (!hay.includes(q)) return false;
        }
        return true;
      });

      if (countEl) countEl.textContent = `${list.length} publicaciones encontradas`;
      if (!list.length) {
        grid.innerHTML = `<p style="grid-column:1/-1; color:var(--ink-muted)">No hay publicaciones que coincidan con el filtro seleccionado.</p>`;
        if (moreWrap) moreWrap.hidden = true;
        return;
      }

      grid.innerHTML = list
        .slice(0, limit)
        .map((p) => `<article class="blog-card">
          ${
            p.image
              ? `<div class="blog-card-media"><img src="${esc(p.image)}" alt="${esc(p.title)}" loading="lazy"></div>`
              : ""
          }
          <div class="blog-card-body">
            <div class="card-meta-row">
              <span class="tag tag-live">${esc(p.axis)}</span>
              <span class="tag">${esc(p.date)}</span>
              ${(p.documents || []).length ? `<span class="tag tag-result">📄 ${p.documents.length} PDF</span>` : ""}
            </div>
            <h3>${esc(p.title)}</h3>
            <p>${esc(p.excerpt)}</p>
            <div class="blog-card-foot">
              <span>${esc(p.researcher || p.author)}</span>
              <button type="button" class="link-btn" style="color:var(--ucr-azul); font-size:0.8rem" data-read-blog="${esc(p.id)}">Leer nota completa →</button>
            </div>
          </div>
        </article>`)
        .join("");

      grid.querySelectorAll("[data-read-blog]").forEach((b) => {
        b.addEventListener("click", () => openBlogModal(b.dataset.readBlog));
      });
      if (moreWrap && moreBtn) {
        moreWrap.hidden = list.length <= limit;
        moreBtn.textContent = `Ver las ${list.length - limit} publicaciones restantes ↓`;
      }
    };

    search?.addEventListener("input", () => { limit = 9; renderBlog(); });
    pdfOnly?.addEventListener("change", () => { limit = 9; renderBlog(); });
    moreBtn?.addEventListener("click", () => { limit = 999; renderBlog(); });
    renderBlog();
  }

  /* ------------------------------------------------------------------------
     10. NOSOTROS: ESTRUCTURA DEL OBSERVATORIO, EQUIPO, VALORES Y ALIANZAS
     ------------------------------------------------------------------------ */
  function initNosotrosSection() {
    const tabsWrap = document.getElementById("nosotrosTabs");
    const panel = document.getElementById("nosotrosPanel");
    if (!tabsWrap || !panel || !DATA.nosotros) return;

    const groups = DATA.nosotros.groups || [];
    const tabs = [
      ...groups.map((g) => ({ id: g.id, label: `${g.label} (${g.members.filter((m) => !m.isVacancy).length})` })),
      { id: "estructura", label: "Estructura, Misión y Valores" },
      { id: "alianzas", label: `Alianzas y Pasantías (${(DATA.nosotros.alliances || []).length})` }
    ];

    let activeTab = "investigadores";

    const renderTeamGroup = (group) => {
      const renderCards = (members) =>
        members
          .map((m) => `<article class="person-card${m.isVacancy ? " person-card-vacancy" : ""}">
            <div class="person-photo-wrap${m.isVacancy ? " person-photo-placeholder" : ""}">
              ${
                m.photo
                  ? `<img src="${esc(m.photo)}" alt="Fotografía de ${esc(m.name)}" loading="lazy">`
                  : `<div class="vacancy-badge" aria-hidden="true"><span>CIOdD · UCR</span><strong>Subdirección</strong><em>En proceso</em></div>`
              }
            </div>
            <div class="person-body">
              <h3>${esc(m.name)}</h3>
              <span class="person-role">${esc(m.role)}</span>
              ${m.period ? `<span class="person-meta"><strong>Periodo:</strong> ${esc(m.period)}</span>` : ""}
              ${m.specialty ? `<span class="person-meta"><strong>Especialidad:</strong> ${esc(m.specialty)}</span>` : ""}
              ${m.unit && group.id !== "exdirectores" ? `<span class="person-meta">${esc(m.unit)}</span>` : ""}
              ${m.email ? `<a class="person-email" href="mailto:${esc(m.email)}">${esc(m.email)}</a>` : ""}
            </div>
          </article>`)
          .join("");

      panel.innerHTML = `
        <div class="team-search-row">
          <p style="margin:0; font-size:0.9rem; color:var(--ink-muted)">${esc(group.description)}</p>
          <input id="teamSearchInput" class="filter-input" style="max-width:300px" type="search" placeholder="Filtrar por nombre o especialidad...">
        </div>
        <div id="teamCardsGrid" class="team-grid">${renderCards(group.members)}</div>
      `;

      document.getElementById("teamSearchInput")?.addEventListener("input", (e) => {
        const q = norm(e.target.value.trim());
        const filtered = group.members.filter((m) => !q || norm(`${m.name} ${m.role} ${m.specialty} ${m.unit}`).includes(q));
        const tg = document.getElementById("teamCardsGrid");
        if (tg) tg.innerHTML = filtered.length ? renderCards(filtered) : `<p style="grid-column:1/-1; color:var(--ink-muted)">Sin coincidencias.</p>`;
      });
    };

    const renderEstructura = () => {
      const id = DATA.nosotros.identity;
      const vals = DATA.nosotros.values || [];
      panel.innerHTML = `
        <div class="identity-grid">
          <article class="identity-card">
            <h3>Misión y Visión</h3>
            <p><strong>Misión:</strong> ${esc(id.mission)}</p>
            <p style="margin-bottom:0"><strong>Visión:</strong> ${esc(id.vision)}</p>
          </article>
          <article class="identity-card">
            <h3>Historia e Institucionalidad (${esc(id.founded)}–2026)</h3>
            ${id.history.map((p) => `<p>${esc(p)}</p>`).join("")}
            <p style="margin-bottom:0; font-size:0.82rem; color:var(--ink-muted)"><strong>Base normativa:</strong> ${esc(id.centerUpgrade)}</p>
          </article>
        </div>

        <article class="identity-card" style="margin-bottom:1.2rem">
          <h3>Objetivos y funciones sustantivas</h3>
          <ul>
            ${id.objectives.map((o) => `<li>${esc(o)}</li>`).join("")}
          </ul>
        </article>

        ${
          id.modalities
            ? `<div class="identity-grid">
                <article class="identity-card">
                  <h3>${esc(id.modalities.investigacion.title)}</h3>
                  <p>${esc(id.modalities.investigacion.intro)}</p>
                  <ul>
                    ${id.modalities.investigacion.items.map((it) => `<li><strong>${esc(it.name)}:</strong> ${esc(it.desc)}</li>`).join("")}
                  </ul>
                </article>
                <article class="identity-card">
                  <h3>${esc(id.modalities.accionSocial.title)}</h3>
                  <p>${esc(id.modalities.accionSocial.intro)}</p>
                  <ul>
                    ${id.modalities.accionSocial.items.map((it) => `<li><strong>${esc(it.name)}:</strong> ${esc(it.desc)}</li>`).join("")}
                  </ul>
                </article>
              </div>`
            : ""
        }

        <h3 style="margin:0 0 0.7rem; font-size:1.05rem; color:var(--ucr-marino)">Valores institucionales del CIOdD (7)</h3>
        <div class="values-grid">
          ${vals.map((v) => `<div class="value-card"><strong>${esc(v.title)}</strong><p>${esc(v.description)}</p></div>`).join("")}
        </div>

        <div class="organigrama-box">
          <div class="subhead-row">
            <h3>Organigrama oficial del CIOdD</h3>
            ${id.organigramaDesktop ? `<a class="btn btn-azul btn-sm" href="${esc(id.organigramaDesktop)}" target="_blank" rel="noopener noreferrer">Abrir SVG a pantalla completa ↗</a>` : ""}
          </div>
          ${id.organigramaDesktop ? `<img src="${esc(id.organigramaDesktop)}" alt="Organigrama institucional del Centro de Investigación Observatorio del Desarrollo de la UCR" loading="lazy">` : ""}
        </div>
      `;
    };

    const renderAlianzas = () => {
      const alls = DATA.nosotros.alliances || [];
      const intern = DATA.nosotros.internships || {};
      panel.innerHTML = `
        <div class="subhead-row">
          <h3>Organizaciones y unidades aliadas (${alls.length})</h3>
          <span class="muted-note">Redes universitarias, ministerios y cooperación internacional del CIOdD</span>
        </div>
        <div class="alliances-grid">
          ${alls
            .map((a) => `<a class="alliance-card" href="${esc(a.url)}" target="_blank" rel="noopener noreferrer">
              ${a.logo ? `<img src="${esc(a.logo)}" alt="Logo ${esc(a.name)}" loading="lazy">` : ""}
              <span>${esc(a.name)} ↗</span>
            </a>`)
            .join("")}
        </div>
        <article class="identity-card">
          <h3>Pasantías y Movilidad Académica en el CIOdD (OAICE · UCR)</h3>
          <p>Estudiantes de la UCR y personas estudiantes internacionales pueden gestionar pasantías y estancias de investigación mediante los convenios vigentes de la Oficina de Asuntos Internacionales y Cooperación Externa (OAICE).</p>
          <div style="display:flex; flex-wrap:wrap; gap:0.55rem">
            ${(intern.links || []).map((l) => `<a class="btn btn-azul btn-sm" href="${esc(l.url)}" target="_blank" rel="noopener noreferrer">${esc(l.label)} ↗</a>`).join("")}
          </div>
        </article>
      `;
    };

    const renderTab = () => {
      tabsWrap.innerHTML = tabs
        .map((t) => `<button type="button" class="pill-btn" role="tab" aria-selected="${t.id === activeTab ? "true" : "false"}" aria-pressed="${t.id === activeTab ? "true" : "false"}" data-nos-tab="${esc(t.id)}">${esc(t.label)}</button>`)
        .join("");
      tabsWrap.querySelectorAll("[data-nos-tab]").forEach((btn) => {
        btn.addEventListener("click", () => {
          activeTab = btn.dataset.nosTab;
          renderTab();
        });
      });

      if (activeTab === "estructura") renderEstructura();
      else if (activeTab === "alianzas") renderAlianzas();
      else {
        const g = groups.find((x) => x.id === activeTab) || groups[0];
        if (g) renderTeamGroup(g);
      }
    };

    renderTab();
  }

  /* ------------------------------------------------------------------------
     11. REDES SOCIALES OFICIALES, WHATSAPP, WAZE Y CONTACTO
     ------------------------------------------------------------------------ */
  function initSocials() {
    const socialGrid = document.getElementById("socialGrid");
    if (socialGrid) {
      socialGrid.innerHTML = DATA.socials
        .map((s) => {
          const ext = s.url.startsWith("http");
          return `<a class="social-circle-item" href="${esc(s.url)}"${ext ? ' target="_blank" rel="noopener noreferrer"' : ""} aria-label="${esc(s.name)} del CIOdD: ${esc(s.handle)}">
            <span class="social-circle">${OFFICIAL_ICONS[s.icon] || ""}</span>
            <strong>${esc(s.name)}</strong>
            <span>${esc(s.handle)}</span>
          </a>`;
        })
        .join("");
    }

    const footerIcons = document.getElementById("footerSocialIcons");
    if (footerIcons) {
      footerIcons.innerHTML = DATA.socials
        .filter((s) => s.icon !== "mail")
        .map((s) => `<a class="footer-circle-link" href="${esc(s.url)}" target="_blank" rel="noopener noreferrer" aria-label="${esc(s.name)} oficial del CIOdD" title="${esc(s.name)} (${esc(s.handle)})">
          ${OFFICIAL_ICONS[s.icon] || ""}
        </a>`)
        .join("");
    }

    const contactHub = document.getElementById("contactHub");
    const c = DATA.contact;
    if (contactHub && c) {
      contactHub.innerHTML = `
        <article class="contact-card">
          <h3>Directorio de contacto directo</h3>
          <ul class="contact-lines">
            <li>
              <strong>${esc(c.direccion.label)}</strong>
              <span><a href="mailto:${esc(c.direccion.email)}">${esc(c.direccion.email)}</a> · <a href="${esc(c.direccion.telHref)}">${esc(c.direccion.phone)}</a></span>
            </li>
            <li>
              <strong>${esc(c.administracion.label)} (${esc(c.administracion.person)})</strong>
              <span><a href="mailto:${esc(c.administracion.email)}">${esc(c.administracion.email)}</a> · <a href="${esc(c.administracion.telHref)}">${esc(c.administracion.phone)}</a></span>
            </li>
            <li>
              <strong>${esc(c.prensa.label)}</strong>
              <span><a href="mailto:${esc(c.prensa.email)}">${esc(c.prensa.email)}</a> · <a href="${esc(c.prensa.telHref)}">${esc(c.prensa.phone)}</a></span>
            </li>
          </ul>
          <div class="contact-actions">
            <a class="btn btn-whatsapp btn-sm" href="${esc(c.whatsapp.url)}" target="_blank" rel="noopener noreferrer">💬 Escribir por WhatsApp (${esc(c.whatsapp.display)}) ↗</a>
            <a class="btn btn-azul btn-sm" href="mailto:${esc(c.direccion.email)}">✉ Enviar correo</a>
          </div>
        </article>
        <article class="contact-card">
          <h3>Cómo llegar al Centro (Ubicación oficial)</h3>
          <p style="margin:0 0 0.7rem; font-size:0.9rem; color:var(--ink)">${esc(c.location.address)}</p>
          <p style="margin:0; font-size:0.8rem; color:var(--ink-muted)">Coordenadas GPS verificadas: ${esc(c.location.coords.lat)}, ${esc(c.location.coords.lng)}</p>
          <div class="contact-actions">
            <a class="btn btn-waze btn-sm" href="${esc(c.location.wazeUrl)}" target="_blank" rel="noopener noreferrer">🚗 Navegar con Waze ↗</a>
            <a class="btn btn-azul btn-sm" href="${esc(c.location.googleMapsUrl)}" target="_blank" rel="noopener noreferrer">📍 Abrir en Google Maps ↗</a>
          </div>
        </article>
      `;
    }
  }

  /* ------------------------------------------------------------------------
     11B. INFORMES POR AÑO Y VITRINA TEMÁTICA (ACELERADOS CON IA)
     ------------------------------------------------------------------------ */
  function fmtSize(kb) {
    if (!kb || kb <= 0) return "PDF";
    if (kb >= 1024) return `${(kb / 1024).toFixed(1)} MB`;
    return `${Math.round(kb)} KB`;
  }

  function openReportModal(reportId) {
    const showcase = DATA.reportsShowcase;
    const dlg = document.getElementById("reportDialog");
    if (!showcase || !dlg) return;
    const rep = (showcase.reports || []).find((r) => r.id === reportId);
    if (!rep) return;
    const themeObj = (showcase.themes || []).find((t) => t.id === rep.theme) || {
      name: rep.themeName,
      accent: "#005da4",
      accentSoft: "#e8f4fc",
      icon: "✦"
    };
    const relatedReports = (rep.related || [])
      .map((rid) => (showcase.reports || []).find((x) => x.id === rid))
      .filter(Boolean);

    document.getElementById("reportDialogTitle").textContent = rep.title;
    document.getElementById("reportDialogBody").innerHTML = `
      <div class="card-meta-row" style="margin-bottom:0.65rem; display:flex; flex-wrap:wrap; gap:0.4rem">
        <span class="report-tag report-tag-theme" style="--theme-accent:${esc(themeObj.accent)}; --theme-soft:${esc(themeObj.accentSoft)}">${esc(themeObj.icon)} ${esc(themeObj.name)}</span>
        <span class="report-tag">${esc(rep.docType)}</span>
        <span class="report-tag">Año ${esc(rep.year)}</span>
        ${rep.aiAccelerated ? `<span class="ia-spark-badge">✦ Acelerado con IA</span>` : ""}
        ${rep.status && rep.status !== "Publicado" ? `<span class="report-tag report-tag-status">${esc(rep.status)}</span>` : ""}
        ${rep.coedition ? `<span class="report-tag report-tag-coed">${esc(rep.coedition)}</span>` : ""}
      </div>

      ${rep.subtitle ? `<p style="margin:0 0 0.5rem; font-size:0.95rem; font-weight:700; color:var(--ink-muted)">${esc(rep.subtitle)}</p>` : ""}
      <p style="margin:0 0 0.55rem; font-size:0.84rem; color:var(--ink-muted)"><strong>Autoría:</strong> ${esc(rep.author)} · <strong>Corte:</strong> ${esc(rep.dateLabel)}</p>

      <div class="report-modal-highlight" style="border-left-color:${esc(themeObj.accent)}">
        <strong>Hallazgo clave:</strong> ${esc(rep.highlight)}
      </div>

      <div class="report-modal-specs">
        <div class="report-spec-box"><span>Código</span><strong>${esc(rep.code)}</strong></div>
        <div class="report-spec-box"><span>Extensión PDF</span><strong>${rep.pages ? `${esc(rep.pages)} págs.` : "PDF completo"}</strong></div>
        <div class="report-spec-box"><span>Tamaño</span><strong>${esc(fmtSize(rep.pdfSizeKb))}</strong></div>
        ${rep.tablesCount != null ? `<div class="report-spec-box"><span>Tablas y gráficos</span><strong>${esc(rep.tablesCount)} tbl · ${esc(rep.imagesCount || 0)} fig</strong></div>` : ""}
        ${rep.wordCount ? `<div class="report-spec-box"><span>Palabras</span><strong>${Number(rep.wordCount).toLocaleString("es-CR")}</strong></div>` : ""}
      </div>

      <h3 style="margin:0 0 0.45rem; font-size:0.98rem; color:var(--ucr-marino)">Resumen ejecutivo</h3>
      <p style="margin:0 0 1rem; font-size:0.9rem; line-height:1.58; color:var(--ink)">${esc(rep.summary)}</p>

      ${
        (rep.figures || []).length
          ? `<h3 style="margin:0 0 0.35rem; font-size:0.96rem; color:var(--ucr-marino)">Gráficos destacados del informe (${rep.figures.length})</h3>
             <div class="report-figures-grid">
               ${rep.figures
                 .map(
                   (fig, idx) => `<a class="report-figure-link" href="${esc(fig)}" target="_blank" rel="noopener noreferrer">
                     <img src="${esc(fig)}" alt="Gráfico ${idx + 1} de ${esc(rep.title)}" loading="lazy">
                     <span>Ver gráfico ${idx + 1} a tamaño completo ↗</span>
                   </a>`
                 )
                 .join("")}
             </div>`
          : ""
      }

      ${
        (rep.toc || []).length
          ? `<h3 style="margin:0 0 0.35rem; font-size:0.96rem; color:var(--ucr-marino)">Estructura de contenidos</h3>
             <ul class="report-toc-list">
               ${rep.toc.map((item) => `<li>${esc(item)}</li>`).join("")}
             </ul>`
          : ""
      }

      <div class="report-apa-box">
        <p><strong>Cita sugerida (APA 7):</strong> ${esc(rep.apaCitation)}</p>
        <button type="button" class="btn btn-ghost-light btn-sm" id="copyReportApaBtn">📋 Copiar cita APA</button>
      </div>

      ${
        relatedReports.length
          ? `<div style="margin:0.85rem 0">
               <h3 style="margin:0 0 0.45rem; font-size:0.92rem; color:var(--ucr-marino)">Informes relacionados de la serie</h3>
               <div style="display:flex; flex-wrap:wrap; gap:0.45rem">
                 ${relatedReports
                   .map((rel) => `<button type="button" class="pill-btn" data-jump-report="${esc(rel.id)}">${esc(rel.title.slice(0, 56))}${rel.title.length > 56 ? "…" : ""} →</button>`)
                   .join("")}
               </div>
             </div>`
          : ""
      }

      <div class="report-modal-cta">
        ${
          rep.pdfUrl
            ? `<a class="btn btn-azul" href="${esc(rep.pdfUrl)}" target="_blank" rel="noopener noreferrer">📄 Abrir / Descargar PDF (${esc(fmtSize(rep.pdfSizeKb))}) ↗</a>`
            : `<span class="muted-note">PDF en preparación editorial.</span>`
        }
        <button type="button" class="btn btn-ghost-light btn-sm" id="jumpReportThemeBtn">Explorar más de ${esc(themeObj.short)} (${esc(rep.year)}) →</button>
      </div>
    `;

    const copyBtn = document.getElementById("copyReportApaBtn");
    if (copyBtn) {
      copyBtn.addEventListener("click", async () => {
        try {
          await navigator.clipboard.writeText(rep.apaCitation);
          copyBtn.textContent = "✓ Cita copiada";
        } catch {
          copyBtn.textContent = "Seleccioná el texto arriba";
        }
        setTimeout(() => {
          copyBtn.textContent = "📋 Copiar cita APA";
        }, 2200);
      });
    }

    document.getElementById("jumpReportThemeBtn")?.addEventListener("click", () => {
      dlg.close();
      window._openReportsFilter?.(String(rep.year), rep.theme);
    });

    dlg.querySelectorAll("[data-jump-report]").forEach((btn) => {
      btn.addEventListener("click", () => openReportModal(btn.dataset.jumpReport));
    });

    if (!dlg.open && typeof dlg.showModal === "function") dlg.showModal();
  }

  function renderReportCardHtml(rep, themeMap, compact = false) {
    const t = themeMap[rep.theme] || { name: rep.themeName, short: rep.themeShort, accent: "#005da4", accentSoft: "#e8f4fc", icon: "✦" };
    const coverHtml = rep.coverImage
      ? `<img src="${esc(rep.coverImage)}" alt="Gráfico principal de ${esc(rep.title)}" loading="lazy">`
      : `<div class="report-cover-svg" style="--theme-accent:${esc(t.accent)}">
           <span class="cover-code">${esc(t.icon)} ${esc(rep.code)} · ${esc(rep.docType)}</span>
           <span class="cover-headline">${esc(rep.title)}</span>
         </div>`;

    const specs = [
      rep.pages ? `${rep.pages} págs.` : "PDF",
      fmtSize(rep.pdfSizeKb)
    ].join(" · ");

    return `
      <article class="report-card" style="--theme-accent:${esc(t.accent)}; --theme-soft:${esc(t.accentSoft)}">
        <div class="report-cover" data-open-report="${esc(rep.id)}" role="button" tabindex="0" aria-label="Ver ficha de ${esc(rep.title)}">
          ${coverHtml}
          <div class="report-cover-badges">
            <span class="report-pill-year">${esc(rep.year)}</span>
            ${rep.aiAccelerated ? `<span class="report-pill-ia">✦ Acelerado con IA</span>` : ""}
          </div>
        </div>
        <div class="report-body">
          <div class="report-meta-tags">
            <span class="report-tag report-tag-theme">${esc(t.icon)} ${esc(t.short)}</span>
            <span class="report-tag">${esc(rep.docType)}</span>
            ${!compact && rep.status && rep.status !== "Publicado" ? `<span class="report-tag report-tag-status">${esc(rep.status)}</span>` : ""}
            ${!compact && rep.coedition ? `<span class="report-tag report-tag-coed">UCR · UNED</span>` : ""}
          </div>
          <h3 class="report-title">
            <button type="button" data-open-report="${esc(rep.id)}">${esc(rep.title)}</button>
          </h3>
          <p class="report-highlight">${esc(rep.highlight)}</p>
          <div class="report-foot">
            <span class="report-specs">${esc(specs)}</span>
            <div class="report-actions">
              <button type="button" class="btn btn-ghost-light btn-sm" data-open-report="${esc(rep.id)}">Vista previa</button>
              ${rep.pdfUrl ? `<a class="btn btn-azul btn-sm" href="${esc(rep.pdfUrl)}" target="_blank" rel="noopener noreferrer" aria-label="Abrir PDF de ${esc(rep.title)}">PDF ↗</a>` : ""}
            </div>
          </div>
        </div>
      </article>
    `;
  }

  function initReportsShowcase() {
    const showcase = DATA.reportsShowcase;
    if (!showcase) return;

    const themes = showcase.themes || [];
    const themeMap = Object.fromEntries(themes.map((t) => [t.id, t]));
    const allReports = showcase.reports || [];
    const years = showcase.years || [];
    const latestYear = showcase.latestYear || years[0] || 2026;

    // 1. Bloque en portada: "Informes <año>"
    const homeTitle = document.getElementById("homeFeaturedReportsTitle");
    const homeSub = document.getElementById("homeFeaturedReportsSubtitle");
    const homeYears = document.getElementById("homeFeaturedYearLinks");
    const homeGrid = document.getElementById("homeFeaturedReportsGrid");

    if (homeTitle) {
      homeTitle.textContent = `Informes ${latestYear}`;
    }
    if (homeSub) {
      const latestStats = showcase.statsByYear?.[String(latestYear)] || {};
      const totalLatest = latestStats.total || allReports.filter((r) => r.year === latestYear).length;
      homeSub.innerHTML = `Selección de informes PDF de <strong>${esc(latestYear)}</strong> (${esc(totalLatest)} publicaciones en 6 temáticas; ${esc(latestStats.aiCount || showcase.latestAiTotal)} aceleradas con IA), organizados por año y temática.`;
    }
    if (homeYears) {
      homeYears.innerHTML = [
        ...years.map((y) => {
          const cnt = showcase.statsByYear?.[String(y)]?.total || 0;
          return `<button type="button" class="pill-btn year-jump-pill" data-home-year="${esc(y)}">${esc(y)} (${esc(cnt)}) →</button>`;
        }),
        `<button type="button" class="pill-btn year-jump-pill" data-home-year="all">Todos (${esc(allReports.length)}) →</button>`
      ].join("");

      homeYears.querySelectorAll("[data-home-year]").forEach((btn) => {
        btn.addEventListener("click", () => {
          window._openReportsFilter?.(btn.dataset.homeYear, "all");
        });
      });
    }
    if (homeGrid) {
      const featured = allReports
        .filter((r) => r.year === latestYear && r.featured)
        .slice(0, 8);
      const list = featured.length ? featured : allReports.filter((r) => r.year === latestYear).slice(0, 8);
      homeGrid.innerHTML = list.map((r) => renderReportCardHtml(r, themeMap, true)).join("");
      bindReportCardTriggers(homeGrid);
    }

    // 2. Vista dedicada: Informes por Año y Temática
    const yearTabsEl = document.getElementById("reportsYearTabs");
    const kpiEl = document.getElementById("reportsYearKpis");
    const methodBody = document.getElementById("reportsMethodologyBody");
    const themeRail = document.getElementById("reportsThemeRail");
    const activeThemeSummary = document.getElementById("reportsActiveThemeSummary");
    const searchInput = document.getElementById("reportsSearchInput");
    const typeSelect = document.getElementById("reportsTypeFilter");
    const aiOnlyToggle = document.getElementById("reportsAiOnlyToggle");
    const clearBtn = document.getElementById("reportsClearFiltersBtn");
    const countEl = document.getElementById("reportsCount");
    const contentEl = document.getElementById("reportsShowcaseContent");
    if (!yearTabsEl || !contentEl) return;

    if (methodBody && showcase.methodologyNote?.summary) {
      methodBody.textContent = showcase.methodologyNote.summary;
    }

    const docTypes = Array.from(new Set(allReports.map((r) => r.docType))).sort();
    if (typeSelect) {
      typeSelect.innerHTML =
        '<option value="all">Todas las tipologías</option>' +
        docTypes.map((dt) => `<option value="${esc(dt)}">${esc(dt)}</option>`).join("");
    }

    const state = {
      year: String(latestYear),
      theme: "all",
      mode: "vitrina",
      query: "",
      docType: "all",
      aiOnly: false
    };

    const getYearFiltered = () =>
      state.year === "all" ? allReports : allReports.filter((r) => String(r.year) === state.year);

    const getFiltered = () => {
      const q = norm(state.query.trim());
      return getYearFiltered().filter((r) => {
        if (state.theme !== "all" && r.theme !== state.theme) return false;
        if (state.docType !== "all" && r.docType !== state.docType) return false;
        if (state.aiOnly && !r.aiAccelerated) return false;
        if (q) {
          const hay = norm(`${r.code} ${r.title} ${r.subtitle} ${r.themeName} ${r.docType} ${r.highlight} ${r.summary} ${r.author} ${(r.keywords || []).join(" ")}`);
          if (!hay.includes(q)) return false;
        }
        return true;
      });
    };

    const renderYearTabs = () => {
      const items = [
        ...years.map((y) => ({ id: String(y), label: String(y), count: showcase.statsByYear?.[String(y)]?.total || 0 })),
        { id: "all", label: "Todos los años", count: allReports.length }
      ];
      yearTabsEl.innerHTML = items
        .map(
          (it) => `<button type="button" class="year-tab" role="tab" aria-selected="${it.id === state.year ? "true" : "false"}" aria-pressed="${it.id === state.year ? "true" : "false"}" data-year-tab="${esc(it.id)}">
            <span>${esc(it.label)}</span>
            <span class="year-tab-count">${esc(it.count)}</span>
          </button>`
        )
        .join("");

      yearTabsEl.querySelectorAll("[data-year-tab]").forEach((btn) => {
        btn.addEventListener("click", () => {
          state.year = btn.dataset.yearTab;
          renderAll();
        });
      });
    };

    const renderKpis = () => {
      if (!kpiEl) return;
      const inYear = getYearFiltered();
      const aiCount = inYear.filter((r) => r.aiAccelerated).length;
      const themesActive = new Set(inYear.map((r) => r.theme)).size;
      const tbls = inYear.reduce((s, r) => s + (r.tablesCount || 0), 0);
      const imgs = inYear.reduce((s, r) => s + (r.imagesCount || 0), 0);
      const label = state.year === "all" ? "Histórico" : `Año ${state.year}`;
      kpiEl.innerHTML = `
        <span><strong>${esc(inYear.length)}</strong> informes PDF (${esc(label)})</span>
        ${aiCount ? `<span><strong>${esc(aiCount)}</strong> acelerados con IA</span>` : ""}
        <span><strong>${esc(themesActive)}</strong> temáticas</span>
        ${tbls ? `<span><strong>${esc(tbls)}</strong> tablas · <strong>${esc(imgs)}</strong> gráficos</span>` : ""}
      `;
    };

    const renderThemeRail = () => {
      if (!themeRail) return;
      const inYear = getYearFiltered();
      const counts = {};
      inYear.forEach((r) => {
        counts[r.theme] = (counts[r.theme] || 0) + 1;
      });

      const allTab = `
        <button type="button" class="theme-menu-item" role="tab" data-theme-tile="all" aria-selected="${state.theme === "all" ? "true" : "false"}">
          <span class="theme-menu-dot" style="background:var(--ucr-azul)" aria-hidden="true"></span>
          <span class="theme-menu-name">Todas las temáticas</span>
          <span class="theme-menu-count">${esc(inYear.length)}</span>
        </button>
      `;

      const themeTabs = themes
        .map((t) => {
          const cnt = counts[t.id] || 0;
          const active = state.theme === t.id;
          return `
            <button type="button" class="theme-menu-item" role="tab" style="--theme-accent:${esc(t.accent)}; --theme-soft:${esc(t.accentSoft)}" data-theme-tile="${esc(t.id)}" aria-selected="${active ? "true" : "false"}">
              <span class="theme-menu-icon" aria-hidden="true">${esc(t.icon)}</span>
              <span class="theme-menu-name">${esc(t.short)}</span>
              <span class="theme-menu-count">${esc(cnt)}</span>
            </button>
          `;
        })
        .join("");

      themeRail.innerHTML = allTab + themeTabs;

      if (activeThemeSummary) {
        if (state.theme !== "all") {
          const cur = themeMap[state.theme];
          if (cur) {
            activeThemeSummary.hidden = false;
            activeThemeSummary.style.setProperty("--theme-accent", cur.accent);
            activeThemeSummary.innerHTML = `
              <span><strong>${esc(cur.icon)} ${esc(cur.name)}:</strong> ${esc(cur.description)}</span>
              <button type="button" class="link-btn" id="inlineResetThemeBtn">Ver todas</button>
            `;
            document.getElementById("inlineResetThemeBtn")?.addEventListener("click", () => {
              state.theme = "all";
              renderAll();
            });
          }
        } else {
          activeThemeSummary.hidden = true;
          activeThemeSummary.innerHTML = "";
        }
      }

      themeRail.querySelectorAll("[data-theme-tile]").forEach((btn) => {
        btn.addEventListener("click", () => {
          const id = btn.dataset.themeTile;
          state.theme = id === "all" ? "all" : state.theme === id ? "all" : id;
          renderAll();
        });
      });
    };

    const renderContent = () => {
      const list = getFiltered();
      const hasActiveFilters =
        state.theme !== "all" || state.docType !== "all" || state.aiOnly || state.query.trim().length > 0;
      if (clearBtn) clearBtn.hidden = !hasActiveFilters;

      if (countEl) {
        const yrLabel = state.year === "all" ? "todos los años" : `el año ${state.year}`;
        countEl.textContent = `Mostrando ${list.length} de ${getYearFiltered().length} informes PDF en ${yrLabel}.`;
      }

      if (!list.length) {
        contentEl.innerHTML = `
          <div class="empty-showcase">
            <p style="margin:0 0 0.7rem"><strong>No hay informes que coincidan con los filtros seleccionados.</strong></p>
            <button type="button" class="btn btn-azul btn-sm" id="emptyResetReportsBtn">Restablecer filtros</button>
          </div>
        `;
        document.getElementById("emptyResetReportsBtn")?.addEventListener("click", resetFilters);
        return;
      }

      if (state.mode === "catalogo" || state.theme !== "all") {
        contentEl.innerHTML = `<div class="reports-grid">${list.map((r) => renderReportCardHtml(r, themeMap)).join("")}</div>`;
        bindReportCardTriggers(contentEl);
        return;
      }

      // Modo Agrupado por Temática (cuando se muestran todas las temáticas)
      const shelvesHtml = themes
        .map((t) => {
          const inTheme = list.filter((r) => r.theme === t.id);
          if (!inTheme.length) return "";
          return `
            <section class="theme-shelf" aria-labelledby="shelf-${esc(t.id)}">
              <div class="theme-shelf-head" style="--theme-accent:${esc(t.accent)}; --theme-soft:${esc(t.accentSoft)}">
                <div>
                  <h2 id="shelf-${esc(t.id)}"><span aria-hidden="true">${esc(t.icon)}</span> ${esc(t.name)}</h2>
                  <p>${esc(t.description)}</p>
                </div>
                <span class="theme-shelf-badge">${esc(inTheme.length)} ${inTheme.length === 1 ? "informe PDF" : "informes PDF"}</span>
              </div>
              <div class="reports-grid">
                ${inTheme.map((r) => renderReportCardHtml(r, themeMap)).join("")}
              </div>
            </section>
          `;
        })
        .join("");

      contentEl.innerHTML = shelvesHtml;
      bindReportCardTriggers(contentEl);
    };

    const resetFilters = () => {
      state.theme = "all";
      state.docType = "all";
      state.aiOnly = false;
      state.query = "";
      if (searchInput) searchInput.value = "";
      if (typeSelect) typeSelect.value = "all";
      if (aiOnlyToggle) aiOnlyToggle.checked = false;
      renderAll();
    };

    const renderAll = () => {
      renderYearTabs();
      renderKpis();
      renderThemeRail();
      renderContent();
    };

    document.querySelectorAll("[data-repview-mode]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.mode = btn.dataset.repviewMode;
        document.querySelectorAll("[data-repview-mode]").forEach((b) => {
          b.setAttribute("aria-selected", String(b.dataset.repviewMode === state.mode));
        });
        renderContent();
      });
    });

    clearBtn?.addEventListener("click", resetFilters);
    searchInput?.addEventListener("input", () => {
      state.query = searchInput.value;
      renderContent();
    });
    typeSelect?.addEventListener("change", () => {
      state.docType = typeSelect.value;
      renderContent();
    });
    aiOnlyToggle?.addEventListener("change", () => {
      state.aiOnly = aiOnlyToggle.checked;
      renderContent();
    });

    window._openReportsFilter = (yr, themeId = "all") => {
      if (yr) state.year = String(yr);
      state.theme = themeId || "all";
      renderAll();
      navigateToView("informes");
    };

    renderAll();
  }

  function bindReportCardTriggers(container) {
    container.querySelectorAll("[data-open-report]").forEach((el) => {
      const open = () => openReportModal(el.dataset.openReport);
      el.addEventListener("click", open);
      if (el.getAttribute("role") === "button") {
        el.addEventListener("keydown", (e) => {
          if (e.key === "Enter" || e.key === " ") {
            e.preventDefault();
            open();
          }
        });
      }
    });
  }

  /* ------------------------------------------------------------------------
     12. Paleta de Accesos Rápidos (⌘K) y Archivo Histórico (153 proyectos)
     ------------------------------------------------------------------------ */
  function initModalsData() {
    const cmdInput = document.getElementById("cmdSearchInput");
    const cmdList = document.getElementById("cmdResults");
    if (cmdInput && cmdList) {
      const shortcuts = [
        { tag: "Inicio", title: "Buscador del portal · Mapa de Costa Rica", url: "#inicio" },
        { tag: `Informes ${DATA.meta.latestReportsYear || 2026}`, title: `Informes por año y temática (${DATA.reportsShowcase?.statsByYear?.[String(DATA.meta.latestReportsYear || 2026)]?.total || 43} informes en ${DATA.meta.latestReportsYear || 2026})`, url: "#informes" },
        { tag: "Proyectos", title: `Explorador de proyectos (${DATA.meta.catalogTotal}) y Biblioteca PDF (${DATA.meta.documentsTotal})`, url: "#proyectos" },
        { tag: "Visualizador", title: "Visualizador de proyectos (Mapa radial, Flujo y Cronograma)", url: "#investigacion-viva" },
        { tag: "Observatorios", title: "Red de Observatorios y Proyectos por Temas", url: "#observatorios" },
        { tag: "Datos 60s", title: "Datos en 60 segundos: resultados accesibles", url: "#datos-60s" },
        { tag: "Blog", title: `Blog y Sala de Prensa (${DATA.meta.blogTotal} notas)`, url: "#blog" },
        { tag: "Nosotros", title: "Estructura del Observatorio, Investigadores(as), Valores y Alianzas", url: "#nosotros" },
        { tag: "Contacto", title: "WhatsApp, Waze, teléfonos y redes sociales oficiales", url: "#contacto" },
        { tag: "Accesibilidad", title: "Declaración de Accesibilidad (CI-ACP-L01 · WCAG 2.2 AA)", dialogId: "accessibilityDialog" },
        ...(DATA.reportsShowcase?.reports || []).map((r) => ({ tag: `${r.year} · ${r.themeShort}`, title: r.title, reportId: r.id })),
        ...(DATA.projectsCatalog || []).slice(0, 30).map((p) => ({ tag: p.code, title: p.title, projCode: p.id })),
        ...(DATA.blog?.posts || []).slice(0, 12).map((b) => ({ tag: `Blog ${b.date}`, title: b.title, blogId: b.id })),
        ...(DATA.documentsLibrary || []).slice(0, 12).map((d) => ({ tag: `PDF ${d.year}`, title: d.title, url: d.localUrl }))
      ];

      const renderCmd = () => {
        const q = norm(cmdInput.value.trim());
        const hits = q ? shortcuts.filter((x) => norm(`${x.tag} ${x.title}`).includes(q)).slice(0, 12) : shortcuts.slice(0, 9);
        cmdList.innerHTML = hits
          .map((h) => {
            if (h.dialogId) {
              return `<li><button type="button" class="quick-item" data-cmd-dialog="${esc(h.dialogId)}"><strong>♿ ${esc(h.title)}</strong><span>${esc(h.tag)} →</span></button></li>`;
            }
            if (h.reportId) {
              return `<li><button type="button" class="quick-item" data-cmd-report="${esc(h.reportId)}"><strong>✦ ${esc(h.title)}</strong><span>${esc(h.tag)} · Ver ficha y PDF →</span></button></li>`;
            }
            if (h.projCode) {
              return `<li><button type="button" class="quick-item" data-cmd-proj="${esc(h.projCode)}"><strong>${esc(h.tag)} · ${esc(h.title)}</strong><span>Ver ficha y documentos →</span></button></li>`;
            }
            if (h.blogId) {
              return `<li><button type="button" class="quick-item" data-cmd-blog="${esc(h.blogId)}"><strong>${esc(h.title)}</strong><span>${esc(h.tag)} →</span></button></li>`;
            }
            const ext = h.url.startsWith("http") || h.url.endsWith(".pdf");
            return `<li><a class="quick-item" href="${esc(h.url)}"${ext ? ' target="_blank" rel="noopener noreferrer"' : ' data-cmd-close'}><strong>${esc(h.title)}</strong><span>${esc(h.tag)}${ext ? " ↗" : " →"}</span></a></li>`;
          })
          .join("");
        cmdList.querySelectorAll("[data-cmd-dialog]").forEach((b) => b.addEventListener("click", () => { document.getElementById("commandDialog")?.close(); document.getElementById(b.dataset.cmdDialog)?.showModal(); }));
        cmdList.querySelectorAll("[data-cmd-report]").forEach((b) => b.addEventListener("click", () => { document.getElementById("commandDialog")?.close(); openReportModal(b.dataset.cmdReport); }));
        cmdList.querySelectorAll("[data-cmd-proj]").forEach((b) => b.addEventListener("click", () => { document.getElementById("commandDialog")?.close(); openProjectModal(b.dataset.cmdProj); }));
        cmdList.querySelectorAll("[data-cmd-blog]").forEach((b) => b.addEventListener("click", () => { document.getElementById("commandDialog")?.close(); openBlogModal(b.dataset.cmdBlog); }));
        cmdList.querySelectorAll("[data-cmd-close]").forEach((a) => a.addEventListener("click", () => document.getElementById("commandDialog")?.close()));
      };
      cmdInput.addEventListener("input", renderCmd);
      renderCmd();
    }

    const histBody = document.getElementById("historicalTableBody");
    const histSearch = document.getElementById("historicalSearch");
    const histCount = document.getElementById("historicalCount");
    if (histBody && histSearch) {
      const renderHist = () => {
        const q = norm(histSearch.value.trim());
        const rows = DATA.historicalResearch.filter((r) => !q || norm(`${r.code} ${r.title} ${r.theme} ${r.year}`).includes(q)).sort((a, b) => (b.year || 0) - (a.year || 0));
        histCount.textContent = `Mostrando ${rows.length} de ${DATA.historicalResearch.length} registros históricos (2001–2027).`;
        histBody.innerHTML = rows.map((r) => `<tr><td><strong>${esc(r.code)}</strong></td><td>${esc(r.year || "—")}</td><td>${esc(r.title)}</td><td>${esc(r.state)}</td></tr>`).join("");
      };
      histSearch.addEventListener("input", renderHist);
      renderHist();
    }
  }

  initAccessibilityAndNav();
  initAiCopilot();
  initCostaRicaSvgMap();
  initReportsShowcase();
  initResearchVizExplorer();
  initProjectsAndDocuments();
  initVisualStoriesSvg();
  initNeuralNetworkSvg();
  initBlogSection();
  initNosotrosSection();
  initSocials();
  initModalsData();
  initViewRouter();
})();
