"""Genera web/urbanizacion.json: partidas de urbanización del Plan Maestro (Programa MS Project de la obra, capítulos
3.1 AS, 3.2 AP, 3.3 ALL y 3.4 Pavimentación) enlazadas con los tramos y cámaras del tramificado (web/tramos/NA_*.json,
los mismos de la app SGC).

Uso:  python herramientas/urb_plan.py
Fuente: herramientas/plan_maestro_urb.json (extraído del .mpp «PROGRAMA NEWEN ANTU rev 1.1 14102026 RG» con MPXJ).
"""
import json, pathlib, re
R = pathlib.Path(__file__).resolve().parents[1]
T = json.loads((R / 'herramientas/plan_maestro_urb.json').read_text(encoding='utf-8'))
IDS = {}
for red in ('ap', 'as', 'all', 'pav'):
    d = json.loads((R / f'web/tramos/NA_{red}.json').read_text(encoding='utf-8'))
    IDS[red] = {x['id'] for x in d['tramos'] + d['puntos']}
RED = {'3.1': 'as', '3.2': 'ap', '3.3': 'all', '3.4': 'pav'}
porId = {x['id']: x for x in T}

def tok_as(s):
    s = s.strip()
    m = re.match(r'CI\s*DOM\s*N°\s*(\d+)', s, re.I)
    if m: return 'CD' + m.group(1)
    m = re.match(r'CI\s*N°\s*(\d+)', s, re.I)
    if m: return 'C' + m.group(1)
def tok_all(s):
    s = s.strip()
    m = re.match(r'SUM\s*N°\s*(\d+)', s, re.I)
    if m: return 'S' + m.group(1)
    m = re.match(r'ZANJA\s*N?°?\s*(\d+)', s, re.I)
    if m: return 'ZANJA' + m.group(1)
    m = re.match(r'CI\s*N\s*°\s*(\d+)\s*(-?\s*(T\d|71))?', s, re.I)
    if m: return ('C' if m.group(2) else 'CX') + m.group(1)
def par(red, pre, a, b):
    for x, y in ((a, b), (b, a)):
        if a and b and f'{pre}-{x}-{y}' in IDS[red]: return [f'{pre}-{x}-{y}']
    return []

def enlazar(x, red, sec):
    n = x['n']
    if red == 'as':
        m = re.match(r'Entre\s+(.+?)\s*-\s*(CI.+?)\s+L\s*=', n)
        if m and 'CONEX' not in n.upper(): return par('as', 'AS', tok_as(m.group(1)), tok_as(m.group(2)))
        m = re.match(r'CI\s*N°\s*(\d+)$', n.strip())
        if m:
            k = ('CD' if 'DOMICILIARIAS' in sec.upper() else 'C') + m.group(1)
            return [f'AS-{k}'] if f'AS-{k}' in IDS['as'] else []
    if red == 'ap':
        m = re.match(r'Entre\s+Nudo\s+(\d+)\s*-\s*(\d+)', n)
        if m: return par('ap', 'AP', 'N' + m.group(1), 'N' + m.group(2))
    if red == 'all':
        m = re.match(r'Entre\s+(.+?)\s+L\s*=', n)
        if m:
            p = re.split(r'\s*-\s*(?=(?:SUM|CI|ZANJA|Colector))', m.group(1).replace('CI N°8 - T1', 'CI N°8-T1'))
            if len(p) == 2: return par('all', 'ALL', tok_all(p[0]), tok_all(p[1]))
        m = re.match(r'Bajada Aguas Lluvias N°\s*(\d+)', n)
        if m: return [i for i in IDS['all'] if i.startswith(f'ALL-B{m.group(1)}-')]
        m = re.match(r'SUM\s*N°\s*(\d+)', n)
        if m: return [f'ALL-S{m.group(1)}'] if f'ALL-S{m.group(1)}' in IDS['all'] else []
        m = re.match(r'CI\s*N°\s*(\d+)$', n.strip())
        if m:
            k = ('CX' if 'PUBLICA' in sec.upper() else 'C') + m.group(1)
            return [f'ALL-{k}'] if f'ALL-{k}' in IDS['all'] else []
        m = re.search(r'Zanja N°\s*(\d+)', sec)
        if m: return [f'ALL-ZANJA{m.group(1)}']
    return []

hojas, sin = [], 0
for x in T:
    if x['sum'] or x['id'].count('.') < 2: continue
    pre = x['id'][:3]; red = RED[pre]
    cad = ['.'.join(x['id'].split('.')[:i]) for i in range(3, x['id'].count('.') + 1)]
    grupos = [porId[c]['n'] for c in cad if c in porId]
    sec = ' · '.join(grupos)
    links = enlazar(x, red, sec)
    if not links: sin += 1
    hojas.append({'id': x['id'], 'red': red, 'g': grupos, 'n': x['n'], 's': x['s'], 'f': x['f'], 'u': links})
(R / 'web/urbanizacion.json').write_text(json.dumps({'fuente': 'PROGRAMA NEWEN ANTU rev 1.1 14102026 RG.mpp', 'items': hojas}, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
from collections import Counter
print(len(hojas), 'partidas ·', sin, 'sin enlace', Counter((h['red'], bool(h['u'])) for h in hojas))
