"""Stories de lluvia (1080x1920): 1) datos por localidad, 2) interacción con lugar para el sticker de pregunta.
Uso: python3 lluvia_story.py datos/story_lluvia_AAAA-MM-DD.json -> salida/lluvia/<fecha>/story-1-datos.png, story-2-pregunta.png
"""
import base64, io, json, os, sys
from PIL import Image, ImageOps
from playwright.sync_api import sync_playwright

AQUI = os.path.dirname(os.path.abspath(__file__))
FONDOS = os.path.join(AQUI, "assets", "fondos", "lluvia")


def b64(p, m):
    return f"data:{m};base64," + base64.b64encode(open(p, "rb").read()).decode()


def fondo(n, cy=0.5):
    im = ImageOps.fit(ImageOps.exif_transpose(Image.open(os.path.join(FONDOS, n))).convert("RGB"), (1080, 1920),
                      Image.LANCZOS, centering=(0.5, cy))
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=86)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


LOGO = b64(os.path.join(AQUI, "stickers", "logo-blanco.png"), "image/png")
FUENTE = b64(os.path.join(AQUI, "assets", "fonts", "OpenSans.ttf"), "font/ttf")
IG = ('<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" '
      'style="width:30px;height:30px"><rect x="2.5" y="2.5" width="19" height="19" rx="5.5"/><circle cx="12" cy="12" r="4.3"/>'
      '<circle cx="17.6" cy="6.4" r="1.1" fill="#fff" stroke="none"/></svg>')
PIE = (f'<div class="pie"><span style="display:flex;align-items:center;gap:8px;font-weight:700">{IG}@butassihnos</span>'
       '<span style="opacity:.6">·</span><span>butassihnos.com.ar</span></div>')
CSS = f"""
@font-face{{font-family:"Open Sans";src:url({FUENTE});font-weight:300 800}}
*{{margin:0;padding:0;box-sizing:border-box}}html,body{{width:1080px;height:1920px}}
body{{font-family:"Open Sans",Arial,sans-serif;color:#fff;position:relative;overflow:hidden;background:#1A4A1E}}
.bg{{position:absolute;inset:0;background-size:cover;background-position:center}}
.ov{{position:absolute;inset:0}}
.wrap{{position:absolute;left:80px;right:80px;top:230px;bottom:250px;display:flex;flex-direction:column}}
.wrap>*{{flex-shrink:0}}
.logo img{{height:92px}}
.rule{{width:96px;height:6px;border-radius:9px;background:#D4A017;margin-top:28px}}
h1{{margin-top:26px;font-size:86px;line-height:1.04;font-weight:800;letter-spacing:-.01em}}
.baj{{margin-top:20px;font-size:34px;font-weight:500;opacity:.92}}
.card{{margin-top:40px;background:#fff;border-radius:28px;padding:14px 40px;border-top:10px solid #2E7D32;color:#1A4A1E}}
.fila{{display:grid;grid-template-columns:300px 1fr 120px;align-items:center;gap:18px;padding:13px 0;border-top:2px solid #DCE5DC}}
.fila:first-child{{border-top:0}}
.fila .n{{font-size:33px;font-weight:700;white-space:nowrap}}
.fila .t{{height:24px;border-radius:9999px;background:#EEF3EE;overflow:hidden}}
.fila .t i{{display:block;height:100%;border-radius:9999px;background:linear-gradient(135deg,#4CAF50,#2E7D32)}}
.fila .v{{font-size:33px;font-weight:700;text-align:right;font-variant-numeric:tabular-nums}}
.fila.cero .n,.fila.cero .v{{color:#7A8F7A}}
.nota{{margin-top:34px;font-size:32px;line-height:1.38;font-weight:500}}
.fte{{margin-top:auto;font-size:24px;opacity:.75}}
.pie{{position:absolute;left:0;right:0;bottom:170px;display:flex;justify-content:center;align-items:center;gap:14px;font-size:30px}}
.grande{{font-size:120px;line-height:1;font-weight:800;margin-top:30px}}
.abajo{{margin-top:auto;font-size:34px;line-height:1.4;font-weight:600;text-align:center}}
"""


def pag(body):
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{body}</body></html>'


def stories(d):
    mx = max(v for _, v in d["registros"]) or 1
    filas = "".join(f'<div class="fila{" cero" if v == 0 else ""}"><div class="n">{n}</div>'
                    f'<div class="t"><i style="width:{v / mx * 100:.1f}%"></i></div><div class="v">{v:g} mm</div></div>'
                    for n, v in d["registros"])
    s1 = pag(f'<div class="bg" style="background-image:url({fondo("lluvia-03.jpg")})"></div>'
             '<div class="ov" style="background:linear-gradient(180deg,rgba(26,74,30,.93),rgba(26,74,30,.86) 50%,rgba(26,74,30,.96))"></div>'
             f'<div class="wrap"><div class="logo"><img src="{LOGO}"></div><div class="rule"></div>'
             f'<h1>{d["titulo"]}</h1><div class="baj">{d["bajada"]}</div>'
             f'<div class="card">{filas}</div><div class="nota">{d["nota"]}</div>'
             f'<div class="fte">{d["fuente"]}</div></div>{PIE}')
    # Hueco libre entre el título y el texto de abajo para el sticker de pregunta de Instagram.
    s2 = pag(f'<div class="bg" style="background-image:url({fondo("lluvia-01.jpg", 0.6)})"></div>'
             '<div class="ov" style="background:linear-gradient(180deg,rgba(26,74,30,.95) 0%,rgba(26,74,30,.7) 30%,rgba(26,74,30,.45) 52%,rgba(26,74,30,.85) 72%,rgba(26,74,30,.97) 100%)"></div>'
             f'<div class="wrap" style="align-items:center;text-align:center"><div class="logo"><img src="{LOGO}"></div>'
             f'<div class="rule"></div><div class="grande">{d["pregunta_titulo"]}</div>'
             f'<div class="abajo">{d["sin_estacion"]}</div></div>{PIE}')
    return [("story-1-datos", s1), ("story-2-pregunta", s2)]


if __name__ == "__main__":
    d = json.load(open(sys.argv[1]))
    out = os.path.join(AQUI, "salida", "lluvia", d["fecha"]); os.makedirs(out, exist_ok=True)
    with sync_playwright() as p:
        br = p.chromium.launch(); pg = br.new_page(viewport={"width": 1080, "height": 1920})
        for n, h in stories(d):
            pg.set_content(h, wait_until="load"); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(200)
            r = os.path.join(out, f"{n}.png"); pg.screenshot(path=r); print(r)
        br.close()
