import json, math, html, os, sys

BASE = os.path.dirname(os.path.abspath(__file__))
arr = json.load(open(os.path.join(BASE, 'geo', 'arrondissements.geojson')))
outer = json.load(open(os.path.join(BASE, 'geo', 'paris.geojson')))
data = json.load(open(os.path.join(BASE, 'places.json')))
tpl = open(os.path.join(BASE, 'template.html'), encoding='utf-8').read()

LON0, LON1, LAT0, LAT1 = 2.218, 2.476, 48.811, 48.913   # emprise (ouest, est, sud, nord)
C = math.cos(math.radians(48.862))
S = 1000 / ((LON1 - LON0) * C)
W, H = 1000.0, (LAT1 - LAT0) * S

def P(lon, lat):
    return ((lon - LON0) * C * S, (LAT1 - lat) * S)

def path(rings):
    out = []
    for ring in rings:
        pts = [P(*c[:2]) for c in ring]
        out.append('M' + 'L'.join(f'{x:.1f},{y:.1f}' for x, y in pts) + 'Z')
    return ''.join(out)

NUM = {'Louvre': 1, 'Bourse': 2, 'Temple': 3, 'Hôtel-de-Ville': 4, 'Panthéon': 5, 'Luxembourg': 6,
       'Palais-Bourbon': 7, 'Élysée': 8, 'Opéra': 9, 'Enclos-St-Laurent': 10, 'Popincourt': 11,
       'Reuilly': 12, 'Gobelins': 13, 'Observatoire': 14, 'Vaugirard': 15, 'Passy': 16,
       'Batignolles-Monceau': 17, 'Butte-Montmartre': 18, 'Buttes-Chaumont': 19, 'Ménilmontant': 20}
LABEL_AT = {16: (2.2745, 48.8590), 12: (2.3930, 48.8395), 4: (2.3560, 48.8555), 1: (2.3390, 48.8615),
            3: (2.3605, 48.8635), 2: (2.3420, 48.8680), 7: (2.3110, 48.8560), 8: (2.3120, 48.8740), 20: (2.4065, 48.8575), 18: (2.3320, 48.8915)}

def centroid(ring):
    a = cx = cy = 0
    for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1]):
        f = x0 * y1 - x1 * y0
        a += f; cx += (x0 + x1) * f; cy += (y0 + y1) * f
    a *= 0.5
    return (cx / (6 * a), cy / (6 * a)) if a else ring[0]

parts = []
labels = []
for f in arr['features']:
    nm = f['properties']['name']
    n = NUM[nm]
    g = f['geometry']
    polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
    d = ''.join(path(p) for p in polys)
    parts.append(f'<path d="{d}"/>')
    big = max(polys, key=lambda p: len(p[0]))
    lon, lat = LABEL_AT.get(n) or centroid([tuple(c[:2]) for c in big[0]])
    x, y = P(lon, lat)
    labels.append(f'<text class="al" x="{x:.1f}" y="{y:.1f}" text-anchor="middle">{n}<tspan font-size="70%" dy="-0.4em">e</tspan></text>'
                  if n != 1 else f'<text class="al" x="{x:.1f}" y="{y:.1f}" text-anchor="middle">1<tspan font-size="70%" dy="-0.4em">er</tspan></text>')

og = outer['features'][0]['geometry']
opolys = og['coordinates'] if og['type'] == 'MultiPolygon' else [og['coordinates']]
outer_d = ''.join(path(p) for p in opolys)

seine = [(2.4300, 48.8170), (2.4130, 48.8225), (2.4000, 48.8262), (2.3875, 48.8302), (2.3778, 48.8384),
         (2.3700, 48.8425), (2.3655, 48.8452), (2.3590, 48.8500), (2.3530, 48.8520), (2.3470, 48.8545),
         (2.3412, 48.8575), (2.3375, 48.8584), (2.3290, 48.8605), (2.3195, 48.8638), (2.3135, 48.8638),
         (2.3015, 48.8640), (2.2925, 48.8597), (2.2870, 48.8552), (2.2795, 48.8500), (2.2760, 48.8465),
         (2.2705, 48.8395), (2.2655, 48.8340), (2.2560, 48.8290), (2.2450, 48.8270), (2.2300, 48.8310)]
canal = [(2.3668, 48.8692), (2.3648, 48.8718), (2.3637, 48.8745), (2.3647, 48.8775), (2.3665, 48.8805),
         (2.3690, 48.8838), (2.3790, 48.8880), (2.3860, 48.8912), (2.3950, 48.8935), (2.4100, 48.8960)]
pl = lambda pts: ' '.join(f'{x:.1f},{y:.1f}' for x, y in (P(*p) for p in pts))

burbs = [('Saint-Ouen', 2.3300, 48.9095), ('Aubervilliers', 2.3880, 48.9100), ('Pantin', 2.4150, 48.8930),
         ('Montreuil', 2.4440, 48.8720), ('Ivry', 2.3880, 48.8150), ('Boulogne', 2.2420, 48.8370),
         ('Bois de Boulogne', 2.2600, 48.8655), ('Bois de Vincennes', 2.4330, 48.8345)]
blabels = ''.join(f'<text class="bl" x="{P(lo, la)[0]:.1f}" y="{P(lo, la)[1]:.1f}" text-anchor="middle">{html.escape(t)}</text>' for t, lo, la in burbs)

base = (
    f'<path d="{outer_d}" fill="var(--land)" stroke="none"/>'
    f'<g class="arr" fill="none" stroke="var(--arr)" stroke-width="1">{"".join(parts)}</g>'
    f'<polyline points="{pl(canal)}" fill="none" stroke="var(--water)" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>'
    f'<polyline points="{pl(seine)}" fill="none" stroke="var(--water)" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"/>'
    f'<path class="outl" d="{outer_d}" fill="none" stroke="var(--ink)" stroke-width="1.4" stroke-linejoin="round" opacity=".75"/>'
    f'<g>{"".join(labels)}</g><g>{blabels}</g>'
)

# vue initiale : Paris et proche couronne
x0, y0 = P(2.247, 48.9090)
x1, y1 = P(2.452, 48.8150)
init = [round(x0, 1), round(y0, 1), round(x1 - x0, 1), round(y1 - y0, 1)]

places = {p['id']: p for p in data['places']}
def km(a, b):
    r = math.pi / 180
    h = math.sin((b['lat'] - a['lat']) * r / 2) ** 2 + math.cos(a['lat'] * r) * math.cos(b['lat'] * r) * math.sin((b['lon'] - a['lon']) * r / 2) ** 2
    return 12742 * math.asin(math.sqrt(h))

e = html.escape
cards = []
for pc in data['parcours']:
    stops = [places[i] for i in pc['ids']]
    dist = sum(km(a, b) for a, b in zip(stops, stops[1:]))
    cards.append(f'<article class="card"><h3>{e(pc["n"])}</h3><p>{e(pc["w"])}</p>'
                 f'<ol>{"".join("<li>" + e(s["n"]) + "</li>" for s in stops)}</ol>'
                 f'<p class="small">{len(stops)} étapes · environ {str(round(dist, 1)).replace(".", ",")} km à vol d’oiseau</p>'
                 f'<button class="btn" type="button" data-par="{pc["id"]}">Voir sur la carte</button></article>')

cal = []
for c in data['cal']:
    btn = f'<button class="lnk" type="button" data-show="{c["id"]}">Voir</button>' if c.get('id') else '<span></span>'
    cal.append(f'<li><span class="q">{e(c["q"])}</span><span><b>{e(c["n"])}</b><span class="p">{e(c["p"])}</span></span>{btn}</li>')

hors = []
for h in data['hors']:
    link = f' <a href="{e(h["u"])}" target="_blank" rel="noopener">Site</a>' if h.get('u') else ''
    warn = f' <em style="font-style:normal;font-size:12px;color:var(--c-fab)">à vérifier : {e(h["v"])}</em>' if h.get('v') else ''
    hors.append(f'<li><b>{e(h["n"])}</b><span>{e(h["p"])}</span><p>{e(h["w"])}{link}{warn}</p></li>')

geo = {'lon0': LON0, 'lat0': LAT1, 'c': C, 's': S, 'W': W, 'H': round(H, 1), 'init': init}
n_places = sum(1 for p in data['places'] if p['c'] != 'ecole')
js_data = json.dumps({'places': data['places'], 'parcours': data['parcours']}, ensure_ascii=False, separators=(',', ':'))

out = (tpl.replace('__GEO__', json.dumps(geo))
          .replace('__DATA__', js_data.replace('</', '<\\/'))
          .replace('__BASE__', base)
          .replace('__VB__', f'0 0 {W:.0f} {H:.0f}')
          .replace('__N__', str(n_places))
          .replace('__PARCOURS__', ''.join(cards))
          .replace('__CAL__', ''.join(cal))
          .replace('__HORS__', ''.join(hors)))
assert '__' not in out.replace('__proto__', ''), [l for l in out.split('\n') if '__' in l][:3]
pass
open(os.path.join(BASE, '..', 'index.html'), 'w', encoding='utf-8').write(out)
print('ok', n_places, 'lieux', len(out) // 1024, 'Ko', 'H=', round(H, 1))
