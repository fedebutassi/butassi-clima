"""Carrusel de lluvia caída en la zona (feed 1080x1350).

Uso:  python3 lluvia.py lluvia.json   -> salida/lluvia/<fecha>/1-tapa.png ... 4-alerta.png

lluvia.json:
{
  "fecha": "2026-12-01",
  "periodo": "Lunes 30/11 a martes 1/12",
  "registros": {"Almafuerte": 50, "Tancacha": 35, ...},       mm por localidad (las de COORDS)
  "detalles": [["Cerca de la medianoche", "Ahí se concentró el agua."], ...],   2 o 3
  "alerta": "Hoy martes sigue la alerta naranja por tormentas en Córdoba.",  (opcional; null = sin placa)
  "nivel": "naranja",                                           amarilla | naranja | roja
  "fuente": "Red de estaciones OHMC · Min. de Bioagroindustria de Córdoba"
}
Fondos: assets/fondos/lluvia/lluvia-01..05.jpg (tapa, mapa, detalles, alerta).
"""
import base64
import io
import json
import math
import os
import sys

from PIL import Image, ImageOps
from playwright.sync_api import sync_playwright

AQUI = os.path.dirname(os.path.abspath(__file__))
FONDOS = os.path.join(AQUI, "assets", "fondos", "lluvia")

# Localidades de la zona (lon, lat) y hacia dónde va la etiqueta.
COORDS = {
    "Despeñaderos": (-64.290, -31.816, "der"),
    "San Agustín": (-64.374, -31.976, "abajo"),
    "Corralito": (-64.192, -32.026, "der"),
    "Almafuerte": (-64.255, -32.193, "abajo"),
    "Río Tercero": (-64.114, -32.173, "der-alto"),
    "Tancacha": (-63.980, -32.242, "abajo"),
    "Pampayasta": (-63.645, -32.245, "arriba"),
    "Oliva": (-63.569, -32.041, "der"),
    "Oncativo": (-63.682, -31.913, "der"),
    "Hernando": (-63.733, -32.426, "der"),
    "Embalse": (-64.402, -32.183, "izq"),
}
NIVELES = {"amarilla": ("#F5C518", "#1A4A1E"), "naranja": ("#F28C28", "#ffffff"), "roja": ("#E53935", "#ffffff")}
# Recorte del mapa (centro de Córdoba).
LON0, LON1, LAT0, LAT1 = -64.50, -63.55, -32.45, -31.70


def b64(ruta, mime):
    with open(ruta, "rb") as f:
        return f"data:{mime};base64," + base64.b64encode(f.read()).decode()


def foto(nombre, cy=0.5):
    im = ImageOps.exif_transpose(Image.open(os.path.join(FONDOS, nombre))).convert("RGB")
    im = ImageOps.fit(im, (1080, 1350), Image.LANCZOS, centering=(0.5, cy))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=86)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


LOGO = b64(os.path.join(AQUI, "assets", "logo.png"), "image/png")
FUENTE = b64(os.path.join(AQUI, "assets", "fonts", "OpenSans.ttf"), "font/ttf")

CSS = f"""
@font-face{{font-family:"Open Sans";src:url({FUENTE});font-weight:300 800}}
*{{margin:0;padding:0;box-sizing:border-box}} html,body{{width:1080px;height:1350px}}
body{{font-family:"Open Sans",Arial,sans-serif;color:#fff;position:relative;overflow:hidden;background:#1A4A1E}}
.bg{{position:absolute;inset:0;background-size:cover;background-position:center}}
.ov{{position:absolute;inset:0}}
.wrap{{position:absolute;left:80px;right:80px;top:72px;bottom:200px;display:flex;flex-direction:column}}
.top{{display:flex;align-items:center;justify-content:space-between;margin-bottom:56px}}
.logo{{background:rgba(255,255,255,.95);border-radius:20px;padding:12px 22px;display:flex}}
.logo img{{height:52px;display:block}}
.cont{{font-size:26px;font-weight:600;color:rgba(255,255,255,.8)}}
.eb{{font-size:26px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:rgba(255,255,255,.88)}}
.rule{{width:96px;height:6px;border-radius:9px;background:#D4A017;margin-top:22px}}
h1{{margin-top:24px;font-size:72px;line-height:1.06;font-weight:800}}
h1.xl{{font-size:118px;line-height:1}}
.sub{{margin-top:24px;font-size:36px;line-height:1.35;color:rgba(255,255,255,.92)}}
.abajo{{margin-top:auto}}
.wrap>*{{flex-shrink:0}}
.pie{{position:absolute;left:80px;right:80px;bottom:64px}}
.fuente{{font-size:22px;line-height:1.45;color:rgba(255,255,255,.82);padding-bottom:20px;margin-bottom:20px;border-bottom:1.5px solid rgba(255,255,255,.25)}}
.marca{{display:flex;align-items:baseline;gap:22px}}
.handle{{font-size:28px;font-weight:700}} .web{{font-size:26px;color:rgba(255,255,255,.85)}}
.desl{{position:absolute;right:80px;bottom:72px;font-size:30px;font-weight:700}}
.card{{background:rgba(255,255,255,.96);color:#1A4A1E;border-radius:28px;padding:38px 42px;
  box-shadow:0 20px 25px -5px rgba(52,99,29,.25)}}
.det{{display:flex;flex-direction:column;gap:28px;margin-top:48px}}
.det .card b{{display:block;font-size:50px;font-weight:800;line-height:1.15}}
.det .card span{{display:block;margin-top:10px;font-size:35px;line-height:1.35;color:#2E7D32;font-weight:500}}
.chip{{display:inline-block;padding:14px 30px;border-radius:9999px;font-size:30px;font-weight:800;letter-spacing:.08em}}
"""


def pagina(n, total, cuerpo, fuente="", marca=True, extra="", fondo="", ov=""):
    top = (f'<div class="top"><div class="logo"><img src="{LOGO}"></div>'
           f'<div class="cont">{n}/{total}</div></div>')
    pie = ""
    if fuente or marca:
        pie = ('<div class="pie">' + (f'<div class="fuente">{fuente}</div>' if fuente else "")
               + ('<div class="marca"><div class="handle">@butassihnos</div>'
                  '<div class="web">butassihnos.com.ar</div></div>' if marca else "") + '</div>')
    bg = f'<div class="bg" style="background-image:url({fondo})"></div><div class="ov" style="background:{ov}"></div>' if fondo else ""
    return (f'<!doctype html><html lang="es"><head><meta charset="utf-8"><style>{CSS}</style></head><body>'
            f'{bg}<div class="wrap">{top}{cuerpo}</div>{extra}{pie}</body></html>')


def svg_zona(registros, ancho=920, alto=800):
    with open(os.path.join(AQUI, "assets", "cordoba-departamentos.geojson")) as f:
        feats = json.load(f)["features"]
    k = math.cos(math.radians((LAT0 + LAT1) / 2))
    esc = min(ancho / ((LON1 - LON0) * k), alto / (LAT1 - LAT0))
    ox = (ancho - (LON1 - LON0) * k * esc) / 2
    oy = (alto - (LAT1 - LAT0) * esc) / 2

    def xy(lon, lat):
        return ox + (lon - LON0) * k * esc, oy + (LAT1 - lat) * esc

    def anillos(g):
        return g["coordinates"] if g["type"] == "Polygon" else [r for p in g["coordinates"] for r in p]

    deps = ""
    for f in feats:
        nombre = f["properties"]["departamento"].upper()
        d = ""
        for r in anillos(f["geometry"]):
            pts = [xy(lon, lat) for lon, lat in r]
            d += "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z"
        foco = "TERCERO ARRIBA" in nombre
        deps += (f'<path d="{d}" fill="{"rgba(255,255,255,.14)" if foco else "rgba(255,255,255,.05)"}" '
                 f'stroke="rgba(255,255,255,.45)" stroke-width="{2.2 if foco else 1.4}" stroke-linejoin="round"/>')
    puntos, maxmm = "", max(registros.values())
    for loc, mm in sorted(registros.items(), key=lambda t: t[1]):
        if loc not in COORDS:
            sys.exit(f"Falta la ubicación de '{loc}' en COORDS de lluvia.py")
        lon, lat, lado = COORDS[loc]
        x, y = xy(lon, lat)
        r = 14 + 30 * math.sqrt(mm / maxmm)
        puntos += (f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.0f}" fill="rgba(255,255,255,.22)" stroke="#fff" stroke-width="2.5"/>'
                   f'<circle cx="{x:.0f}" cy="{y:.0f}" r="5" fill="#fff"/>')
        dx, dy, anc = {"der": (r + 12, 0, "start"), "der-alto": (r + 10, -30, "start"), "der-sube": (r + 8, -48, "start"), "izq-alto": (-r - 10, -30, "end"), "izq": (-r - 12, 0, "end"),
                       "arriba": (0, -r - 42, "middle"), "abajo": (0, r + 40, "middle")}[lado]
        puntos += (f'<text x="{x + dx:.0f}" y="{y + dy:.0f}" text-anchor="{anc}" font-family="Open Sans" fill="#fff" stroke="#1f4f22" stroke-width="7" stroke-linejoin="round" paint-order="stroke">'
                   f'<tspan font-size="34" font-weight="800">{mm:g} mm</tspan>'
                   f'<tspan x="{x + dx:.0f}" dy="30" font-size="24" font-weight="600" fill-opacity=".9">{loc}</tspan></text>')
    return (f'<svg viewBox="0 0 {ancho} {alto}" width="{ancho}" height="{alto}" style="overflow:hidden">'
            f'<clipPath id="c"><rect width="{ancho}" height="{alto}" rx="24"/></clipPath>'
            f'<g clip-path="url(#c)">{deps}</g>{puntos}</svg>')


def placas(d):
    """Mismo diseño que el carrusel "La semana en el agro" (resumen.py)."""
    import resumen as R
    f = lambda n: R.fondo_uri(os.path.join(FONDOS, n))
    total = 4 if d.get("alerta") else 3
    fuente = f"Fuente: {d['fuente']}."
    maxloc, maxmm = max(d["registros"].items(), key=lambda t: t[1])
    etiquetas = ["Milímetros", "Detalle"] + (["Alerta"] if d.get("alerta") else [])
    pills = "".join(f'<span class="pill">{x}</span>' for x in etiquetas)
    out = [("1-tapa", R.pagina(1, total,
        f'<div class="eyebrow">Lluvia en la zona · {d["periodo"]}</div>'
        f'<div class="rule"></div><h1 class="xl">Así llovió<br>anoche</h1>'
        f'<div class="sub">Cuánto cayó en cada localidad<br>de la zona.</div>'
        f'<div class="abajo"><div class="temas-t">En este carrusel</div><div class="temas">{pills}</div></div>',
        "", f("lluvia-01.jpg"), "hero", extra='<div class="desliza">Deslizá <span>→</span></div>', full=True))]
    out.append(("2-mapa", R.pagina(2, total,
        f'<div><span class="chip">Milímetros</span></div>'
        f'<div class="t2" style="margin-top:30px">Cuánto llovió en la zona</div>'
        f'<div style="margin-top:34px">{svg_zona(d["registros"], 920, 700)}</div>',
        fuente, f("lluvia-05.jpg"), "dato")))
    det = d["detalles"]
    out.append(("3-detalle", R.pagina(3, total,
        f'<div><span class="chip">Detalle</span></div>'
        f'<div class="dato">{maxmm:g} mm</div><div class="dato-t">el máximo, en {maxloc}</div>'
        f'<div class="t2">{det[0][0]}</div>' + (f'<div class="b2">{det[0][1]}</div>' if det[0][1] else "")
        + "".join(f'<div class="abajo card barra imp" style="margin-top:22px"><div class="imp-t">{t}</div>'
                  f'<div class="imp-b">{x}</div></div>' if i == 0 else
                  f'<div class="card barra imp" style="margin-top:22px"><div class="imp-t">{t}</div>'
                  f'<div class="imp-b">{x}</div></div>' for i, (t, x) in enumerate(det[1:])),
        fuente, f("lluvia-02.jpg"), "dato", full=True)))
    if d.get("alerta"):
        fc, tc = NIVELES[d.get("nivel", "naranja")]
        out.append(("4-alerta", R.pagina(4, total,
            f'<div><span class="chip" style="background:{fc};color:{tc}">Alerta {d.get("nivel", "naranja")}</span></div>'
            f'<div class="t2 solo">{d["alerta"]}</div>'
            f'<div class="b2">Si cambia, te avisamos en nuestras historias.</div>',
            "Fuente: Servicio Meteorológico Nacional.", f("lluvia-03.jpg"), "dato")))
    return out


if __name__ == "__main__":
    with open(sys.argv[1]) as f:
        datos = json.load(f)
    salida = os.path.join(AQUI, "salida", "lluvia", datos["fecha"])
    os.makedirs(salida, exist_ok=True)
    with sync_playwright() as p:
        br = p.chromium.launch()
        pg = br.new_page(viewport={"width": 1080, "height": 1350})
        for nombre, html in placas(datos):
            pg.set_content(html, wait_until="load")
            pg.evaluate("document.fonts.ready")
            pg.wait_for_timeout(200)
            ruta = os.path.join(salida, f"{nombre}.png")
            pg.screenshot(path=ruta)
            print(ruta)
        br.close()
