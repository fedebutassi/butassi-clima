"""Saludos de Navidad: feed (1080x1350) y story (1080x1920), uno por fondo.
Uso: python3 navidad/saludos.py -> salida/navidad/saludo-N-feed.png, saludo-N-story.png
"""
import base64, io, os
from PIL import Image, ImageOps
from playwright.sync_api import sync_playwright

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
b64 = lambda p, m: f"data:{m};base64," + base64.b64encode(open(os.path.join(RAIZ, p), "rb").read()).decode()
LOGO = b64("stickers/logo-blanco.png", "image/png")
FUENTE = b64("assets/fonts/OpenSans.ttf", "font/ttf")

SALUDOS = [
    # fondo, centrado vertical de la foto, título, texto
    ("navidad-01.jpg", 0.45, "Feliz Navidad",
     "Gracias por confiar en nosotros este año.<br>Que la mesa esté llena y la familia, cerca."),
    ("navidad-02.jpg", 0.5, "Felices Fiestas",
     "Brindamos por los que trabajan la tierra<br>todo el año. Que el 2027 traiga<br>buenas lluvias y buenas cosechas."),
    ("navidad-03.jpg", 0.5, "Feliz Navidad",
     "Les deseamos una Navidad en paz<br>y un nuevo año lleno de trabajo<br>y buenas noticias para el campo."),
    # 4: Año Nuevo, mismo estilo que el saludo 1.
    ("navidad-03.jpg", 0.5, "Feliz 2027",
     "Que el año nuevo traiga buenas lluvias,<br>buenas cosechas y mucho trabajo.<br>Gracias por acompañarnos."),
]


def foto(n, w, h, cy):
    im = Image.open(os.path.join(RAIZ, "assets", "fondos", "navidad", n)).convert("RGB")
    im = ImageOps.fit(im, (w, h), Image.LANCZOS, centering=(0.5, cy))
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=88)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def html(n, cy, titulo, texto, w, h):
    story = h > 1500
    top, bot = (250, 270) if story else (90, 90)
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:"Open Sans";src:url({FUENTE});font-weight:300 800}}
*{{margin:0;padding:0;box-sizing:border-box}}html,body{{width:{w}px;height:{h}px}}
body{{font-family:"Open Sans",Arial,sans-serif;color:#fff;position:relative;overflow:hidden;background:#1A4A1E}}
.bg{{position:absolute;inset:0;background:url({foto(n, w, h, cy)}) center/cover}}
.ov{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(14,40,17,.72) 0%,rgba(14,40,17,.15) 24%,rgba(14,40,17,.15) 42%,rgba(14,40,17,.82) 66%,rgba(14,40,17,.95) 100%)}}
.halo{{position:absolute;left:50%;top:{top - 120}px;width:760px;height:{400}px;transform:translateX(-50%);background:radial-gradient(ellipse at center,rgba(14,40,17,.85) 0%,rgba(14,40,17,.55) 40%,rgba(14,40,17,0) 70%)}}
.logo{{position:absolute;top:{top}px;left:0;right:0;text-align:center}}.logo img{{height:{110 if story else 96}px}}
.txt{{position:absolute;left:70px;right:70px;bottom:{bot}px;text-align:center}}
h1{{font-size:{130 if story else 112}px;line-height:1;font-weight:800;letter-spacing:-.01em;text-shadow:0 4px 30px rgba(0,0,0,.35)}}
.rule{{width:110px;height:6px;border-radius:9px;background:#D4A017;margin:34px auto 0}}
p{{margin-top:34px;font-size:{40 if story else 36}px;line-height:1.42;font-weight:500}}
.firma{{margin-top:{56 if story else 44}px;font-size:28px;font-weight:600;letter-spacing:.06em;opacity:.9}}
</style></head><body><div class="bg"></div><div class="ov"></div>
<div class="halo"></div><div class="logo"><img src="{LOGO}"></div>
<div class="txt"><h1>{titulo}</h1><div class="rule"></div><p>{texto}</p>
<div class="firma">@butassihnos · butassihnos.com.ar</div></div></body></html>"""


if __name__ == "__main__":
    out = os.path.join(RAIZ, "salida", "navidad"); os.makedirs(out, exist_ok=True)
    with sync_playwright() as p:
        br = p.chromium.launch()
        for fmt, (w, h) in [("feed", (1080, 1350)), ("story", (1080, 1920))]:
            pg = br.new_page(viewport={"width": w, "height": h})
            for i, s in enumerate(SALUDOS, 1):
                pg.set_content(html(*s, w, h), wait_until="load"); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(200)
                r = os.path.join(out, f"saludo-{i}-{fmt}.png"); pg.screenshot(path=r); print(r)
        br.close()


# Más opciones, solo story, sin referencias al campo.
OPCIONES = [
    ("navidad-final", "navidad-01.jpg", 0.45, "Feliz Navidad",
     "Gracias por confiar en nosotros este año.<br>Les deseamos una Navidad con la mesa<br>llena, la familia cerca y muchos<br>motivos para brindar."),
    ("navidad-a", "navidad-01.jpg", 0.45, "Feliz Navidad",
     "Que estos días sean de mesa larga,<br>abrazos y tiempo con los que más querés."),
    ("navidad-b", "navidad-01.jpg", 0.45, "Felices Fiestas",
     "Gracias por cada charla, cada llamado<br>y cada confianza de este año.<br>Que lo festejes con los tuyos."),
    ("navidad-c", "navidad-01.jpg", 0.45, "Feliz Navidad",
     "Les deseamos una noche de paz,<br>encuentros y brindis compartidos."),
    ("anio-nuevo-a", "navidad-03.jpg", 0.5, "Feliz 2027",
     "Gracias por un año de trabajo compartido.<br>Que el que empieza nos siga<br>encontrando juntos."),
    ("anio-nuevo-b", "navidad-03.jpg", 0.5, "Feliz Año Nuevo",
     "Brindamos por los proyectos que vienen<br>y por la gente que nos acompaña."),
    ("anio-nuevo-c", "navidad-03.jpg", 0.5, "Feliz 2027",
     "Que sea un año de salud,<br>buenos momentos y metas cumplidas."),
]


def opciones():
    out = os.path.join(RAIZ, "salida", "navidad", "opciones"); os.makedirs(out, exist_ok=True)
    with sync_playwright() as p:
        br = p.chromium.launch(); pg = br.new_page(viewport={"width": 1080, "height": 1920})
        for nombre, *s in OPCIONES:
            pg.set_content(html(*s, 1080, 1920), wait_until="load"); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(200)
            r = os.path.join(out, f"story-{nombre}.png"); pg.screenshot(path=r); print(r)
        br.close()
