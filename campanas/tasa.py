"""Campaña "Nueva tasa pesificada a julio 2027": post feed, story y pieza de WhatsApp.
Uso: python3 campanas/tasa.py --fecha 29/12/2026 --tel "3571 XX-XXXX"  -> salida/campanas/tasa/*.png
"""
import argparse, base64, io, os
from PIL import Image, ImageOps
from playwright.sync_api import sync_playwright

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
b64 = lambda p, m: f"data:{m};base64," + base64.b64encode(open(os.path.join(RAIZ, p), "rb").read()).decode()
LOGO = b64("stickers/logo-blanco.png", "image/png")
FUENTE = b64("assets/fonts/OpenSans.ttf", "font/ttf")
FOTO = os.path.join(RAIZ, "assets", "fondos", "siembra", "siembra-04.jpg")


def foto(w, h, cy=0.5):
    im = ImageOps.fit(ImageOps.exif_transpose(Image.open(FOTO)).convert("RGB"), (w, h), Image.LANCZOS, centering=(0.5, cy))
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=88)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def ico(path, size=44, stroke="#fff"):
    return (f'<svg viewBox="0 0 24 24" fill="none" stroke="{stroke}" stroke-width="2" stroke-linecap="round" '
            f'stroke-linejoin="round" style="width:{size}px;height:{size}px;flex-shrink:0">{path}</svg>')


IG = ico('<rect x="2.5" y="2.5" width="19" height="19" rx="5.5"/><circle cx="12" cy="12" r="4.3"/><circle cx="17.6" cy="6.4" r="1.1" fill="#fff" stroke="none"/>', 30)
I_PESO = ico('<path d="M20.6 13.4l-7.2 7.2a2 2 0 0 1-2.8 0l-8-8V3.6h9l9 9a2 2 0 0 1 0 2.8z"/><circle cx="7.5" cy="7.5" r="1.5"/>')
I_CAL = ico('<rect x="3" y="4.5" width="18" height="17" rx="2.5"/><path d="M16 2.5v4M8 2.5v4M3 10h18"/>')
I_CHEQUE = ico('<rect x="2.5" y="5.5" width="19" height="13" rx="2"/><path d="M6 10h7M6 14h4M16 14h2"/>')
I_WA = ('<svg viewBox="0 0 24 24" style="width:52px;height:52px;flex-shrink:0" fill="#fff"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2c-1.5 0-3-.4-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5c-.2 0-.5.1-.7.3-.2.3-.9.9-.9 2.2s.9 2.5 1 2.7c.1.2 1.8 2.8 4.4 3.9 1.6.7 2.3.8 3.1.6.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2-.1-.1-.3-.2-.5-.3z"/></svg>')

BASE = f"""
@font-face{{font-family:"Open Sans";src:url({FUENTE});font-weight:300 800}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{font-family:"Open Sans",Arial,sans-serif;color:#fff;position:relative;overflow:hidden;background:#1A4A1E}}
.bg{{position:absolute;inset:0;background-size:cover;background-position:center}}
.ov{{position:absolute;inset:0}}
.wrap{{position:absolute;display:flex;flex-direction:column;align-items:center;text-align:center}}
.wrap>*{{flex-shrink:0}}
.chip{{display:inline-block;padding:12px 30px;border-radius:9999px;background:#fff;color:#1A4A1E;font-size:28px;font-weight:800;letter-spacing:.14em}}
.titulo{{font-weight:800;line-height:1.08;letter-spacing:-.01em}}
.num{{font-weight:800;line-height:.9;letter-spacing:-.04em;font-variant-numeric:tabular-nums;text-shadow:0 8px 40px rgba(0,0,0,.25)}}
.tasa{{font-weight:700;letter-spacing:.18em;text-transform:uppercase}}
.rule{{width:110px;height:6px;border-radius:9px;background:#D4A017}}
.datos{{font-weight:600}}
.cta{{display:inline-block;background:#fff;color:#1A4A1E;font-weight:800;border-radius:9999px}}
.frost{{display:inline-flex;align-items:center;gap:28px;padding:22px 40px;border-radius:28px;background:rgba(255,255,255,.14);
  border:1.5px solid rgba(255,255,255,.28);backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px)}}
.frost img{{height:70px}}
.frost .h{{display:flex;align-items:center;gap:10px;font-size:30px;font-weight:700}}
.nota{{opacity:.8}}
"""


def pag(w, h, css, body):
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>html,body{{width:{w}px;height:{h}px}}{BASE}{css}</style>'
            f'</head><body>{body}</body></html>')


OV = "background:linear-gradient(180deg,rgba(20,58,24,.90) 0%,rgba(26,74,30,.80) 40%,rgba(20,58,24,.92) 100%)"


def feed(fecha):
    css = """.wrap{left:80px;right:80px;top:84px;bottom:56px}
.titulo{margin-top:40px;font-size:66px}
.num{margin-top:54px;font-size:290px}
.tasa{margin-top:18px;font-size:40px}.rule{margin-top:24px}
.datos{margin-top:34px;font-size:36px}
.cta{margin-top:40px;padding:22px 52px;font-size:36px}
.frost{margin-top:auto}
.nota{margin-top:24px;font-size:21px}"""
    return pag(1080, 1350, css,
        f'<div class="bg" style="background-image:url({foto(1080, 1350)})"></div><div class="ov" style="{OV}"></div>'
        '<div class="wrap"><span class="chip">NUEVA TASA</span>'
        '<div class="titulo">Pesificá tus agroquímicos<br>y pagalos en julio 2027</div>'
        '<div class="num">20,9%</div><div class="tasa">Tasa directa</div><div class="rule"></div>'
        '<div class="datos">Pago al 31/07/2027 · Cheque físico</div>'
        '<div class="cta">Consultanos por DM</div>'
        f'<div class="frost"><img src="{LOGO}"><span class="h">{IG}@butassihnos</span></div>'
        f'<div class="nota">Tasa vigente al {fecha}. Sujeto a aprobación crediticia.</div></div>')


def story(fecha):
    # Zonas seguras: nada importante en los 250 px de arriba ni en los 300 px de abajo.
    css = """.wrap{left:80px;right:80px;top:270px;bottom:320px}
.titulo{font-size:84px}
.num{margin-top:60px;font-size:330px}
.tasa{margin-top:20px;font-size:44px}.rule{margin-top:26px}
.lista{margin-top:60px;display:flex;flex-direction:column;gap:26px;align-items:flex-start}
.lista div{display:flex;align-items:center;gap:22px;font-size:42px;font-weight:600}
.resp{margin-top:56px;font-size:38px;line-height:1.35;font-weight:600}
.hueco{flex:1}
.nota{font-size:24px}
.logo{margin-top:22px}.logo img{height:78px}"""
    return pag(1080, 1920, css,
        f'<div class="bg" style="background-image:url({foto(1080, 1920)})"></div>'
        '<div class="ov" style="background:rgba(26,74,30,.93)"></div>'
        '<div class="wrap"><div class="titulo">Nueva tasa</div>'
        '<div class="num">20,9%</div><div class="tasa">Tasa directa</div><div class="rule"></div>'
        f'<div class="lista"><div>{I_PESO}Precio pesificado</div><div>{I_CAL}Pagás el 31/07/2027</div>'
        f'<div>{I_CHEQUE}Con cheque físico</div></div>'
        '<div class="resp">Respondé esta story y te pasamos<br>las condiciones.</div>'
        '<div class="hueco"></div>'
        '<div class="nota">Sujeto a aprobación crediticia.</div>'
        f'<div class="logo"><img src="{LOGO}"></div></div>')


def whatsapp(fecha, tel):
    # Texto mínimo 32 px para leer en el celular sin zoom.
    css = """.wrap{left:70px;right:70px;top:76px;bottom:52px}
.chip{font-size:32px}
.titulo{margin-top:34px;font-size:68px}
.num{margin-top:40px;font-size:270px}
.tasa{margin-top:14px;font-size:42px}.rule{margin-top:22px}
.datos{margin-top:28px;font-size:40px}
.cta{margin-top:34px;padding:20px 50px;font-size:40px}
.tel{margin-top:24px;display:flex;align-items:center;gap:16px;font-size:46px;font-weight:800}
.frost{margin-top:auto}.frost .h{font-size:32px}
.nota{margin-top:18px;font-size:32px;line-height:1.25}"""
    return pag(1080, 1350, css,
        f'<div class="bg" style="background-image:url({foto(1080, 1350)})"></div><div class="ov" style="{OV}"></div>'
        '<div class="wrap"><span class="chip">NUEVA TASA</span>'
        '<div class="titulo">Agroquímicos pesificados<br>a julio 2027</div>'
        '<div class="num">20,9%</div><div class="tasa">Tasa directa</div><div class="rule"></div>'
        '<div class="datos">Pago al 31/07/2027 · Cheque físico</div>'
        '<div class="cta">Consultá tus condiciones</div>'
        f'<div class="tel">{I_WA}{tel}</div>'
        f'<div class="frost"><img src="{LOGO}"><span class="h">butassihnos.com.ar</span></div>'
        f'<div class="nota">Tasa vigente al {fecha}.<br>Sujeto a aprobación crediticia.</div></div>')


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--fecha", required=True); ap.add_argument("--fecha-envio"); ap.add_argument("--tel", required=True)
    a = ap.parse_args()
    out = os.path.join(RAIZ, "salida", "campanas", "tasa"); os.makedirs(out, exist_ok=True)
    piezas = [("tasa-feed", feed(a.fecha), 1350), ("tasa-story", story(a.fecha), 1920),
              ("tasa-whatsapp", whatsapp(a.fecha_envio or a.fecha, a.tel), 1350)]
    with sync_playwright() as p:
        br = p.chromium.launch()
        for n, h, alto in piezas:
            pg = br.new_page(viewport={"width": 1080, "height": alto})
            pg.set_content(h, wait_until="load"); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(200)
            fondo = pg.evaluate("Math.max(...[...document.querySelectorAll('.wrap>*')].map(e=>e.getBoundingClientRect().bottom))")
            if fondo > alto: print(f"AVISO {n}: se pasa del alto ({fondo:.0f})")
            r = os.path.join(out, f"{n}.png"); pg.screenshot(path=r); print(r); pg.close()
        br.close()
