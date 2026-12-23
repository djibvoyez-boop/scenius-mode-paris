import json, math, html, os, sys

BASE = os.path.dirname(os.path.abspath(__file__))
arr = json.load(open(os.path.join(BASE, 'geo', 'arrondissements.geojson')))
outer = json.load(open(os.path.join(BASE, 'geo', 'paris.geojson')))
communes = json.load(open(os.path.join(BASE, 'geo', 'communes-limitrophes.geojson')))
data = json.load(open(os.path.join(BASE, 'places.json')))
tpl = open(os.path.join(BASE, 'template.html'), encoding='utf-8').read()

C = math.cos(math.radians(48.862))
S = 1000 / ((2.476 - 2.218) * C)   # échelle d'origine (Paris seul = 1000 unités de large), gardée telle quelle
LON0, LON1, LAT0, LAT1 = 2.168, 2.512, 48.790, 48.962   # emprise : Paris et les 29 communes limitrophes (ouest, est, sud, nord)
W, H = (LON1 - LON0) * C * S, (LAT1 - LAT0) * S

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

# Communes limitrophes : contours fins et noms en italique
COM_AT = {'Saint-Denis': (2.3570, 48.9380), 'Aubervilliers': (2.3840, 48.9125), 'Saint-Ouen': (2.3300, 48.9095), 'Clichy': (2.3040, 48.9035),
          'Levallois-Perret': (2.2870, 48.8945), 'Neuilly-sur-Seine': (2.2650, 48.8855), 'Puteaux': (2.2330, 48.8835), 'Suresnes': (2.2150, 48.8700),
          'Saint-Cloud': (2.2010, 48.8450), 'Boulogne-Billancourt': (2.2400, 48.8350), 'Issy-les-Moulineaux': (2.2600, 48.8240), 'Vanves': (2.2900, 48.8205),
          'Malakoff': (2.2955, 48.8132), 'Montrouge': (2.3215, 48.8150), 'Gentilly': (2.3450, 48.8130), 'Le Kremlin-Bicêtre': (2.3590, 48.8090),
          'Ivry-sur-Seine': (2.3870, 48.8125), 'Charenton-le-Pont': (2.4110, 48.8230), 'Saint-Maurice': (2.4390, 48.8170), 'Joinville-le-Pont': (2.4680, 48.8205),
          'Saint-Mandé': (2.4215, 48.8448), 'Vincennes': (2.4380, 48.8490), 'Fontenay-sous-Bois': (2.4780, 48.8510), 'Nogent-sur-Marne': (2.4740, 48.8345),
          'Montreuil': (2.4630, 48.8650), 'Bagnolet': (2.4230, 48.8700), 'Les Lilas': (2.4140, 48.8790, 'start'), 'Le Pré-Saint-Gervais': (2.4092, 48.8866, 'start'), 'Pantin': (2.4120, 48.8975)}
com_parts, com_labels = [], []
for f in communes['features']:
    nm = f['properties']['nom']
    g = f['geometry']
    polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
    com_parts.append(f'<path d="{"".join(path(p) for p in polys)}"/>')
    big = max(polys, key=lambda p: len(p[0]))
    lon, lat, *anc = COM_AT.get(nm) or centroid([tuple(c[:2]) for c in big[0]])
    x, y = P(lon, lat)
    com_labels.append(f'<text class="bl cl" x="{x:.1f}" y="{y:.1f}" text-anchor="{anc[0] if anc else "middle"}">{html.escape(nm)}</text>')

og = outer['features'][0]['geometry']
opolys = og['coordinates'] if og['type'] == 'MultiPolygon' else [og['coordinates']]
outer_d = ''.join(path(p) for p in opolys)

# Seine : dans Paris, tracée à la main ; en amont et en aval, elle suit les limites des communes riveraines
# (Vitry et Ivry / Alfortville et Charenton ; Issy, Meudon, Sèvres, Saint-Cloud, Suresnes, Puteaux, Courbevoie,
#  Asnières, L'Île-Saint-Denis / Boulogne, Paris, Neuilly, Levallois, Clichy, Saint-Ouen, Saint-Denis)
seine = [(2.4217, 48.7943), (2.4184, 48.7977), (2.4110, 48.8038), (2.4091, 48.8063),
         (2.4089, 48.8085), (2.4103, 48.8147), (2.4094, 48.8167), (2.4079, 48.8175), (2.3994, 48.8202), (2.3957, 48.8219),
         (2.3901, 48.8257), (2.3875, 48.8302), (2.3778, 48.8384),
         (2.3700, 48.8425), (2.3655, 48.8452), (2.3590, 48.8500), (2.3530, 48.8520), (2.3470, 48.8545),
         (2.3412, 48.8575), (2.3375, 48.8584), (2.3290, 48.8605), (2.3195, 48.8638), (2.3135, 48.8638),
         (2.3015, 48.8640), (2.2925, 48.8597), (2.2870, 48.8552), (2.2795, 48.8500), (2.2760, 48.8465),
         (2.2705, 48.8395), (2.2655, 48.8340), (2.2628, 48.8339), (2.2610, 48.8321), (2.2517, 48.8257), (2.2487, 48.8245),
         (2.2396, 48.8218), (2.2361, 48.8216), (2.2326, 48.8227), (2.2283, 48.8258), (2.2273, 48.8274), (2.2260, 48.8326),
         (2.2241, 48.8351), (2.2230, 48.8371), (2.2230, 48.8396), (2.2253, 48.8462), (2.2254, 48.8500), (2.2242, 48.8535),
         (2.2245, 48.8565), (2.2257, 48.8594), (2.2282, 48.8652), (2.2317, 48.8691), (2.2355, 48.8706), (2.2411, 48.8724),
         (2.2457, 48.8765), (2.2515, 48.8817), (2.2544, 48.8849), (2.2538, 48.8869), (2.2554, 48.8885), (2.2589, 48.8909),
         (2.2633, 48.8948), (2.2679, 48.8972), (2.2711, 48.8984), (2.2750, 48.8997), (2.2826, 48.9016), (2.2874, 48.9036),
         (2.2930, 48.9065), (2.2982, 48.9097), (2.3023, 48.9112), (2.3073, 48.9121), (2.3138, 48.9140), (2.3198, 48.9159),
         (2.3263, 48.9176), (2.3296, 48.9193), (2.3328, 48.9229), (2.3393, 48.9292), (2.3412, 48.9323), (2.3417, 48.9363),
         (2.3401, 48.9400), (2.3384, 48.9426), (2.3374, 48.9433), (2.3365, 48.9453), (2.3380, 48.9500)]
canal = [(2.3668, 48.8692), (2.3648, 48.8718), (2.3637, 48.8745), (2.3647, 48.8775), (2.3665, 48.8805),
         (2.3690, 48.8838), (2.3790, 48.8880), (2.3860, 48.8912), (2.3950, 48.8935), (2.4100, 48.8960)]
pl = lambda pts: ' '.join(f'{x:.1f},{y:.1f}' for x, y in (P(*p) for p in pts))

burbs = [('Bois de Boulogne', 2.2600, 48.8655), ('Bois de Vincennes', 2.4330, 48.8345)]
blabels = ''.join(f'<text class="bl" x="{P(lo, la)[0]:.1f}" y="{P(lo, la)[1]:.1f}" text-anchor="middle">{html.escape(t)}</text>' for t, lo, la in burbs)

base = (
    f'<g class="com" fill="none" stroke="var(--com)" stroke-width="1">{"".join(com_parts)}</g>'
    f'<path d="{outer_d}" fill="var(--land)" stroke="none"/>'
    f'<g class="arr" fill="none" stroke="var(--arr)" stroke-width="1">{"".join(parts)}</g>'
    f'<polyline points="{pl(canal)}" fill="none" stroke="var(--water)" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>'
    f'<polyline points="{pl(seine)}" fill="none" stroke="var(--water)" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"/>'
    f'<path class="outl" d="{outer_d}" fill="none" stroke="var(--ink)" stroke-width="1.4" stroke-linejoin="round" opacity=".75"/>'
    f'<g>{"".join(labels)}</g><g>{blabels}</g><g>{"".join(com_labels)}</g>'
)

# vue initiale : Paris et ses communes limitrophes
x0, y0 = P(2.181, 48.9525)
x1, y1 = P(2.500, 48.7990)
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

from urllib.parse import urlparse
liens = []
for g in data.get('liens', []):
    items = ''.join(f'<li><a href="{e(i["u"])}" target="_blank" rel="noopener">{e(i["n"])}</a>'
                    f'<span class="host">{e(urlparse(i["u"]).hostname.removeprefix("www."))}</span><p>{e(i["w"])}</p></li>' for i in g['items'])
    liens.append(f'<div class="lg"><h3>{e(g["g"])}</h3><ul>{items}</ul></div>')

geo = {'lon0': LON0, 'lat0': LAT1, 'c': C, 's': S, 'W': round(W, 1), 'H': round(H, 1), 'R': 1000, 'init': init}
n_places = sum(1 for p in data['places'] if p['c'] != 'ecole')
js_data = json.dumps({'places': data['places'], 'parcours': data['parcours']}, ensure_ascii=False, separators=(',', ':'))

out = (tpl.replace('__GEO__', json.dumps(geo))
          .replace('__DATA__', js_data.replace('</', '<\\/'))
          .replace('__BASE__', base)
          .replace('__VB__', f'0 0 {W:.0f} {H:.0f}')
          .replace('__N__', str(n_places))
          .replace('__PARCOURS__', ''.join(cards))
          .replace('__CAL__', ''.join(cal))
          .replace('__HORS__', ''.join(hors))
          .replace('__LIENS__', ''.join(liens)))
assert '__' not in out.replace('__proto__', ''), [l for l in out.split('\n') if '__' in l][:3]
pass
open(os.path.join(BASE, '..', 'index.html'), 'w', encoding='utf-8').write(out)
print('ok', n_places, 'lieux', len(out) // 1024, 'Ko', 'W=', round(W, 1), 'H=', round(H, 1))
