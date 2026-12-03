"""Vectoriza la B del logo (assets/logo.png) a assets/b-isotipo.svg para el isotipo de perfil en alta."""
import os
import numpy as np, potrace
from PIL import Image, ImageFilter
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
im = Image.open(os.path.join(RAIZ, "assets", "logo.png")).convert("RGBA").crop((0, 0, 168, 196))
fondo = Image.new("RGBA", (188, 216), (0, 0, 0, 0)); fondo.paste(im, (10, 10)); im = fondo
a = np.array(im).astype(float); alfa = a[..., 3] * ((a[..., 1] - a[..., 0]) > 30)
K = 12
g = Image.fromarray(alfa.astype("uint8")).resize((188 * K, 216 * K), Image.BICUBIC).filter(ImageFilter.GaussianBlur(K * 1.1))
bm = np.array(g) > 128
path = potrace.Bitmap(~bm).trace(turdsize=50, alphamax=1.2, opticurve=True, opttolerance=1.0)
d = []
for c in path:
    s = c.start_point; d.append(f"M{s.x/K-10:.2f},{s.y/K-10:.2f}")
    for seg in c.segments:
        if seg.is_corner:
            d.append(f"L{seg.c.x/K-10:.2f},{seg.c.y/K-10:.2f}L{seg.end_point.x/K-10:.2f},{seg.end_point.y/K-10:.2f}")
        else:
            d.append(f"C{seg.c1.x/K-10:.2f},{seg.c1.y/K-10:.2f} {seg.c2.x/K-10:.2f},{seg.c2.y/K-10:.2f} {seg.end_point.x/K-10:.2f},{seg.end_point.y/K-10:.2f}")
    d.append("Z")
open(os.path.join(RAIZ, "assets", "b-isotipo.svg"), "w").write(
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 168 196"><path fill-rule="evenodd" d="{"".join(d)}"/></svg>')
print("ok", len(path))
