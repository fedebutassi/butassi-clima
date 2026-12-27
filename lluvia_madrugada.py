"""Carrusel de lluvia de 5 placas (tapa, mapa, ranking, qué pasó, de dónde salen los datos), feed 1080x1350.
Mismo diseño que "La semana en el agro" (resumen.py) y el mapa de lluvia.py.
Uso: python3 lluvia_madrugada.py datos/lluvia_AAAA-MM-DD.json -> salida/lluvia/<fecha>/1-tapa.png ... 5-datos.png
"""
import json, os, sys
from playwright.sync_api import sync_playwright
import resumen as R
import lluvia as L

AQUI = os.path.dirname(os.path.abspath(__file__))
L.COORDS.update({
    "Pampayasta Norte": (-63.645, -32.245, "abajo"),
    "Corralito": (-64.192, -32.026, "der"),
    "San Agustín": (-64.374, -31.976, "arriba"),
    "Río Tercero": (-64.114, -32.173, "der-sube"),
})
L.COORDS.update({"Colonia Almada": (-63.862, -32.031, "arriba"), "Las Isletillas": (-63.930, -32.470, "der"),
                 "Pampayasta": (-63.645, -32.245, "abajo"), "Oliva": (-63.569, -32.041, "arriba"),
                 # Estaciones OHMC "APRHi - Piedras Moras" y "Colonia Cocha BioagroindustriaCba" (dic 2026)
                 "Piedras Moras": (-64.244, -32.166, "izq"), "Colonia Cocha": (-63.931, -31.947, "der")})
SIN_ESTACION = {"James Craik": (-63.464, -32.161, "abajo"), "Monte Ralo": (-64.240, -31.911, "der"), "Villa Ascasubi": (-63.892, -32.164, "der"),
                "Las Bajadas": (-64.330, -32.095, "izq")}
EXTRA_CSS = """
.bar{display:grid;grid-template-columns:320px 1fr 150px;align-items:center;gap:18px;padding:17px 0;border-top:2px solid #DCE5DC}
.bar:first-child{border-top:0}
.denso .bar{padding:11px 0}
.bar .n{font-size:30px;font-weight:700;color:#1A4A1E;white-space:nowrap}
.bar .t{height:30px;border-radius:9999px;background:#EEF3EE;overflow:hidden}
.bar .t i{display:block;height:100%;border-radius:9999px;background:linear-gradient(135deg,#4CAF50,#2E7D32)}
.bar .v{font-size:30px;font-weight:700;color:#1A4A1E;text-align:right;font-variant-numeric:tabular-nums}
.bar.lider .n,.bar.lider .v{color:#2E7D32}
.lista .card{margin-top:18px;padding:30px 36px 28px}
.lista .imp-b{font-size:29px;margin-top:8px}
.filas .fila{padding:12px 0;border-top:2px solid #DCE5DC;font-size:24px;line-height:1.38;color:#1A4A1E}
.filas .fila:first-child{border-top:0}
.filas .fila b{color:#2E7D32;font-weight:700;margin-right:8px}
.cta2{margin-top:18px;font-size:30px;line-height:1.35;font-weight:600;color:rgba(255,255,255,.92)}
.cta{font-size:46px;line-height:1.15;font-weight:700}
.leyenda{margin-top:18px;font-size:24px;color:rgba(255,255,255,.85);display:flex;align-items:center;gap:12px}
.leyenda i{width:18px;height:18px;border-radius:50%;background:rgba(255,255,255,.35);display:inline-block}
"""


def mm(v):
    return f"{v:g}".replace(".", ",") if v != int(v) else f"{v:.1f}".replace(".", ",")


def mapa(d):
    svg = L.svg_zona({k: v for k, v in d["registros"].items()}, 920, 700)
    # Formato con coma decimal en las etiquetas.
    for k, v in d["registros"].items():
        svg = svg.replace(f">{v:g} mm<", f">{mm(v)} mm<")
    # Localidades sin estación, en gris.
    k = __import__("math").cos(__import__("math").radians((L.LAT0 + L.LAT1) / 2))
    esc = min(920 / ((L.LON1 - L.LON0) * k), 700 / (L.LAT1 - L.LAT0))
    ox = (920 - (L.LON1 - L.LON0) * k * esc) / 2
    oy = (700 - (L.LAT1 - L.LAT0) * esc) / 2
    gris = ""
    for loc in d.get("sin_estacion", []):
        lon, lat, lado = SIN_ESTACION[loc]
        x, y = ox + (lon - L.LON0) * k * esc, oy + (L.LAT1 - lat) * esc
        dx, dy, anc = {"der": (16, 8, "start"), "izq": (-16, 8, "end"), "arriba": (0, -18, "middle"), "abajo": (0, 32, "middle")}[lado]
        gris += (f'<circle cx="{x:.0f}" cy="{y:.0f}" r="8" fill="rgba(255,255,255,.35)" stroke="rgba(255,255,255,.6)" stroke-width="2"/>'
                 f'<text x="{x + dx:.0f}" y="{y + dy:.0f}" text-anchor="{anc}" font-family="Open Sans" font-size="22" font-weight="600" '
                 f'fill="rgba(255,255,255,.62)" stroke="#1f4f22" stroke-width="6" stroke-linejoin="round" paint-order="stroke">{loc}</text>')
    return svg.replace("</svg>", gris + "</svg>")


def placas(d):
    f = lambda n: R.fondo_uri(os.path.join(L.FONDOS, n))
    css = lambda h: h.replace("</style>", EXTRA_CSS + "</style>")
    T = 5
    fuente = f"Fuente: {d['fuente']}."
    maxloc, maxmm = max(d["registros"].items(), key=lambda t: t[1])
    out = [("1-tapa", R.pagina(1, T,
        f'<div class="eyebrow">Lluvia en la zona · {d["dia"]}</div><div class="rule"></div>'
        f'<h1 style="font-size:96px;line-height:1.02;margin-top:34px">{d["titulo"]}</h1>'
        f'<div class="sub">{d["bajada"]}</div>'
        f'<div class="abajo"><div class="temas-t">Destacado</div>'
        + (f'<div class="dato" style="margin-top:0;font-size:118px">{d["destacado"]}</div></div>' if d.get("destacado") else
           f'<div class="dato" style="margin-top:0;font-size:112px;white-space:nowrap">Hasta {mm(maxmm)} mm</div>'
           f'<div class="dato-t">en {maxloc}</div></div>'),
        "", f("lluvia-01.jpg"), "hero", extra='<div class="desliza">Deslizá <span>→</span></div>', full=True))]
    out.append(("2-mapa", R.pagina(2, T,
        '<div><span class="chip">Mapa</span></div>'
        '<div class="t2" style="margin-top:26px">Milímetros por localidad</div>'
        f'<div style="margin-top:28px">{mapa(d)}</div>'
        '<div class="leyenda"><i></i>En gris: sin estación</div>',
        f'{d["nota_mapa"]} {fuente}', f("lluvia-05.jpg"), "dato")))
    regs = sorted(d["registros"].items(), key=lambda t: -t[1])
    barras = "".join(f'<div class="bar{" lider" if i == 0 else ""}"><div class="n">{i + 1}. {loc}</div>'
                     f'<div class="t"><i style="width:{v / maxmm * 100:.1f}%"></i></div><div class="v">{mm(v)} mm</div></div>'
                     for i, (loc, v) in enumerate(regs))
    out.append(("3-ranking", R.pagina(3, T,
        '<div><span class="chip">Ranking</span></div>'
        '<div class="t2" style="margin-top:26px">Dónde llovió más</div>'
        f'<div class="card{" denso" if len(regs) > 8 else ""}" style="padding:16px 40px">{barras}</div>'
        f'<div class="b2" style="margin-top:30px;font-weight:600">{d["cierre_ranking"]}</div>',
        fuente, f("lluvia-02.jpg"), "dato")))
    out.append(("4-que-paso", R.pagina(4, T,
        '<div><span class="chip">Qué pasó</span></div>'
        '<div class="lista">' + "".join(f'<div class="card barra imp"><div class="imp-t">{t}</div><div class="imp-b">{x}</div></div>'
                                       for t, x in d["que_paso"]) + '</div>',
        fuente + (" Alerta: Servicio Meteorológico Nacional." if any(t == "Hoy" for t, _ in d["que_paso"]) else ""), f("lluvia-03.jpg"), "dato")))
    filas = "".join(f'<div class="fila"><b>{t}.</b>{x}</div>' for t, x in d["datos"])
    out.append(("5-datos", R.pagina(5, T,
        '<div><span class="chip">Los datos</span></div>'
        '<div class="t2" style="margin-top:26px">De dónde salen los datos</div>'
        f'<div class="card filas" style="margin-top:30px;padding:14px 38px">{filas}</div>'
        f'<div class="abajo cta">{d["cta"]}</div>'
        + (f'<div class="cta2">{d["cta2"]}</div>' if d.get("cta2") else ""),
        "", f("lluvia-04.jpg"), "cierre", full=True)))
    return [(n, css(h)) for n, h in out]


def placas_corto(d):
    """3 placas: tapa, mapa, qué pasó + fuente + CTA."""
    f = lambda n: R.fondo_uri(os.path.join(L.FONDOS, n))
    css = lambda h: h.replace("</style>", EXTRA_CSS + "</style>")
    T = 3
    fuente = f"Fuente: {d['fuente']}."
    out = [("1-tapa", R.pagina(1, T,
        f'<div class="eyebrow">Lluvia en la zona · {d["dia"]}</div><div class="rule"></div>'
        f'<h1 style="font-size:104px;line-height:1.02;margin-top:34px">{d["titulo"]}</h1>'
        f'<div class="abajo"><div class="temas-t">Destacado</div>'
        f'<div class="dato" style="margin-top:0;font-size:118px">{d["destacado"]}</div></div>',
        "", f("lluvia-01.jpg"), "hero", extra='<div class="desliza">Deslizá <span>→</span></div>', full=True))]
    out.append(("2-mapa", R.pagina(2, T,
        '<div><span class="chip">Mapa</span></div>'
        '<div class="t2" style="margin-top:26px">Milímetros por localidad</div>'
        f'<div style="margin-top:28px">{mapa(d)}</div>'
        '<div class="leyenda"><i></i>En gris: sin estación</div>',
        f'{d["nota_mapa"]} {fuente}', f("lluvia-05.jpg"), "dato")))
    out.append(("3-que-paso", R.pagina(3, T,
        '<div><span class="chip">Qué pasó</span></div>'
        '<div class="lista">' + "".join(f'<div class="card barra imp"><div class="imp-t">{t}</div><div class="imp-b">{x}</div></div>'
                                       for t, x in d["que_paso"]) + '</div>'
        f'<div class="abajo cta">{d["cta"]}</div>',
        d["fuente_larga"], f("lluvia-03.jpg"), "cierre", full=True)
        .replace("</style>", ".wrap.full{bottom:290px}</style>")))
    return [(n, css(h)) for n, h in out]


if __name__ == "__main__":
    d = json.load(open(sys.argv[1]))
    if d.get("bbox"):
        L.LON0, L.LON1, L.LAT0, L.LAT1 = d["bbox"]
    salida = os.path.join(AQUI, "salida", "lluvia", d["fecha"]); os.makedirs(salida, exist_ok=True)
    with sync_playwright() as p:
        br = p.chromium.launch(); pg = br.new_page(viewport={"width": 1080, "height": 1350})
        for n, h in (placas_corto(d) if d.get("formato") == "corto" else placas(d)):
            pg.set_content(h, wait_until="load"); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(200)
            alto = pg.evaluate("Math.max(...[...document.querySelectorAll('.wrap')].map(w=>w.getBoundingClientRect().bottom))")
            pie = pg.evaluate("(document.querySelector('.pie')||{getBoundingClientRect:()=>({top:1350})}).getBoundingClientRect().top")
            if alto > pie - 10:
                print(f"AVISO {n}: el contenido ({alto:.0f}) pisa el pie ({pie:.0f})")
            ruta = os.path.join(salida, f"{n}.png"); pg.screenshot(path=ruta); print(ruta)
        br.close()
