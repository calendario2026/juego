"""Convierte TUS modelos (tools/imagenes_originales/modelos/*.png) en hojas de sprites del juego:
src/assets/personajes/<id>.png (192x256 = 4x4 fotogramas de 48x64; filas: abajo, izquierda, derecha, arriba) y retratos en src/assets/retratos.
Los modelos de 4 filas x 4 pasos se usan tal cual; los de una sola pose por dirección repiten la pose."""
import os, sys, json
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
AQUI = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(AQUI, 'imagenes_originales', 'modelos'); A = os.path.join(AQUI, '..', 'src', 'assets')
PERS = os.path.join(A, 'personajes'); RET = os.path.join(A, 'retratos'); os.makedirs(PERS, exist_ok=True); os.makedirs(RET, exist_ok=True)
FW, FH, ALTO = 48, 64, 59

def sin_blanco(im, umbral=232):
    a = np.array(im.convert('RGB')).astype(int); lab, _ = ndi.label(a.min(axis=2) >= umbral)
    borde = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(borde)); return Image.fromarray(np.dstack([a.astype(np.uint8), np.where(bg, 0, 255).astype(np.uint8)]), 'RGBA')
def duro(im, u=110):
    a = np.array(im.convert('RGBA')); a[..., 3] = np.where(a[..., 3] >= u, 255, 0); return Image.fromarray(a, 'RGBA')
def bbox(im):
    ys, xs = np.where(np.array(im)[..., 3] > 0); return (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1) if len(xs) else None
def recorte(im, caja): c = im.crop(caja); b = bbox(c); return c.crop(b) if b else c
def poner(sprite, esc, bob=0):
    """Pega un recorte escalado en un fotograma 48x64: centrado y con los pies en la fila 61."""
    w, h = max(1, round(sprite.width * esc)), max(1, round(sprite.height * esc))
    if w > FW: h = round(h * FW / w); w = FW
    s = sprite.convert('RGBa').resize((w, h), Image.LANCZOS).convert('RGBA')
    a = np.array(s); a[..., 3] = np.where(a[..., 3] >= 120, 255, 0); s = Image.fromarray(a, 'RGBA')
    f = Image.new('RGBA', (FW, FH), (0, 0, 0, 0)); f.alpha_composite(s, ((FW - w) // 2, 62 - h - bob)); return f
def hoja(filas, nombre):
    """filas = 4 listas de 4 recortes. Escala común para todo el personaje."""
    alt = sorted(r.height for f in filas for r in f)[len(filas) * 2]; esc = ALTO / alt
    out = Image.new('RGBA', (FW * 4, FH * 4))
    for i, f in enumerate(filas):
        for j, r in enumerate(f): out.alpha_composite(poner(r, esc), (j * FW, i * FH))
    out.save(os.path.join(PERS, nombre + '.png')); return out
def celdas(im, caja, n=4):
    x0, y0, x1, y1 = caja; cw, ch = (x1 - x0) / n, (y1 - y0) / n
    return [[recorte(im, (round(x0 + c * cw), round(y0 + r * ch), round(x0 + (c + 1) * cw), round(y0 + (r + 1) * ch))) for c in range(n)] for r in range(n)]
def retrato(frente, nombre, lado=96):
    """Cabeza y hombros del recorte frontal -> retrato cuadrado."""
    w, h = frente.size; t = int(h * .60); cab = frente.crop((0, 0, w, t)); s = max(cab.width, cab.height)
    cuad = Image.new('RGBA', (s, s), (0, 0, 0, 0)); cuad.alpha_composite(cab, ((s - cab.width) // 2, 0))
    cuad.convert('RGBa').resize((lado, lado), Image.LANCZOS).convert('RGBA').save(os.path.join(RET, f'retrato_{nombre}.png'))
def estatica(pose4, nombre):
    """4 poses (abajo, izquierda, derecha, arriba) -> hoja con 4 fotogramas por fila (los pasos alternan con un saltito)."""
    alt = sorted(p.height for p in pose4)[2]; esc = ALTO / alt; out = Image.new('RGBA', (FW * 4, FH * 4))
    for i, p in enumerate(pose4):
        for j in range(4): out.alpha_composite(poner(p, esc, bob=2 if j % 2 else 0), (j * FW, i * FH))
    out.save(os.path.join(PERS, nombre + '.png'))

def cargar(n, blanco): im = Image.open(os.path.join(M, n + '.png')); return sin_blanco(im) if blanco else duro(im)
def hojas_4x4():
    for nom in ['alcalde', 'loco', 'portero', 'rogelio']:
        im = cargar(nom, True); b = bbox(im); f = celdas(im, b); hoja(f, nom); retrato(f[0][0], nom)
    # cura: los pasos pequeños están abajo a la izquierda
    im = cargar('cura', True); f = celdas(im, (280, 360, 830, 990)); hoja(f, 'sacerdote'); retrato(recorte(im, (300, 20, 560, 360)), 'sacerdote')
    # manifestantes: 4 personajes (columnas) x 4 direcciones (filas)
    im = cargar('manifestantes', False); b = bbox(im); c = celdas(im, b)
    for k, nom in enumerate(['manif_a', 'manif_b', 'manif_lider', 'manif_c']):
        estatica([c[r][k] for r in range(4)], nom); retrato(c[0][k], nom)
def pool():
    im = cargar('npcs', False); a = np.array(im)[..., 3] > 0
    lab, n = ndi.label(ndi.binary_dilation(a, iterations=6)); cajas = []
    for k, sl in enumerate(ndi.find_objects(lab)):
        c = recorte(im, (sl[1].start, sl[0].start, sl[1].stop, sl[0].stop))
        if c.height > 40: cajas.append((sl[1].start, sl[0].start, sl[1].stop, sl[0].stop))
    cajas.sort(key=lambda b: (round((b[1] + b[3]) / 2 / 150), b[0])); filas = {}
    for b in cajas: filas.setdefault(round((b[1] + b[3]) / 2 / 150), []).append(b)
    idx = 0; info = []
    for r, fl in sorted(filas.items()):
        fl.sort(); bloques = [[fl[0]]]
        for b in fl[1:]:
            (bloques[-1].append(b) if b[0] - bloques[-1][-1][2] < 22 else bloques.append([b]))
        for bl in bloques:
            poses = [recorte(im, b) for b in bl]
            if len(poses) < 3: continue
            idx += 1; lado_a = poses[2]; lado_b = poses[3] if len(poses) > 3 else lado_a.transpose(Image.FLIP_LEFT_RIGHT)
            estatica([poses[0], lado_a, lado_b, poses[1]], f'npc_{idx:02d}'); retrato(poses[0], f'npc_{idx:02d}'); info.append((idx, len(poses)))
    print('pool', info)
if __name__ == '__main__': hojas_4x4(); pool()

def objetos():
    """Sacos de ingredientes, caldero y tren, recortados de tus modelos."""
    O = os.path.join(A, 'objetos'); os.makedirs(O, exist_ok=True)
    im = cargar('alquimia', False); a = np.array(im)[..., 3] > 0
    lab, _ = ndi.label(ndi.binary_dilation(a, iterations=8)); cajas = sorted([(s[1].start, s[0].start, s[1].stop, s[0].stop) for s in ndi.find_objects(lab)], key=lambda b: (b[1] > 420, b[0]))
    print('alquimia', cajas)
    def guardar(c, nombre, ancho):
        c = recorte(im, c); h = round(c.height * ancho / c.width); c.convert('RGBa').resize((ancho, h), Image.LANCZOS).convert('RGBA').save(os.path.join(O, nombre + '.png'))
    for c, n in zip(cajas[:3], ['obj_saco_blanco', 'obj_saco_negro', 'obj_saco_amarillo']): guardar(c, n, 26)
    guardar(cajas[3], 'obj_mesa_alquimia', 96)
    guardar((690, 495, 880, 712), 'obj_caldero', 40)
    t = cargar('tren', False); b = bbox(t); t = t.crop(b); h = round(t.height * 150 / t.width)
    t.convert('RGBa').resize((150, h), Image.LANCZOS).convert('RGBA').save(os.path.join(A, 'tren_turistico.png'))
    # retrato de Marta: la cabeza del fotograma frontal de tu hoja
    pm = Image.open(os.path.join(A, 'protagonista.png')).convert('RGBA').crop((0, 0, 48, 64)); pm = pm.crop(bbox(pm)); retrato(pm, 'marta')
if __name__ == '__main__': objetos()

def escenarios():
    """Interiores y fotogramas hechos con sprites del juego (las imágenes originales NO se enseñan tal cual)."""
    F = os.path.join(A, 'fotos'); os.makedirs(F, exist_ok=True)
    for viejo in ('plaza_manifestantes', 'instituto_polvora', 'villa_abierta_foto', 'manif_marchan'):
        try: os.remove(os.path.join(F, viejo + '.png'))
        except OSError: pass
    def abrir(n): return Image.open(os.path.join(M, n + '.png')).convert('RGB')
    lab = abrir('laboratorio'); lab.resize((round(lab.width * .26), round(lab.height * .26)), Image.LANCZOS).save(os.path.join(A, 'laboratorio_interior.png'))
    abrir('villa_abierta').resize((430, 287), Image.LANCZOS).save(os.path.join(A, 'casa_parque_abierta.png'))
    abrir('instituto_polvora').resize((614, 410), Image.LANCZOS).save(os.path.join(A, 'instituto_interior_polvora.png'))
    # icono del polvo: el mortero de tu mesa de alquimia
    al = cargar('alquimia', False); mo = recorte(al, (895, 565, 995, 695)); mo.convert('RGBa').resize((28, round(mo.height * 28 / mo.width)), Image.LANCZOS).convert('RGBA').save(os.path.join(A, 'objetos', 'obj_polvo.png'))


def flecha():
    """Flecha amarilla que señala hacia abajo (marcador de objetivos)."""
    from PIL import ImageDraw
    im = Image.new('RGBA', (16, 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = [(5, 0), (10, 0), (10, 9), (15, 9), (7.5, 19), (0, 9), (5, 9)]
    d.polygon(pts, fill=(255, 205, 40, 255), outline=(90, 50, 20, 255)); im.save(os.path.join(A, 'objetos', 'obj_flecha.png'))

def fotos_manif(F):
    """Fotogramas de la manifestación y de la marcha, montados con los sprites del juego sobre el Paseo de Baeza oscurecido.
    La pancarteras, los carteles y el megáfono se recortan de tu imagen PLAZA_CON_MANIFESTANTES (solo esos objetos)."""
    mapa = Image.open(os.path.join(A, 'baeza_mapa.png')).convert('RGB').crop((218, 662, 602, 878))
    px = np.array(mapa).astype(float) * .42; yy, xx = np.mgrid[0:216, 0:384]
    px *= (1 - .45 * np.clip(np.hypot((xx - 192) / 192, (yy - 108) / 108), 0, 1))[..., None]
    base = Image.fromarray(px.astype(np.uint8)).convert('RGBA')
    pl = Image.open(os.path.join(M, 'plaza_manifestantes.png')).convert('RGBA')
    def obj(caja, ancho):
        c = pl.crop(caja); return c.convert('RGBa').resize((ancho, round(c.height * ancho / c.width)), Image.LANCZOS).convert('RGBA')
    pancarta = obj((645, 701, 875, 801), 104); cartel1 = obj((495, 589, 570, 672), 38); cartel2 = obj((940, 645, 1020, 732), 38)
    def mega():  # megáfono: pixeles claros/rojos de la zona de la boca del líder
        c = np.array(pl.crop((764, 640, 814, 686)))[..., :3].astype(int); br = c.min(axis=2); rojo = (c[..., 0] > 170) & (c[..., 1] < 110) & (c[..., 2] < 110)
        m = (br > 205) | rojo; m = ndi.binary_dilation(m, iterations=1) & ((c.max(axis=2) < 90) | m) | m
        lab, n = ndi.label(m); mayor = lab == (1 + int(np.argmax(ndi.sum(m, lab, range(1, n + 1))))) if n else m
        o = np.array(pl.crop((764, 640, 814, 686))); o[..., 3] = np.where(ndi.binary_dilation(mayor, iterations=1), 255, 0); im = Image.fromarray(o, 'RGBA'); return im.crop(bbox(im))
    mg = mega(); mg = mg.convert('RGBa').resize((max(1, round(mg.width * .55)), max(1, round(mg.height * .55))), Image.LANCZOS).convert('RGBA')
    def spr(n, esc=1.0):
        f = Image.open(os.path.join(PERS, n + '.png')).convert('RGBA').crop((0, 0, 48, 64))
        return f.resize((round(48 * esc), round(64 * esc)), Image.NEAREST) if esc != 1 else f
    def pegar(lienzo, im, x, y): lienzo.alpha_composite(im, (round(x - im.width / 2), round(y - im.height))) if 0 <= round(y) else None
    def con_cartel(lienzo, cartel, x, ypies, esc=1.0):
        from PIL import ImageDraw
        top = ypies - round(64 * esc); d = ImageDraw.Draw(lienzo); d.line([(x + 10, top + 14), (x + 10, top - 6)], fill=(110, 70, 40, 255), width=2); pegar(lienzo, cartel, x + 10, top + 2)
    def sacar(lienzo, nombre):
        lienzo.convert('RGB').resize((1152, 648), Image.NEAREST).quantize(256, dither=Image.NONE).save(os.path.join(F, nombre + '.png'), optimize=True)
    # 1) manifestándose: pancartas y megáfono
    f = base.copy(); sombra = Image.new('RGBA', (30, 8), (0, 0, 0, 80))
    for n, x in (('manif_a', 70), ('manif_b', 126), ('manif_c', 266)): f.alpha_composite(sombra, (x - 15, 146)); 
    con_cartel(f, cartel1, 70, 150); pegar(f, spr('manif_a'), 70, 150); pegar(f, spr('manif_b'), 126, 148)
    pegar(f, spr('manif_lider'), 196, 130); pegar(f, pancarta, 196, 152); pegar(f, mg, 214, 104)
    con_cartel(f, cartel2, 266, 150); pegar(f, spr('manif_c'), 266, 150); sacar(f, 'foto_plaza')
    # 2) se marchan Paseo abajo (tres fotogramas, cada uno más cerca y más abajo)
    for k, (dy, esc) in enumerate(((100, 1.0), (150, 1.1), (210, 1.25))):
        f = base.copy()
        for n, x, c in (('manif_a', 80, cartel1), ('manif_b', 140, None), ('manif_lider', 204, None), ('manif_c', 268, cartel2)):
            xx = 192 + (x - 192) * esc; yy = dy + (6 if n in ('manif_b', 'manif_c') else 0)
            if c is not None: con_cartel(f, c, round(xx), yy, esc)
            pegar(f, spr(n, esc), xx, yy)
        sacar(f, f'foto_marchan{k + 1}')
if __name__ == '__main__': escenarios(); flecha()
