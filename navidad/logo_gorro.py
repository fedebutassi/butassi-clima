"""Logo Butassi con gorro navideño (gorro dibujado en SVG, propio). Uso: python3 navidad/logo_gorro.py"""
import base64, os
from playwright.sync_api import sync_playwright

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
def b64(p):
    return "data:image/png;base64," + base64.b64encode(open(p, "rb").read()).decode()

GORRO = """<svg viewBox="0 0 300 210" style="overflow:visible;display:block" xmlns="http://www.w3.org/2000/svg">
 <path d="M200 44 C150 40 95 66 52 116 L72 130 C110 92 160 72 218 64 Z" fill="#B71C1C"/>
 <path d="M78 168 C86 96 146 44 214 40 C252 38 276 96 284 168 Z" fill="#D32F2F"/>
 <path d="M206 50 C236 52 256 96 264 150 L250 152 C244 106 228 70 206 50 Z" fill="#E57373" opacity=".55"/>
 <g fill="#fff"><circle cx="52" cy="124" r="20"/><circle cx="38" cy="116" r="11"/><circle cx="64" cy="110" r="11"/>
  <circle cx="36" cy="134" r="11"/><circle cx="66" cy="138" r="11"/><circle cx="52" cy="144" r="10"/><circle cx="50" cy="104" r="10"/></g>
 <rect x="62" y="150" width="236" height="46" rx="23" fill="#fff"/>
 <rect x="72" y="178" width="218" height="12" rx="6" fill="#E3E8E3"/>
</svg>"""

def html(logo, fondo):
    return f"""<!doctype html><html><head><style>*{{margin:0;padding:0}}html,body{{background:{fondo}}}
#x{{position:relative;width:863px;height:441px;display:inline-block}}
#x img{{position:absolute;left:60px;bottom:0;width:803px}}
#g{{position:absolute;left:38px;top:4px;width:250px;transform:rotate(-14deg);transform-origin:50% 80%}}
</style></head><body><div id="x"><img src="{logo}"><div id="g">{GORRO}</div></div></body></html>"""

if __name__ == "__main__":
    out = os.path.join(RAIZ, "salida", "navidad"); os.makedirs(out, exist_ok=True)
    verde, blanco = b64(os.path.join(RAIZ, "assets", "logo.png")), b64(os.path.join(RAIZ, "stickers", "logo-blanco.png"))
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(device_scale_factor=3, viewport={"width": 1000, "height": 700})
        for nombre, logo, fondo, transp in [("logo-navidad.png", verde, "transparent", True),
                                            ("logo-navidad-fondo-blanco.png", verde, "#fff", False),
                                            ("logo-navidad-blanco.png", blanco, "transparent", True),
                                            ("logo-navidad-fondo-verde.png", blanco, "#1A4A1E", False)]:
            pg.set_content(html(logo, fondo)); pg.wait_for_timeout(150)
            pg.locator("#x").screenshot(path=os.path.join(out, nombre), omit_background=transp); print(nombre)
        b.close()
