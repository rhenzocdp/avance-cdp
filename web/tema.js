/* Tema día / noche del Tablero de Obra. Parte siempre en día (paleta CDP); la noche es el grafito y ámbar original.
 * Se recuerda por equipo. Al entrar desde la intranet se usa el tema elegido allá (?tema=claro|oscuro). */
(() => {
  const K = 'cdp_tema', raiz = document.documentElement;
  const poner = t => { const n = t === 'oscuro' ? 'oscuro' : 'claro'; raiz.classList.toggle('dia', n === 'claro'); try { localStorage.setItem(K, n); } catch (e) {} };
  raiz.dataset.pag = (location.pathname.split('/').pop() || 'index').replace(/\.html$/, '') || 'index';
  let t = new URLSearchParams(location.search).get('tema');
  if (t !== 'claro' && t !== 'oscuro') { try { t = localStorage.getItem(K); } catch (e) {} }
  poner(t);
  addEventListener('storage', e => { if (e.key === K) poner(e.newValue); });
  addEventListener('DOMContentLoaded', () => {
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'btema'; b.title = 'Día / noche'; b.setAttribute('aria-label', 'Cambiar entre modo día y modo noche');
    b.innerHTML = '<svg class="lu" viewBox="0 0 24 24"><path d="M20 14.5A8.3 8.3 0 0 1 9.5 4 8.3 8.3 0 1 0 20 14.5z"/></svg><svg class="so" viewBox="0 0 24 24"><circle cx="12" cy="12" r="4"/><path d="M12 3v2M12 19v2M3 12h2M19 12h2M5.6 5.6 7 7M17 17l1.4 1.4M5.600 18.400 7 17M17 7l1.400-1.400"/></svg>';
    b.onclick = () => poner(raiz.classList.contains('dia') ? 'oscuro' : 'claro');
    (document.querySelector('body>header') || document.body).appendChild(b);
  });
})();
