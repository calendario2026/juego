"""Convierte tu hoja tools/imagenes_originales/chicas_albacara.png en 4 NPC (chica_a, chica_b, chica_c, chica_d) de la terraza del Albacara.
Recorta cada figura (el fondo borroso se quita por nitidez de bordes), usa frente / espalda / lado derecho (el izquierdo es el espejo)."""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sprites_modelos import estatica, retrato, bbox
AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, 'imagenes_originales', 'chicas_albacara.png')).convert('RGB'); a = np.array(im).astype(float); g = a.mean(axis=2)
mag = np.hypot(ndi.sobel(g, axis=1), ndi.sobel(g, axis=0))
f = ndi.binary_opening(ndi.binary_fill_holes(ndi.binary_closing(mag > 60, iterations=2)), iterations=2)
lab, n = ndi.label(f); piezas = []
for k, sl in enumerate(ndi.find_objects(lab), 1):
    m = lab[sl] == k
    if m.sum() < 3000: continue
    x0, y0 = sl[1].start, sl[0].start; rgba = np.dstack([np.array(im)[sl], np.where(m, 255, 0).astype(np.uint8)])
    piezas.append(((x0 + sl[1].stop) / 2, (y0 + sl[0].stop) / 2, Image.fromarray(rgba, 'RGBA')))
# dos figuras pegadas (ancho doble) -> se cortan por la columna más vacía del centro
nuevas = []
for cx, cy, img in piezas:
    if img.width > 140:
        al = np.array(img)[..., 3] > 0; w = img.width; col = al.sum(axis=0); lo, hi = int(w * .35), int(w * .65); corte = lo + int(np.argmin(col[lo:hi]))
        for x0, x1 in ((0, corte), (corte, w)):
            sub = img.crop((x0, 0, x1, img.height)); b = bbox(sub)
            nuevas.append((cx - w / 2 + (x0 + x1) / 2, cy, sub.crop(b)))
    else: nuevas.append((cx, cy, img))
piezas = nuevas
FILAS = [0, 330, 570, 780, 1025]; COLS = [0, 420, 790, 1130, 1600]
def pose(col, fila, k):
    ps = sorted([p for p in piezas if COLS[col] <= p[0] < COLS[col + 1] and FILAS[fila] <= p[1] < FILAS[fila + 1]], key=lambda p: p[0])
    return ps[k][2]
# (fila, frente, espalda, lado derecho) por personaje
CONF = [(1, 0, 1, 2), (1, 0, 1, 2), (1, 0, 1, 2), (0, 0, 1, 2)]
for c, (fila, fr, es, la) in enumerate(CONF):
    frente = pose(c, fila, fr)
    if c == 1:   # la 2ª: espalda 3/4 y lado izquierdo de las filas inferiores (las de arriba están pegadas)
        espalda = pose(c, 3, 1); izq = pose(c, 2, 0); izq = izq.resize((round(izq.width * frente.height / izq.height), frente.height), Image.NEAREST); espalda = espalda.resize((round(espalda.width * frente.height / espalda.height), frente.height), Image.NEAREST); der = izq.transpose(Image.FLIP_LEFT_RIGHT)
    else:
        espalda, der = pose(c, fila, es), pose(c, fila, la); izq = der.transpose(Image.FLIP_LEFT_RIGHT)
    estatica([frente, izq, der, espalda], f'chica_alb_{c + 1}'); retrato(frente, f'chica_alb_{c + 1}')
    print('ok', c + 1, frente.size, der.size)
