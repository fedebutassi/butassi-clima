"""Campaña "Nueva tasa pesificada a julio 2027": post feed, story y pieza de WhatsApp.
Mismo lenguaje visual que las stories de clima y alertas (render.py): fondo verde degradado, logo en
chip blanco, eyebrow con regla dorada, tarjetas translúcidas con ícono y pie con @butassihnos.
Uso: python3 campanas/tasa.py --fecha 29/12/2026 --tel "3571 XX-XXXX"  -> salida/campanas/tasa/*.png
"""
import argparse, base64, io, os, sys
from PIL import Image, ImageOps
from playwright.sync_api import sync_playwright

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
from render import CSS, LOGO  # noqa: E402


FOTO = os.path.join(RAIZ, "assets", "fondos", "siembra", "siembra-04.jpg")


def foto(w, h):
    im = ImageOps.fit(ImageOps.exif_transpose(Image.open(FOTO)).convert("RGB"), (w, h), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=86)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def ico(path, clase="ic"):
    return (f'<svg class="{clase}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" '
            f'stroke-linejoin="round">{path}</svg>')


I_TAG = ico('<path d="M20.6 13.4l-7.2 7.2a2 2 0 0 1-2.8 0l-8-8V3.6h9l9 9a2 2 0 0 1 0 2.8z"/><circle cx="7.5" cy="7.5" r="1.5"/>')
I_CAL = ico('<rect x="3" y="4.5" width="18" height="17" rx="2.5"/><path d="M16 2.5v4M8 2.5v4M3 10h18"/>')
I_CHEQUE = ico('<rect x="2.5" y="5.5" width="19" height="13" rx="2"/><path d="M6 10h7M6 14h4M15.5 14h2.5"/>')
I_PCT = ico('<path d="M19 5L5 19"/><circle cx="6.5" cy="6.5" r="2.5"/><circle cx="17.5" cy="17.5" r="2.5"/>', "ic bd")
I_WA = ('<svg viewBox="0 0 24 24" style="width:56px;height:56px;flex:none" fill="#fff"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2c-1.5 0-3-.4-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5c-.2 0-.5.1-.7.3-.2.3-.9.9-.9 2.2s.9 2.5 1 2.7c.1.2 1.8 2.8 4.4 3.9 1.6.7 2.3.8 3.1.6.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2-.1-.1-.3-.2-.5-.3z"/></svg>')

EXTRA = """
.bg{position:absolute;inset:0;background-size:cover;background-position:center}
.ov{position:absolute;inset:0;background:linear-gradient(165deg,rgba(15,38,17,.94) 0%,rgba(23,54,23,.86) 38%,rgba(34,81,42,.80) 72%,rgba(47,99,48,.86) 100%)}
.badge.tasa{background:#f0c031;color:#173617}
.badge .bd{width:34px;height:34px;stroke-width:2.6}
.ic{stroke:#fff}
.hero{margin-top:40px;padding:44px 48px 46px;display:flex;align-items:flex-end;justify-content:space-between;gap:30px}
.num{font-size:205px;white-space:nowrap;font-weight:800;line-height:.82;letter-spacing:-.05em}
.num-l{padding-bottom:12px;text-align:right;flex:none}
.num-l .t{font-size:34px;font-weight:700;letter-spacing:.09em;text-transform:uppercase}
.num-l .rule{margin:18px 0 0 auto}
.par{display:grid;grid-template-columns:1fr 1fr;gap:24px;margin-top:24px}
.par .card,.lista .card{margin-top:0;padding:34px 38px;display:flex;gap:26px;align-items:center}
.lista{display:flex;flex-direction:column;gap:22px;margin-top:24px}
.cta{margin-top:40px;display:flex;align-items:center;gap:20px;font-size:40px;font-weight:700}
.cta .ar{color:#f0c031}
.tel{margin-top:22px;display:flex;align-items:center;gap:18px;font-size:48px;font-weight:800}
"""


def pagina(w, h, cuerpo, nota, extra="", handle=True):
    marca = ('<div class="handle">@butassihnos</div>' if handle else "") + '<div class="web">butassihnos.com.ar</div>'
    return (f'<!doctype html><html lang="es"><head><meta charset="utf-8"><style>{CSS}{EXTRA}'
            f'html,body{{width:{w}px;height:{h}px}}{extra}</style></head><body>'
            f'<div class="bg" style="background-image:url({foto(w, h)})"></div><div class="ov"></div><div class="wrap">'
            f'<div class="top"><div class="logo"><img src="{LOGO}" alt="Butassi Hermanos"></div>'
            f'<div class="badge tasa">{I_PCT}Nueva tasa</div></div>{cuerpo}</div>'
            f'<div class="pie"><div class="fuente">{nota}</div><div class="marca">{marca}</div></div></body></html>')


HERO = ('<div class="card hero"><div class="num">20,9%</div>'
        '<div class="num-l"><div class="t">Tasa<br>directa</div><div class="rule"></div></div></div>')


def feed(fecha):
    extra = """.wrap{padding:72px 64px 0}.top{margin-bottom:40px}
h1{font-size:76px;margin-top:24px}.pie{bottom:60px;left:64px;right:64px}
.ct{font-size:36px}"""
    cuerpo = ('<div class="eyebrow">Agroquímicos · precio pesificado</div><div class="rule"></div>'
              '<h1>Pesificá tus agroquímicos<br>y pagalos en julio 2027</h1>' + HERO +
              f'<div class="par"><div class="card">{I_CAL}<div class="ct">Pago al<br>31/07/2027</div></div>'
              f'<div class="card">{I_CHEQUE}<div class="ct">Con cheque<br>físico</div></div></div>'
              '<div class="cta">Consultanos por DM <span class="ar">→</span></div>')
    return pagina(1080, 1350, cuerpo, f"Tasa vigente al {fecha}. Sujeto a aprobación crediticia.", extra)


def story(fecha):
    # Zonas seguras: nada importante en los 250 px de arriba ni en los 300 px de abajo.
    extra = """.wrap{padding:260px 72px 0}.pie{bottom:300px}
h1{font-size:100px}.num{font-size:205px}
.hero{margin-top:34px}.lista .card{padding:28px 36px}.lista{gap:18px}.cta{margin-top:30px}"""
    cuerpo = ('<div class="eyebrow">Agroquímicos</div><div class="rule"></div><h1>Nueva tasa</h1>' + HERO +
              f'<div class="lista"><div class="card">{I_TAG}<div class="ct">Precio pesificado</div></div>'
              f'<div class="card">{I_CAL}<div class="ct">Pagás el 31/07/2027</div></div>'
              f'<div class="card">{I_CHEQUE}<div class="ct">Con cheque físico</div></div></div>'
              '<div class="cta" style="font-size:38px;line-height:1.3">Respondé esta story y te pasamos las condiciones.</div>')
    return pagina(1080, 1920, cuerpo, "Sujeto a aprobación crediticia.", extra)


def whatsapp(fecha, tel):
    # Sin DM ni Instagram. Texto mínimo 32 px para leer en el celular sin zoom.
    extra = """.wrap{padding:68px 60px 0}.top{margin-bottom:36px}
.eyebrow{font-size:32px}h1{font-size:70px;margin-top:22px}.hero{margin-top:34px;padding:40px 44px 42px}
.num{font-size:195px}.ct{font-size:38px}.par .card{padding:30px 34px}
.cta{margin-top:32px;font-size:42px}
.pie{bottom:54px;left:60px;right:60px}.fuente{font-size:32px;padding-bottom:20px;margin-bottom:20px}
.web{font-size:34px;color:#fff;font-weight:700}"""
    cuerpo = ('<div class="eyebrow">Precio pesificado</div><div class="rule"></div>'
              '<h1>Agroquímicos pesificados<br>a julio 2027</h1>' + HERO +
              f'<div class="par"><div class="card">{I_CAL}<div class="ct">Pago al<br>31/07/2027</div></div>'
              f'<div class="card">{I_CHEQUE}<div class="ct">Con cheque<br>físico</div></div></div>'
              f'<div class="cta">Consultá tus condiciones <span class="ar">→</span></div>'
              f'<div class="tel">{I_WA}{tel}</div>')
    return pagina(1080, 1350, cuerpo, f"Tasa vigente al {fecha}. Sujeto a aprobación crediticia.", extra, handle=False)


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
            fin = pg.evaluate("Math.max(...[...document.querySelectorAll('.wrap>*')].map(e=>e.getBoundingClientRect().bottom))")
            pie = pg.evaluate("document.querySelector('.pie').getBoundingClientRect().top")
            if fin > pie - 20: print(f"AVISO {n}: el contenido ({fin:.0f}) pisa el pie ({pie:.0f})")
            r = os.path.join(out, f"{n}.png"); pg.screenshot(path=r); print(r); pg.close()
        br.close()
