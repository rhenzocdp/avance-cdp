"""Genera web/tema.css: el modo día (paleta institucional CDP) del Tablero de Obra.
Las páginas se escriben en oscuro, como siempre; este script lee su CSS y escribe las reglas equivalentes de día.
Uso, después de tocar cualquier CSS:  python3 herramientas/tema_dia.py
Quedan oscuras también de día (FIJOS): encabezados de módulo, planos CAD, 3D y portada de carga. La hoja del PAC ya es blanca."""
import re, pathlib, colorsys
WEB = pathlib.Path(__file__).resolve().parent.parent / 'web'
PAG = ['index', 'plan', 'subcontratos', 'urbanizacion', 'modelo3d', 'obra_gruesa', 'cierres', 'terminaciones']
FIJOS = {'*': r'\.papel|#splash|\.sol(?![-\w])|\.modal-backdrop$|\.pac-modal-overlay|\.logo|@|\.pac-sheet|\.pac-table|\.pac-meta|\.pac-header|\.pac-strip|\.pac-sign|\.sem-|gradient-bar|\.layer-swatch',
         'obra_gruesa': r'^header|\.brand|\.title-block|\.btn-portal|\.quick|\.action-buttons|\.btn-action|\.btn-pac|\.btn-clear|\.canvas|\.cad|\.svg|\bsvg\b|\.poly|\.axis|\.viewer|\.hud|\.gradient-pill',
         'cierres': r'^header|\.header|\.project-title|\.btn-portal|\.kpi|\.canvas|\.legend|\.cad|\.svg|\bsvg\b|\.poly|\.room|-text\b',
         'terminaciones': r'^header|\.brand|\.project-titles|\.btn-portal|\.global-kpis|\.kpi|\.floor-banner|\.legend|\.gradient|\.canvas|\.cad|\.svg|\bsvg\b|\.poly|\.room|-text\b',
         'urbanizacion': r'\.plano (svg|\.(fondo|tr|pt|sel))', 'modelo3d': r'#cv|\.escena$|\.tip|\.msg'}
PROPS = ('color', 'background', 'background-color', 'border', 'border-color', 'border-top', 'border-bottom', 'border-left', 'border-right',
         'border-bottom-color', 'border-top-color', 'border-left-color', 'box-shadow', 'accent-color', 'outline', 'scrollbar-color')
AZUL, AZUL3, TX, TX2, LN = '#0B2B5C', '#1D4E95', '#1A2433', '#55627A', '#D5DEEA'
COL = re.compile(r'#[0-9a-fA-F]{3,8}\b|rgba?\([^)]*\)')

def rgba(c):
    if c[0] == '#':
        h = c[1:]; h = ''.join(x * 2 for x in h) if len(h) in (3, 4) else h
        return [int(h[i:i + 2], 16) for i in (0, 2, 4)] + [int(h[6:8], 16) / 255 if len(h) == 8 else 1]
    v = [float(x) for x in re.findall(r'[\d.]+', c)]; return v[:3] + [v[3] if len(v) > 3 else 1]

def tipo(c):
    r, g, b, a = rgba(c); h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255); h *= 360
    if s > .55 and 28 <= h <= 48 and v > .6: return 'ambar', v, a
    if s > .3 and 28 <= h <= 48 and v > .9: return 'ambarcl', v, a
    if s > .3 and 25 <= h <= 48 and v < .3: return 'ambarosc', v, a
    if s > .3 and 48 < h < 62 and v > .8: return 'amarillo', v, a
    if s < .7 and v < .45 or 195 < h < 245 and v < .45 or v < .12: return 'osc', v, a
    if s < .22: return 'cla', v, a
    return 'otro', v, a

def mapa(c, rol):
    t, v, a = tipo(c)
    if rol == 'sombra': return 'rgba(11,43,92,%.2g)' % min(.16, a * .25) if t in ('osc', 'cla') else ('rgba(11,43,92,%.2g)' % (a * .4) if 'ambar' in t else c)
    if rol == 'texto':
        if t == 'cla': return TX if v > .9 else TX2
        if t == 'osc': return '#fff' if v < .2 else TX2
        return AZUL if t in ('ambar', 'ambarcl', 'amarillo') else c
    if rol == 'borde':
        if t in ('osc', 'cla'): return LN
        return AZUL if t in ('ambar', 'ambarcl', 'amarillo') else c
    if t == 'osc':
        if a < 1: return 'rgba(255,255,255,%.2g)' % max(a, .7)
        return '#F2F5F9' if v < .085 else '#FFFFFF' if v < .145 else '#F6F9FC' if v < .18 else '#E3EAF3'
    if t == 'cla': return 'rgba(11,43,92,%.2g)' % (a * .6) if a < 1 else c
    if t == 'ambar': return AZUL if a == 1 else 'rgba(29,78,149,%.2g)' % (a * .5)
    if t == 'ambarcl': return AZUL3
    if t == 'ambarosc': return '#E6F4FB'
    return c

def oscuro(v): return any(rgba(x)[3] > .6 and sum(rgba(x)[:3]) < 330 for x in COL.findall(v)[:1])

def regla(sel, cuerpo, pag, comun):
    fijo = '|'.join(filter(None, [FIJOS['*'], FIJOS.get(pag)]))
    if 'color: #fff' in cuerpo: cuerpo = re.sub(r'(background(?:-color)?:\s*)(#2A2F36|#1e293b|#374151)', r'\g<1>#F5A524', cuerpo, flags=re.I)   # botones de texto blanco: azul institucional
    sels = [s.strip() for s in sel.split(',') if not re.search(fijo, s.strip())]
    if not sels: return ''
    decl = [d.split(':', 1) for d in cuerpo.split(';') if ':' in d]; out = []; fondo = ''
    for p, v in decl:
        p, v = p.strip(), v.strip()
        if p.startswith('--'):
            n = p[2:]; rol = 'texto' if re.search('text|suave', n) else 'borde' if re.search('linea|border', n) else 'fondo'
            if re.search('sem|^ok$|^rojo$', n): continue
            nv = AZUL if n in ('brand-blue', 'corp-blue', 'primary-blue') else AZUL3 if n == 'accent-blue' else COL.sub(lambda m: mapa(m.group(0), rol), v)
        elif p in PROPS and (COL.search(v) or 'var(' in v):
            if p.startswith('background') : fondo = COL.sub(lambda m: mapa(m.group(0), 'fondo'), v)
            rol = 'texto' if p == 'color' else 'sombra' if p == 'box-shadow' else 'fondo' if p.startswith('background') or p == 'accent-color' else 'borde'
            nv = COL.sub(lambda m: mapa(m.group(0), rol), v)
        else: continue
        if nv != v: out.append([p, nv])
    acento = re.search(r'var\(--(sol|brand-red|corp-red|accent-red|corp-blue|brand-blue|primary-blue)\)', ' '.join(v for p, v in decl if p.strip().startswith('background')))
    if fondo and oscuro(fondo) or acento: out = [x for x in out if x[0] != 'color'] + [['color', '#fff']]
    if not out: return ''
    pre = 'html.dia' if comun else f'html.dia[data-pag={pag}]'
    return ','.join(pre if s == ':root' else f'{pre} {s}' for s in sels) + '{' + ';'.join(f'{a}:{b}' for a, b in out) + '}\n'

def css(txt, pag, comun=False):
    txt = re.sub(r'/\*.*?\*/', '', txt, flags=re.S); out = ''; i = 0
    while True:
        m = re.compile(r'\s*([^{}]+)\{').match(txt, i)
        if not m: return out
        n, j = 1, m.end()
        while n: n += {'{': 1, '}': -1}.get(txt[j], 0); j += 1
        sel, cuerpo, i = m.group(1).strip(), txt[m.end():j - 1], j
        if sel.startswith('@media') and 'print' not in sel:
            x = css(cuerpo, pag, comun); out += f'{sel}{{\n{x}}}\n' if x else ''
        elif not sel.startswith('@'): out += regla(sel, cuerpo, pag, comun)

s = '/* GENERADO por herramientas/tema_dia.py — no editar a mano. Ajustes: web/tema_ajustes.css */\n' + css((WEB / 'estilo.css').read_text(), '', True)
for p in PAG:
    h = (WEB / f'{p}.html').read_text(); s += f'/* {p} */\n' + css(''.join(re.findall(r'<style>(.*?)</style>', h.split('</head>')[0], re.S)), p)
s += (WEB / 'tema_ajustes.css').read_text()
(WEB / 'tema.css').write_text(s); print('web/tema.css', len(s))
