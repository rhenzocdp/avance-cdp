# avance-cdp — Newen Antu · Tablero de Obra

Visor web de avance y planificación (Last Planner) de CNT Newen Antu, Constructora Don Pedro.
Publicado en https://newenantu.netlify.app (Netlify publica la carpeta `web/` en cada push a `main`).

## Estructura
- `web/` sitio estático (sin build): index, plan (PAC semanal, filtros supervisor/subcontrato, tramos OG/TERM/URB),
  subcontratos (programa OG por subcontrato, filtro de semana), obra_gruesa, cierres, terminaciones; `datos.js` (SCRIPT_URL), `estilo.css`.
- `script/Codigo.gs` Apps Script de la planilla "Pizarra Programación Intermedia - Newen Antu"
  (ID 1H2MPUVoWukJV_WL64qLxy5gft0oH5EsMMHqDOgI4tV8). Lee PIZARRA, PROJECT OG, CONFIG APP y la curva de la planilla de avances.
  `calcularPlan()` es pura y se prueba con node (`module.exports`). Si cambia, el usuario debe pegarlo y publicar "Nueva versión".
- `web/modelo3d.html` (03-12-2026) modelo 3D de avance de obra gruesa: torres desde los IFC estructurales (geometría en `web/modelo3d.json`,
  generada en el repo sgc-cdp con `herramientas/modelo3d/build_modelo3d.py`), unidades EMP/FUND/MURO/LOSA por piso y ciclo (C1 = mitad +x
  de la planta = oriente, C2 = poniente) con los códigos de PROJECT OG. Vistas: Real (estado de la pizarra), Programa (fechas de PROJECT OG
  por semana) y Desviación (real vs. programa al corte). Lo no iniciado queda translúcido. three.js r128 por CDN.
  Capas combinables (botones, todas a la vez): Obra gruesa (pizarra), Cierres y EIFS, Terminaciones (D1–D4 = deptos x01–x04, como en la
  planta del módulo) y Urbanización; anidadas (cierres dentro de la estructura, terminaciones más adentro) y las exteriores se vuelven
  translúcidas cuando hay capas interiores activas. El toque elige el elemento con avance más cercano. ☁ (sync.js) también en portada y modelo.
- **Avance compartido (03-12-2026)** `web/sync.js`: Cierres (`CIE`), Terminaciones (`TERM`) y Urbanización (`URB`) ya no quedan solo en el
  navegador: cada tarea (objeto con `progress` o `pct`) se guarda en la hoja «AVANCE MODULOS» (modulo | ruta | estado | fecha | usuario)
  vía `doPost` y se lee en `doGet` como `datos.modulos`. Escribir exige «Clave edición» en CONFIG APP (el parser la omite: no sale en el visor).
  Primer uso en cada equipo: lo local con avance gana sobre una tarea en cero en la planilla (traspaso).
- `web/urbanizacion.html` + `web/urbanizacion.json`: partidas del Plan Maestro (PROGRAMA NEWEN ANTU rev 1.1, cap. 3.1 AS, 3.2 AP, 3.3 ALL,
  3.4 PAV; 473 partidas) enlazadas a los tramos/cámaras de `web/tramos/NA_*.json` (tramificado de la app SGC) por
  `herramientas/urb_plan.py` (fuente `herramientas/plan_maestro_urb.json`, extraído del .mpp con MPXJ). Pavimentación del plan va por pasaje,
  sin enlace a tramos; algunos nudos AP del plan no calzan con los del plano.
- `herramientas/generar_pdf.py` PDF del PAC o del programa por subcontrato desde un JSON de datos (Playwright).

## Reglas
- Editar en el lugar con cambios mínimos; no reescribir módulos completos (obra_gruesa/cierres/terminaciones tienen planos CAD grandes).
- Tema (25-12-2026, Rhenzo): **parte siempre en día con la paleta institucional CDP** (azul #0B2B5C, rojo #C00000); la noche es el grafito + ámbar original.
  Botón redondo de 36 px a la derecha del encabezado, a media altura (Rhenzo, 25-12-2026; `web/tema.js`, se recuerda por equipo en `cdp_tema`; desde la intranet llega `?tema=claro|oscuro`). El CSS de las páginas se
  escribe en oscuro y `python3 herramientas/tema_dia.py` genera `web/tema.css` (correrlo después de tocar cualquier CSS; ajustes a mano en `web/tema_ajustes.css`).
  Planos CAD, 3D y encabezados de módulo siguen oscuros de día.
- Plan de ataque T5 → T1 → T2 → T4 → T3. Supervisor Ignacio Fuentes. Semana viernes a jueves, corte jueves.
- Probar en local (python3 -m http.server dentro de web/) antes de hacer push. Commits en español.
