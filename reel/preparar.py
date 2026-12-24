"""Arma las props del reel de lluvia a partir del mismo JSON del carrusel.

Uso: python3 reel/preparar.py datos/lluvia_AAAA-MM-DD.json salida.json

Reusa las coordenadas de lluvia.py y lluvia_madrugada.py, la proyección del mapa y la fórmula del radio
de los círculos (14 + 30 * raíz(mm / máximo)), así el reel y el carrusel muestran exactamente lo mismo.
Valida los campos, ubica las etiquetas del mapa para que no se pisen y avisa qué elementos se omiten.
"""
import json
import math
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, RAIZ)
import lluvia as L  # noqa: E402
import lluvia_madrugada as LM  # noqa: E402  (suma coordenadas a L.COORDS y define SIN_ESTACION)

ANCHO_MAPA = 870
ALTO_MAX_MAPA = 740
F_MM, F_LOC, F_GRIS = 36, 28, 28  # tamaños de letra de las etiquetas del mapa
avisos = []


def falla(msg):
    sys.exit(f"ERROR: {msg}")


def validar(d):
    for campo in ("fecha", "dia", "titulo", "registros", "que_paso", "cta", "fuente"):
        if not d.get(campo):
            falla(f'falta el campo "{campo}" en el JSON')
    regs = d["registros"]
    if not isinstance(regs, dict) or not regs:
        falla('"registros" tiene que ser un objeto {localidad: mm} con al menos una localidad')
    for loc, v in regs.items():
        if not isinstance(v, (int, float)) or v < 0:
            falla(f'el valor de "{loc}" en "registros" no es un número válido: {v!r}')
        if loc not in L.COORDS:
            falla(f'falta la ubicación de "{loc}" en COORDS (lluvia.py / lluvia_madrugada.py)')
    for loc in d.get("sin_estacion", []):
        if loc not in LM.SIN_ESTACION:
            falla(f'falta la ubicación de "{loc}" en SIN_ESTACION (lluvia_madrugada.py)')
        if loc in regs:
            falla(f'"{loc}" está en "registros" y en "sin_estacion" a la vez')
    if not isinstance(d["que_paso"], list) or not all(isinstance(x, list) and len(x) == 2 for x in d["que_paso"]):
        falla('"que_paso" tiene que ser una lista de pares ["Título", "Texto"]')
    if len(d["que_paso"]) > 3:
        falla('"que_paso" tiene más de 3 tarjetas: en el reel entran 2 o 3')
    if d.get("bbox") and len(d["bbox"]) != 4:
        falla('"bbox" tiene que ser [lon_oeste, lon_este, lat_sur, lat_norte]')
    if not d.get("bajada"):
        avisos.append('no hay "bajada": la portada sale sin la línea de horario')
    if not d.get("cierre_ranking"):
        avisos.append('no hay "cierre_ranking": el ranking sale sin la frase de cierre')
    if not d.get("nota_mapa"):
        avisos.append('no hay "nota_mapa": el mapa sale sin la aclaración del período')


def proyeccion(ancho):
    k = math.cos(math.radians((L.LAT0 + L.LAT1) / 2))
    alto = min(ALTO_MAX_MAPA, round(ancho * (L.LAT1 - L.LAT0) / ((L.LON1 - L.LON0) * k)))
    esc = min(ancho / ((L.LON1 - L.LON0) * k), alto / (L.LAT1 - L.LAT0))
    ox = (ancho - (L.LON1 - L.LON0) * k * esc) / 2
    oy = (alto - (L.LAT1 - L.LAT0) * esc) / 2
    return alto, lambda lon, lat: (ox + (lon - L.LON0) * k * esc, oy + (L.LAT1 - lat) * esc)


def departamentos(xy):
    with open(os.path.join(RAIZ, "assets", "cordoba-departamentos.geojson")) as f:
        feats = json.load(f)["features"]
    out = []
    for f in feats:
        g = f["geometry"]
        anillos = g["coordinates"] if g["type"] == "Polygon" else [r for p in g["coordinates"] for r in p]
        d = "".join("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in (xy(lon, lat) for lon, lat in r)) + "Z" for r in anillos)
        out.append({"d": d, "foco": "TERCERO ARRIBA" in f["properties"]["departamento"].upper()})
    return out


def mm(v):
    return f"{v:.1f}".replace(".", ",")


def caja(lx, ly, anchor, ancho, arriba, abajo, aire=5):
    x0 = lx if anchor == "start" else lx - ancho if anchor == "end" else lx - ancho / 2
    return (x0 - aire, ly - arriba - aire, x0 + ancho + aire, ly + abajo + aire)


def pisa(a, b):
    return max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))


def pisa_circulo(c, x, y, r):
    nx, ny = min(max(x, c[0]), c[2]), min(max(y, c[1]), c[3])
    return max(0, r - math.hypot(x - nx, y - ny)) ** 2


def opciones(it):
    """Posiciones posibles de la etiqueta: las clásicas de lluvia.py y una corona de ángulos a dos distancias."""
    r = it["r"]
    if it["gris"]:
        base = {"der": (r + 10, 9, "start"), "izq": (-r - 10, 9, "end"), "arriba": (0, -r - 12, "middle"),
                "abajo": (0, r + 30, "middle"), "der-alto": (r + 8, -14, "start"), "izq-alto": (-r - 8, -14, "end")}
        medio, arr = 7, 22
    else:
        base = {"der": (r + 12, 0, "start"), "izq": (-r - 12, 0, "end"), "arriba": (0, -r - 46, "middle"),
                "abajo": (0, r + 38, "middle"), "der-alto": (r + 10, -30, "start"), "izq-alto": (-r - 10, -30, "end"),
                "der-sube": (r + 8, -48, "start"), "der-bajo": (r + 10, 30, "start"), "izq-bajo": (-r - 10, 30, "end")}
        medio, arr = 5, 30
    out = [(k, *v) for k, v in base.items()]
    for dist in ((r + 14, r + 40, r + 72, r + 105) if it["gris"] else (r + 14, r + 40, r + 66)):
        for i in range(16):
            a = math.radians(i * 22.5)
            cx, cy = math.cos(a) * dist, -math.sin(a) * dist
            anc = "start" if cx > dist * 0.35 else "end" if cx < -dist * 0.35 else "middle"
            out.append((f"ang{i}d{dist}", round(cx), round(cy + medio), anc))
    if it["lado"] in base:
        out.sort(key=lambda o: o[0] != it["lado"])
    return out


def medida(it):
    if it["gris"]:
        return len(it["loc"]) * F_GRIS * 0.56, 22, 8
    return max(len(mm(it["mm"]) + " mm") * F_MM * 0.6, len(it["loc"]) * F_LOC * 0.56), 30, 40


def ubicar(items, ancho, alto):
    """Ubica las etiquetas sin que se pisen: arranca por la posición preferida de COORDS y corrige en varias pasadas."""
    circulos = [(it["x"], it["y"], it["r"]) for it in items]

    def costo(it, op, otras):
        w, arr, ab = medida(it)
        _, dx, dy, anc = op
        c = caja(it["x"] + dx, it["y"] + dy, anc, w, arr, ab)
        k = sum(pisa(c, o) for o in otras)
        k += sum(pisa_circulo(c, *ci) * 4 for ci in circulos)
        k += (max(0, 6 - c[0]) + max(0, c[2] - (ancho - 6)) + max(0, 6 - c[1]) + max(0, c[3] - (alto - 6))) * 1000
        return k, c

    ops = {id(it): opciones(it) for it in items}

    def lejos(it, op):
        """Castigo por alejar la etiqueta: a las grises les cuesta poco; a las de dato, bastante."""
        if not op[0].startswith("ang"):
            return 0
        d = int(op[0].split("d")[1]) - it["r"]
        if d <= 45:
            return 0
        return (8 if it["gris"] else 120) * (d / 60)

    def pasada(orden):
        elegida = {id(it): 0 for it in items}
        cajas = {}
        for _ in range(40):
            cambio = False
            for it in orden:
                otras = [c for k, c in cajas.items() if k != id(it)]
                mejor = None
                for i, op in enumerate(ops[id(it)]):
                    k, c = costo(it, op, otras)
                    k += i * 0.01 + lejos(it, op)
                    if mejor is None or k < mejor[0]:
                        mejor = (k, i, c)
                if mejor[1] != elegida[id(it)] or id(it) not in cajas:
                    cambio = True
                elegida[id(it)], cajas[id(it)] = mejor[1], mejor[2]
            if not cambio:
                break
        total = sum(costo(it, ops[id(it)][elegida[id(it)]], [c for k, c in cajas.items() if k != id(it)])[0] for it in items)
        return total, elegida

    # Varias pasadas con distinto orden (fijo, para que el resultado sea siempre el mismo); queda la mejor.
    import random as _r
    base = sorted(items, key=lambda t: -t["prioridad"])
    mejor = pasada(base)
    gen = _r.Random(7)
    for _ in range(40):
        if mejor[0] < 1:
            break
        orden = base[:]
        gen.shuffle(orden)
        intento = pasada(orden)
        if intento[0] < mejor[0]:
            mejor = intento
    elegida = mejor[1]
    # Control final sin margen de aire: lo que de verdad se pisa en pantalla.
    finales = {}
    for it in items:
        w, arr, ab = medida(it)
        op = ops[id(it)][elegida[id(it)]]
        finales[id(it)] = caja(it["x"] + op[1], it["y"] + op[2], op[3], w, arr, ab, aire=0)
    for it in items:
        op = ops[id(it)][elegida[id(it)]]
        c = finales[id(it)]
        k = sum(pisa(c, o) for kk, o in finales.items() if kk != id(it))
        k += sum(pisa_circulo(c, *ci) for ci in circulos)
        if k >= 20:
            avisos.append(f'la etiqueta de "{it["loc"]}" se superpone con otra: revisá el mapa')
        it.update(lx=round(it["x"] + op[1]), ly=round(it["y"] + op[2]), anchor=op[3])
        # Etiqueta lejos del círculo: una línea fina la une con su localidad.
        if op[0].startswith("ang") and int(op[0].split("d")[1]) > it["r"] + 45:
            w, arr, ab = medida(it)
            c = caja(it["lx"], it["ly"], op[3], w, arr, ab, aire=4)
            nx, ny = min(max(it["x"], c[0]), c[2]), min(max(it["y"], c[1]), c[3])
            dist = math.hypot(nx - it["x"], ny - it["y"]) or 1
            ex, ey = it["x"] + (nx - it["x"]) / dist * it["r"], it["y"] + (ny - it["y"]) / dist * it["r"]
            it["guia"] = [round(ex), round(ey), round(nx), round(ny)]


def mapa(d):
    alto, xy = proyeccion(ANCHO_MAPA)
    regs = d["registros"]
    maximo = max(regs.values()) or 1
    items = []
    for loc, v in regs.items():
        lon, lat, lado = L.COORDS[loc]
        x, y = xy(lon, lat)
        items.append({"loc": loc, "mm": v, "x": round(x), "y": round(y), "r": round(14 + 30 * math.sqrt(v / maximo)),
                      "lado": lado, "gris": False, "prioridad": v})
    for loc in d.get("sin_estacion", []):
        lon, lat, lado = LM.SIN_ESTACION[loc]
        x, y = xy(lon, lat)
        items.append({"loc": loc, "x": round(x), "y": round(y), "r": 8, "lado": lado, "gris": True, "prioridad": -1})
    for it in items:
        if not (0 <= it["x"] <= ANCHO_MAPA and 0 <= it["y"] <= alto):
            falla(f'"{it["loc"]}" queda fuera del recorte del mapa (bbox)')
    ubicar(items, ANCHO_MAPA, alto)
    limpiar = lambda it: {k: it[k] for k in ("loc", "x", "y", "r", "lx", "ly", "anchor", "guia") if k in it} | (
        {"mm": it["mm"]} if not it["gris"] else {})
    return {"w": ANCHO_MAPA, "h": alto, "deps": departamentos(xy),
            "puntos": [limpiar(i) for i in items if not i["gris"]],
            "grises": [limpiar(i) for i in items if i["gris"]]}


def lineas(t):
    return [x.strip() for x in t.replace("<br/>", "<br>").replace("<br />", "<br>").split("<br>") if x.strip()]


def main():
    d = json.load(open(sys.argv[1]))
    validar(d)
    if d.get("bbox"):
        L.LON0, L.LON1, L.LAT0, L.LAT1 = d["bbox"]
    regs = sorted(d["registros"].items(), key=lambda t: -t[1])
    props = {
        "fecha": d["fecha"],
        "dia": d["dia"],
        "titulo": lineas(d["titulo"]),
        "bajada": d.get("bajada"),
        "destacado": d.get("destacado"),
        "maxLoc": regs[0][0],
        "maxMm": regs[0][1],
        "registros": [{"loc": k, "mm": v} for k, v in regs],
        "mapa": mapa(d),
        "notaMapa": d.get("nota_mapa"),
        "cierreRanking": d.get("cierre_ranking"),
        "quePaso": d["que_paso"],
        "cta": lineas(d["cta"]),
        "fuente": d["fuente"],
        "alertaSmn": any(t.strip().lower() == "hoy" for t, _ in d["que_paso"]),
    }
    json.dump(props, open(sys.argv[2], "w"), ensure_ascii=False)
    for a in avisos:
        print(f"AVISO: {a}")


if __name__ == "__main__":
    main()
