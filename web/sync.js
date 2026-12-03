/* Newen Antu · Tablero de Obra — avance compartido de Cierres, Terminaciones y Urbanización (03-12-2026)
 * Antes cada módulo guardaba solo en el navegador. Ahora cada tarea se guarda también en la hoja «AVANCE MODULOS»
 * de la planilla de la pizarra (Codigo.gs → doPost) y se lee al abrir (doGet → datos.modulos).
 * Una «tarea» es cualquier objeto con «progress» o «pct» dentro del projectData del módulo; su ruta es la cadena de claves
 * (ej. «T5/1/D2/A3»). Guarda solo lo que cambió y, si dos equipos editan, gana el último que guardó esa tarea.
 * Escribir requiere la «Clave edición» de CONFIG APP (se pide una vez por equipo, tocando el indicador ☁).
 */
const NA_SYNC = (() => {
  const K_CLAVE = 'NA_CLAVE_EDICION', K_USU = 'NA_USUARIO';
  const sincro = {}, pend = {}, timers = {};
  let servidor = null, chip = null, estadoTxt = '';
  const ls = { get: k => { try { return localStorage.getItem(k); } catch (e) { return null; } }, set: (k, v) => { try { localStorage.setItem(k, v); } catch (e) {} } };
  const vacia = v => !v || (!(Number(v.progress) > 0) && !(Number(v.pct) > 0) && !v.pac);
  const esTarea = v => v && typeof v === 'object' && !Array.isArray(v) && ('progress' in v || 'pct' in v);
  function aplanar(o, base, out) {
    out = out || {};
    Object.keys(o || {}).forEach(k => { const v = o[k], r = base ? base + '/' + k : k;
      if (esTarea(v)) out[r] = v; else if (v && typeof v === 'object' && !Array.isArray(v)) aplanar(v, r, out); });
    return out;
  }
  function fijar(o, ruta, val) {
    const p = ruta.split('/'); let x = o;
    for (let i = 0; i < p.length - 1; i++) { if (!x[p[i]] || typeof x[p[i]] !== 'object') x[p[i]] = {}; x = x[p[i]]; }
    const h = p[p.length - 1]; x[h] = Object.assign(x[h] && typeof x[h] === 'object' ? x[h] : {}, val);
  }
  function pintar(t, tipo) {
    estadoTxt = t;
    if (!chip) {
      chip = document.createElement('button');
      chip.type = 'button';
      chip.style.cssText = 'position:fixed;left:12px;bottom:12px;z-index:300;font:600 12px Segoe UI,system-ui,sans-serif;padding:7px 11px;border-radius:99px;border:1px solid #30353c;background:#1a1d21;color:#9aa1aa;cursor:pointer;max-width:80vw;text-align:left';
      chip.title = 'Avance compartido: toca para ingresar la clave de edición';
      chip.onclick = pedirClave;
      document.body.appendChild(chip);
    }
    chip.textContent = '☁ ' + t;
    chip.style.color = tipo === 'ok' ? '#c8f0d6' : tipo === 'aviso' ? '#fcd385' : tipo === 'error' ? '#f4a19c' : '#9aa1aa';
    chip.style.borderColor = tipo === 'ok' ? '#2f6b47' : tipo === 'aviso' ? '#b8740a' : tipo === 'error' ? '#8b2f2a' : '#30353c';
  }
  function pedirClave() {
    const c = prompt('Clave de edición del tablero (está en la hoja CONFIG APP de la pizarra).\nSin clave, los cambios quedan solo en este equipo.', ls.get(K_CLAVE) || '');
    if (c === null) return;
    ls.set(K_CLAVE, c.trim());
    const u = prompt('Tu nombre (queda registrado junto a cada cambio):', ls.get(K_USU) || '');
    if (u !== null) ls.set(K_USU, u.trim());
    Object.keys(pend).forEach(m => programar(m, pend[m], 10));
    if (!Object.keys(pend).length) pintar(estadoTxt || 'Listo', 'ok');
  }
  async function leerServidor() {
    if (servidor) return servidor;
    if (!SCRIPT_URL) throw new Error('Sin conexión configurada');
    const r = await fetch(SCRIPT_URL, { cache: 'no-store' }), d = await r.json();
    if (!d.ok) throw new Error(d.error || 'Respuesta sin datos');
    servidor = d; return d;
  }
  /** Trae el avance guardado y lo aplica sobre projectData. Devuelve cuántas tareas cambió. */
  async function cargar(modulo, obj) {
    pend[modulo] = obj;
    pintar('Conectando…');
    let d;
    try { d = await leerServidor(); } catch (e) { pintar('Sin conexión: cambios solo en este equipo', 'aviso'); return 0; }
    if (!('modulos' in d)) { pintar('Falta actualizar el script de la planilla: cambios solo en este equipo', 'aviso'); return 0; }
    const srv = (d.modulos || {})[modulo] || {}, local = aplanar(obj);
    let n = 0;
    sincro[modulo] = {};
    Object.keys(srv).forEach(r => {
      const v = srv[r], j = JSON.stringify(v);
      sincro[modulo][r] = j;
      // Traspaso: si la planilla solo tiene la tarea en cero y este equipo tiene avance, gana este equipo (se sube después)
      if (local[r] && vacia(v) && !vacia(local[r])) return;
      if (!local[r] || JSON.stringify(Object.assign({}, local[r], v)) !== JSON.stringify(local[r])) { fijar(obj, r, v); n++; }
    });
    pintar('Avance compartido al día', 'ok');
    programar(modulo, obj, 500);           // sube lo que solo existía en este equipo (traspaso inicial)
    return n;
  }
  function programar(modulo, obj, ms) {
    pend[modulo] = obj;
    clearTimeout(timers[modulo]);
    timers[modulo] = setTimeout(() => subir(modulo), ms == null ? 1500 : ms);
  }
  async function subir(modulo) {
    if (!sincro[modulo]) return;                                // aún no se leyó el servidor
    const obj = pend[modulo], plano = aplanar(obj), cambios = {};
    Object.keys(plano).forEach(r => { const j = JSON.stringify(plano[r]); if (sincro[modulo][r] !== j) cambios[r] = plano[r]; });
    const n = Object.keys(cambios).length;
    if (!n) return;
    const clave = ls.get(K_CLAVE);
    if (!clave) { pintar(`${n} cambio(s) solo en este equipo · toca para ingresar la clave`, 'aviso'); return; }
    pintar(`Guardando ${n} cambio(s)…`);
    try {
      const r = await fetch(SCRIPT_URL, { method: 'POST', body: JSON.stringify({ clave, modulo, cambios, usuario: ls.get(K_USU) || '' }) });
      const d = await r.json();
      if (!d.ok) throw new Error(d.error || 'No se pudo guardar');
      Object.keys(cambios).forEach(k => { sincro[modulo][k] = JSON.stringify(cambios[k]); });
      pintar('Guardado en la planilla · ' + new Date().toLocaleTimeString('es-CL', { hour: '2-digit', minute: '2-digit' }), 'ok');
    } catch (e) {
      pintar(String(e.message || e) + ' · toca para revisar la clave', 'error');
      if (/clave/i.test(String(e.message))) ls.set(K_CLAVE, '');
    }
  }
  /** Llamar después de cada cambio (en saveData del módulo). */
  function guardar(modulo, obj) { programar(modulo, obj); }
  /** Muestra el indicador ☁ en páginas que no editan (portada, modelo 3D) para poder ingresar la clave desde ahí. */
  function mostrar() { const c = ls.get(K_CLAVE); pintar(c ? 'Clave de edición ingresada en este equipo' : 'Sin clave de edición · toca para ingresarla', c ? 'ok' : 'aviso'); }
  return { cargar, guardar, aplanar, mostrar };
})();
