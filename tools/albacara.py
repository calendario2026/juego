"""Interior PROVISIONAL del Albacara = la terraza (recorte de tools/imagenes_originales/albacara_terraza.png).
Genera src/assets/albacara_interior.png y public/data/maps/albacara.json. Cuando haya un modelo definitivo, sustituye la imagen
y ajusta LIBRE / MESAS (zonas por las que se puede andar, en píxeles de la imagen original)."""
import json, os
from PIL import Image
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.join(AQUI, '..')
CROP = (270, 130, 1080, 640); ESC = 0.5
im = Image.open(os.path.join(AQUI, 'imagenes_originales', 'albacara_terraza.png')).convert('RGB').crop(CROP)
W, H = int(im.width * ESC), int(im.height * ESC)
im.resize((W, H), Image.LANCZOS).save(os.path.join(RAIZ, 'src', 'assets', 'albacara_interior.png'))
# zonas transitables (píxeles de la imagen original) y mesas que bloquean
LIBRE = [(535, 285, 897, 398), (640, 236, 897, 290), (510, 390, 568, 458), (510, 440, 772, 592), (895, 385, 965, 425)]
MESAS = [(570, 300, 618, 332), (725, 285, 775, 318), (830, 295, 885, 330), (645, 350, 700, 385), (780, 350, 832, 385),
         (570, 455, 622, 490), (670, 475, 722, 510), (568, 510, 620, 545), (640, 240, 700, 262)]
C = 2; gw, gh = (W + C - 1) // C, (H + C - 1) // C
g = [[True] * gw for _ in range(gh)]
def aw(x, y): return (x - CROP[0]) * ESC, (y - CROP[1]) * ESC
for r, val in ((LIBRE, False), (MESAS, True)):
    for x0, y0, x1, y1 in r:
        a, b = aw(x0, y0); c, d = aw(x1, y1)
        for cy in range(int(b // C), int(d // C) + 1):
            for cx in range(int(a // C), int(c // C) + 1):
                if 0 <= cy < gh and 0 <= cx < gw: g[cy][cx] = val
def rle(f):
    out, n, cur = '', 0, f[0]
    for v in f:
        if v == cur: n += 1
        else: out += f'{n}{"#" if cur else "."}'; n, cur = 1, v
    return out + f'{n}{"#" if cur else "."}'
sx, sy = aw(925, 405)    # llegada desde la calle
px0, py0 = aw(800, 236)  # pared de pintadas: el muro del fondo de la terraza
mapa = {
 "_ayuda": "Interior PROVISIONAL del Albacara (la terraza). Generado por tools/albacara.py; para tu imagen definitiva sustituye albacara_interior.png y rehaz mascara/puntos.",
 "nombre": "El Albacara (terraza)", "tamano": [(W + 15) // 16, (H + 15) // 16], "fondo": "albacara_interior",
 "celda": C, "mascara": [rle(f) for f in g], "bloques": [], "objetos": [], "puntos": [],
 "puertas": [{"caja": {"x": round(aw(940, 392)[0]), "y": round(aw(940, 392)[1]), "w": 22, "h": 18}, "solido": False, "destino": "baeza", "dx": 26, "dy": 11, "mirar": "left", "texto": "Salir a la calle"}],
 "npcs": [], "entrada": [404, 180], "llegada": {"x": int(sx // 16), "y": int(sy // 16), "mirar": "left"},
 "_pared": {"x": round(px0), "y": round(py0 - 3), "w": 45, "h": 12},
}
json.dump(mapa, open(os.path.join(RAIZ, 'public', 'data', 'maps', 'albacara.json'), 'w'), ensure_ascii=False, indent=1)
print('ok', W, H, mapa['llegada'], mapa['_pared'], mapa['puertas'][0]['caja'])
