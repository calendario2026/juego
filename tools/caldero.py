"""Recorta el caldero de tu modelo alquimia.png (sin mesa, sin pócimas vecinas): obj_caldero (grande, para la ventana de alquimia) y obj_caldero_peq (para el laboratorio)."""
import os
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
AQUI = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(AQUI, '..', 'src', 'assets')
im = Image.open(os.path.join(AQUI, 'imagenes_originales', 'modelos', 'alquimia.png')).convert('RGBA')
c = im.crop((672, 452, 896, 716)); a = np.array(c).astype(int)
r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
mesa = (al < 40) | ((r > 150) & (g > 105) & (b > 60) & (r - b > 35) & (r > g) & ~((r > 225) & (g > 90) & (b < 90))) | ((r > 200) & (g > 190) & (b > 150)) | ((g > r + 25) & (g > b + 15) & (r < 120) & (b < 110) & (a[..., 1] < 150))
# fondo = lo que rodea al caldero: se llena desde los bordes por colores de mesa/transparente, parando en el contorno negro
fondo = ndi.binary_propagation(mesa & ndi.binary_dilation(~np.pad(np.ones((1, 1), bool), 0), iterations=0) if False else np.zeros_like(mesa), mask=mesa, border_value=1)
# además se descartan los trozos sueltos (probetas, mortero) quedándonos con la pieza mayor
sol = ~fondo; lab, n = ndi.label(ndi.binary_closing(sol, iterations=2)); 
mayor = lab == (1 + int(np.argmax(ndi.sum(sol, lab, range(1, n + 1))))); mayor = ndi.binary_fill_holes(mayor)
# quita líneas finas (borde de la mesa) y el trozo del mortero que quedaba pegado
m0 = mayor; mayor = ndi.binary_opening(mayor, structure=np.ones((3, 3)), iterations=3); lab, n = ndi.label(mayor); mayor = lab == (1 + int(np.argmax(ndi.sum(mayor, lab, range(1, n + 1)))))
mayor = ndi.binary_dilation(mayor, iterations=3) & m0
out = np.array(c); out[..., 3] = np.where(mayor, 255, 0); o = Image.fromarray(out.astype(np.uint8), 'RGBA'); o = o.crop(o.getbbox())
# borra la varilla horizontal y el borde del mortero que asoman a los lados del caldero
f = o.width / 96; px = o.load()
for x in range(o.width):
    for y in range(o.height):
        if (56 <= y / f < 77 and x / f >= 88) or (60 <= y / f < 71 and x / f <= 9): px[x, y] = (0, 0, 0, 0)
o = o.crop(o.getbbox())
print('caldero', o.size)
def reducir(w, nombre):
    h = round(o.height * w / o.width); o.convert('RGBa').resize((w, h), Image.LANCZOS).convert('RGBA').save(os.path.join(A, 'objetos', nombre + '.png'))
reducir(96, 'obj_caldero'); reducir(26, 'obj_caldero_peq')
