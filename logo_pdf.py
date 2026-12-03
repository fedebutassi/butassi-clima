"""Logo Butassi (recuadro verde) con Instagram y web, en PDF. Uso: python3 logo_pdf.py -> salida/logo-butassi.pdf"""
import base64, os
from playwright.sync_api import sync_playwright
AQUI = os.path.dirname(os.path.abspath(__file__))
b = lambda p, m: f"data:{m};base64," + base64.b64encode(open(os.path.join(AQUI, p), "rb").read()).decode()
WEB = ('<svg viewBox="0 0 24 24" fill="none" stroke="#1B823B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" '
       'style="width:6mm;height:6mm"><circle cx="12" cy="12" r="10"/><path d="M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20"/>'
       '<path d="M2 12h20"/></svg>')
LOGO, FUENTE = b("assets/logo.png", "image/png"), b("assets/fonts/OpenSans.ttf", "font/ttf")
IG = ('<svg viewBox="0 0 24 24" fill="none" stroke="#1B823B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" '
      'style="width:6mm;height:6mm"><rect x="2.5" y="2.5" width="19" height="19" rx="5.5"/><circle cx="12" cy="12" r="4.3"/>'
      '<circle cx="17.6" cy="6.4" r="1.1" fill="#1B823B" stroke="none"/></svg>')
HTML = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:"Open Sans";src:url({FUENTE});font-weight:300 800}}
@page{{size:130mm 100mm;margin:0}}*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:130mm;height:100mm;font-family:"Open Sans",Arial,sans-serif;color:#1B823B;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:7mm}}
.caja{{width:110mm;height:62mm;flex-direction:column;gap:3.5mm;border:1.6mm solid #2E7D32;border-radius:7mm;display:flex;align-items:center;justify-content:center}}
.caja img{{width:82mm}}
.bajada{{font-size:11pt;font-weight:700;letter-spacing:.08em;color:#D4A017}}
.datos{{display:flex;align-items:center;gap:5mm;font-size:13pt}}
.ig{{display:flex;align-items:center;gap:2mm;font-weight:700}}
</style></head><body>
<div class="caja"><img src="{LOGO}"><div class="bajada">SERVICIOS DE APOYO AGRÍCOLA</div></div>
<div class="datos"><span class="ig">{IG}@butassihnos</span><span style="opacity:.6">·</span><span class="ig">{WEB}butassihnos.com.ar</span></div>
</body></html>"""
if __name__ == "__main__":
    out = os.path.join(AQUI, "salida"); os.makedirs(out, exist_ok=True)
    with sync_playwright() as p:
        br = p.chromium.launch(); pg = br.new_page(); pg.set_content(HTML, wait_until="load"); pg.evaluate("document.fonts.ready")
        pg.pdf(path=os.path.join(out, "logo-butassi.pdf"), width="130mm", height="100mm", print_background=True); br.close()
    print("ok")
