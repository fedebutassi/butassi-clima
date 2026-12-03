"""Foto de perfil de @butassihnos en alta (2160 px), con y sin gorro navideño. Uso: python3 navidad/perfil.py"""
import os, re, sys
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import base64
GORRO_PNG = "data:image/png;base64," + base64.b64encode(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "gorro.png"), "rb").read()).decode()
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = re.search(r'd="([^"]+)"', open(os.path.join(RAIZ, "assets", "b-isotipo.svg")).read()).group(1)
VERDE = "#1EA74D"

def html(gorro, borde=False, color=VERDE, sombra=True, anillo=10):
    # Con gorro la B baja y se achica un poco para dejarle lugar arriba.
    bw, bl, bt = (700, 205, 210) if gorro else (780, 160, 120)
    g = (f'<img src="{GORRO_PNG}" style="position:absolute;left:250px;top:70px;width:600px;transform:rotate(-8deg)">'
         if gorro else "")
    trazo = ' stroke="#111" stroke-width="5" stroke-linejoin="round" paint-order="stroke"' if borde else ""
    return f"""<!doctype html><html><head><style>*{{margin:0;padding:0}}html,body{{background:transparent}}</style></head><body>
<div id="x" style="position:relative;width:1080px;height:1080px;border-radius:50%;background:#fff;overflow:hidden;
 box-shadow:inset 0 0 0 {anillo}px #111">
 <svg viewBox="0 0 168 196" style="position:absolute;left:{bl}px;top:{bt}px;width:{bw}px;overflow:visible;
  {"filter:drop-shadow(0 0 9px rgba(0,0,0,.28))" if sombra else ""}"><path fill="{color}" fill-rule="evenodd" d="{D}"{trazo}/></svg>{g}
</div></body></html>"""

if __name__ == "__main__":
    out = os.path.join(RAIZ, "salida", "navidad"); os.makedirs(out, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(device_scale_factor=2, viewport={"width": 1080, "height": 1080})
        for n, gorro, borde in [("perfil-b-alta.png", False, False), ("perfil-b-navidad.png", True, False),
                                 ("perfil-b-borde.png", False, True)]:
            pg.set_content(html(gorro, borde))
            pg.wait_for_timeout(150)
            pg.locator("#x").screenshot(path=os.path.join(out, n), omit_background=True); print(n)
        # B del logo completo, mismo verde (#1B823B), sin sombra, con anillo negro.
        for n in ["perfil-b-logo.png"]:
            pg.set_content(html(False, color="#1B823B", sombra=False, anillo=22)); pg.wait_for_timeout(150)
            pg.locator("#x").screenshot(path=os.path.join(out, n), omit_background=True); print(n)
        b.close()
