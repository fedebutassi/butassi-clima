"""Stories de efemérides (1080x1920). Uso: python3 efemerides.py  -> salida/efemerides/mate-*.png"""
import base64
import io
import os

from PIL import Image, ImageOps
from playwright.sync_api import sync_playwright

AQUI = os.path.dirname(os.path.abspath(__file__))
ADJ = "/mnt/user-data/attachments/1b707001-20f6-53f1-b996-d79ba6f83276"
FOTO_ATARDECER = f"{ADJ}/9fc65743-image.jpg"
FOTO_MATE = f"{ADJ}/83517177-image.jpg"


def b(p, m):
    with open(p, "rb") as f:
        return f"data:{m};base64," + base64.b64encode(f.read()).decode()


def foto(ruta, w, h, cy=0.5):
    im = ImageOps.exif_transpose(Image.open(ruta)).convert("RGB")
    im = ImageOps.fit(im, (w, h), Image.LANCZOS, centering=(0.5, cy))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=88)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


LOGO = b(os.path.join(AQUI, "stickers", "logo-blanco.png"), "image/png")
FUENTE = b(os.path.join(AQUI, "assets", "fonts", "OpenSans.ttf"), "font/ttf")
IG = ('<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" '
      'stroke-linejoin="round" style="width:30px;height:30px"><rect x="2.5" y="2.5" width="19" height="19" rx="5.5"/>'
      '<circle cx="12" cy="12" r="4.3"/><circle cx="17.6" cy="6.4" r="1.1" fill="#fff" stroke="none"/></svg>')
PIE = (f'<div class="m"><span style="display:flex;align-items:center;gap:8px;font-weight:700">{IG}@butassihnos</span>'
       f'<span style="opacity:.7">·</span><span>butassihnos.com.ar</span></div>')
BASE = f"""
@font-face{{font-family:"Open Sans";src:url({FUENTE});font-weight:300 800}}
*{{margin:0;padding:0;box-sizing:border-box}} html,body{{width:1080px;height:1920px}}
body{{font-family:"Open Sans",Arial,sans-serif;color:#fff;position:relative;overflow:hidden;background:#1A4A1E}}
.bg{{position:absolute;inset:0;background-size:cover;background-position:center}}
.eb{{font-size:34px;font-weight:600;letter-spacing:.12em}}
.rule{{width:96px;height:6px;border-radius:9px;background:#D4A017;margin:22px auto 0}}
.m{{display:flex;justify-content:center;align-items:center;gap:14px;font-size:30px}}
"""


def pag(css, body):
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{BASE}{css}</style></head><body>{body}</body></html>'


# A: atardecer con las manos pasando el mate.
A = pag("""
.ov{position:absolute;inset:0;background:linear-gradient(180deg,rgba(26,74,30,.88) 0%,rgba(26,74,30,.55) 26%,rgba(26,74,30,0) 46%,rgba(26,74,30,0) 62%,rgba(26,74,30,.75) 80%,rgba(26,74,30,.95) 100%)}
.top{position:absolute;top:250px;left:0;right:0;text-align:center}.top img{height:120px}
h1{margin-top:22px;font-size:96px;line-height:1.02;font-weight:800;letter-spacing:-.01em}
.bot{position:absolute;bottom:270px;left:80px;right:80px;text-align:center}
.t{font-size:44px;line-height:1.3;font-weight:600}
.m{margin-top:34px}""",
        f'<div class="bg" style="background-image:url({foto(FOTO_ATARDECER, 1080, 1920, 0.55)})"></div><div class="ov"></div>'
        f'<div class="top"><img src="{LOGO}"><div class="eb" style="margin-top:44px">30 DE NOVIEMBRE</div>'
        '<div class="rule"></div><h1>Día Nacional<br>del Mate</h1></div>'
        '<div class="bot"><div class="t">El primero es para el cebador.<br>Y el &laquo;gracias&raquo;, cuando<br>ya no querés más.</div>' + PIE + '</div>')

# B: primer plano del mate, texto abajo.
B = pag("""
.ov{position:absolute;inset:0;background:linear-gradient(180deg,rgba(26,74,30,.75) 0%,rgba(26,74,30,0) 22%,rgba(26,74,30,0) 48%,rgba(26,74,30,.85) 66%,rgba(26,74,30,.97) 100%)}
.logo{position:absolute;top:250px;left:0;right:0;text-align:center}.logo img{height:100px}
.bot{position:absolute;bottom:270px;left:80px;right:80px;text-align:center}
h1{margin-top:22px;font-size:104px;line-height:1;font-weight:800}
.t{margin-top:36px;font-size:42px;line-height:1.32;font-weight:500}
.m{margin-top:44px}""",
        f'<div class="bg" style="background-image:url({foto(FOTO_MATE, 1080, 1920, 0.55)})"></div><div class="ov"></div>'
        f'<div class="logo"><img src="{LOGO}"></div>'
        '<div class="bot"><div class="eb">30 DE NOVIEMBRE</div><div class="rule"></div>'
        '<h1>Feliz Día<br>del Mate</h1>'
        '<div class="t">El primero de la mañana,<br>antes de salir al lote.</div>' + PIE + '</div>')

# C: bloque verde de marca con la foto enmarcada.
C = pag("""
.top{position:absolute;top:250px;left:0;right:0;text-align:center}.top img{height:100px}
.marco{position:absolute;top:430px;left:90px;right:90px;height:820px;border-radius:40px;overflow:hidden;
  border:6px solid rgba(255,255,255,.9);box-shadow:0 30px 60px -20px rgba(0,0,0,.5)}
.marco div{width:100%;height:100%;background-size:cover;background-position:center}
.bot{position:absolute;top:1300px;left:80px;right:80px;text-align:center}
h1{margin-top:20px;font-size:78px;line-height:1.05;font-weight:800}
.t{margin-top:22px;font-size:36px;line-height:1.35;font-weight:500;opacity:.92}
.m{margin-top:30px}""",
        f'<div class="top"><img src="{LOGO}"></div>'
        f'<div class="marco"><div style="background-image:url({foto(FOTO_ATARDECER, 900, 820, 0.62)})"></div></div>'
        '<div class="bot"><div class="eb">30 DE NOVIEMBRE · DÍA NACIONAL DEL MATE</div><div class="rule"></div>'
        '<h1>Un mate compartido<br>arranca cualquier charla.</h1>' + PIE + '</div>')

# D: interacción, con lugar para el sticker de encuesta de Instagram.
D = pag("""
.ov{position:absolute;inset:0;background:linear-gradient(180deg,rgba(26,74,30,.92) 0%,rgba(26,74,30,.7) 30%,rgba(26,74,30,.25) 50%,rgba(26,74,30,.85) 72%,rgba(26,74,30,.97) 100%)}
.top{position:absolute;top:250px;left:0;right:0;text-align:center}.top img{height:100px}
h1{margin-top:22px;font-size:110px;line-height:1;font-weight:800}
.enc{position:absolute;top:1130px;left:140px;right:140px;height:300px;border:4px dashed rgba(255,255,255,.55);
  border-radius:36px;display:flex;align-items:center;justify-content:center;text-align:center;font-size:30px;opacity:.85}
.bot{position:absolute;bottom:270px;left:80px;right:80px;text-align:center}""",
        f'<div class="bg" style="background-image:url({foto(FOTO_MATE, 1080, 1920, 0.55)})"></div><div class="ov"></div>'
        f'<div class="top"><img src="{LOGO}"><div class="eb" style="margin-top:44px">DÍA NACIONAL DEL MATE</div>'
        '<div class="rule"></div><h1>¿Cómo<br>lo tomás?</h1></div>'
        '<div class="bot">' + PIE + '</div>')

if __name__ == "__main__":
    out = os.path.join(AQUI, "salida", "efemerides")
    os.makedirs(out, exist_ok=True)
    with sync_playwright() as p:
        br = p.chromium.launch()
        pg = br.new_page(viewport={"width": 1080, "height": 1920})
        for n, h in [("dia-del-mate-2026", A), ("mate-b-primer-plano", B), ("mate-c-marco", C), ("mate-d-encuesta", D)]:
            pg.set_content(h, wait_until="load")
            pg.evaluate("document.fonts.ready")
            pg.wait_for_timeout(200)
            pg.screenshot(path=os.path.join(out, f"{n}.png"))
            print(n)
        br.close()
