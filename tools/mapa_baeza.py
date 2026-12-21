"""Mapa de Baeza a partir de la imagen tools/imagenes_originales/baeza_mapa.png
  python3 tools/mapa_baeza.py            -> copia la imagen al juego y recalcula por colores DÓNDE SE PUEDE ANDAR (calles y plazas)
  python3 tools/mapa_baeza.py --definir  -> además reescribe puertas, personajes, zonas y puntos de interés (borra tus cambios en baeza.json)
Las coordenadas de DEFINICION están en píxeles de la imagen original (1672 x 941). En el juego se usa a tamaño real (ESC=1)."""
import json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.join(AQUI, '..')
ORIGEN = os.path.join(AQUI, 'imagenes_originales', 'baeza_mapa.png'); DESTINO = os.path.join(RAIZ, 'src', 'assets', 'baeza_mapa.png')
JSON_MAPA = os.path.join(RAIZ, 'public', 'data', 'maps', 'baeza.json')
ESC = 1; CELDA = 2  # la imagen se usa a tamaño real; cada casilla de colisión mide 2 px

# Zonas que se fuerzan (x0, y0, x1, y1 en píxeles de imagen) cuando el color no basta
BLOQUEAR = [(270, 590, 860, 632)]  # fachadas y toldos de la plaza grande, que el color confunde con suelo
LIBRE = [(412, 168, 450, 300),   # escaleras rojas de arriba a la izquierda
         (688, 236, 762, 262),   # escalones de la catedral
         (1240, 138, 1332, 192)] # pista deportiva del parque
LIBRE += [(1250, 296, 1340, 335), (1258, 335, 1330, 398)]  # plaza de acceso a la casa y plaza de la fuente
BLOQUEAR2 = [(431, 190, 434, 296), (1283, 340, 1315, 374),  # barandilla; fuente del parque
             (1150, 316, 1210, 362), (1236, 205, 1352, 292),
             (252, 148, 412, 296), (165, 150, 251, 298)]  # el Albacara y las casas de su lado oeste (sus muros y tejados no se pisan)  # templete; casa del parque (sin su puerta)
import math
# Caminos del parque que se siguen a pie aunque las copas de los árboles tapen un poco la tierra (polilíneas en píxeles de imagen, ancho en píxeles)
ANCHO_CAMINO = 16
CAMINOS = [
  [(1170, 200), (1392, 200)],                              # camino de arriba
  [(1170, 200), (1170, 245), (1187, 268), (1215, 290)],    # sendero de la izquierda
  [(1103, 303), (1250, 303)],                              # camino de abajo, lado oeste (hasta la puerta del parque)
  [(1340, 304), (1480, 304)],                              # camino de abajo, lado este (hasta la puerta del parque)
  [(1236, 163), (1236, 312)],                              # camino junto a la casa
  [(1392, 200), (1418, 303)],                              # camino de la derecha
  [(1280, 182), (1280, 203)],                              # de la pista al camino
  [(1237, 312), (1220, 336)],                              # del camino al templete
  [(1180 + 42 * math.cos(a / 16 * 2 * math.pi), 340 + 42 * math.sin(a / 16 * 2 * math.pi)) for a in range(17)],  # vuelta al templete
  [(1340, 336), (1400, 336), (1440, 360)],                 # césped de la derecha
]
SEMILLAS = [(1293, 412), (1200, 202), (1285, 165), (330, 925), (1000, 930), (1640, 700)]  # puntos del parque que cuentan aunque el color los separe  # barandilla central de las escaleras rojas
PARQUE = [(1096, 126, 1500, 428), (250, 858, 1000, 941), (880, 868, 1672, 941), (1620, 470, 1672, 941)]  # parque y olivares  # recinto del parque: aquí también se anda por césped y tierra
INICIO = (740, 275)  # punto de la plaza de la catedral: solo se puede andar por lo que conecta con él

DEFINICION = {
  # Sitios donde aparece el jugador al salir de cada edificio (píxeles de la imagen, justo delante de la puerta)
  'salidas': {'casa_marta': (1547, 824), 'casa_parque': (1293, 298), 'catedral': (726, 262), 'instituto': (520, 510), 'villa_kunterbunt': (636, 642)},
  'puertas': [  # (nombre, caja imagen, destino, texto, casilla de llegada dentro del edificio, hacia donde mira)
    ('casa_marta', (1540, 796, 1554, 814), 'casa_marta', 'Entrar en Casa de Marta', (17, 7, 'down')),
    ('casa_parque', (1285, 280, 1302, 292), 'casa_parque', 'Entrar en la casa del parque', (22, 14, 'left')),
    ('catedral', (718, 226, 734, 239), 'catedral', 'Entrar en la catedral', (10, 31, 'up')),
    ('instituto', (512, 486, 528, 504), 'instituto', 'Entrar en el IES Santísima Trinidad', (19, 23, 'up')),
  ] + [('cerrada', (x - 6, 616, x + 6, 636), None, 'Abrir', None) for x in (575, 636, 670, 755, 837)],
  'puntos': [  # (caja imagen, dialogo, texto)
    ((742, 296, 792, 344), 'santamaria', 'Mirar'), ((958, 582, 1014, 618), 'leones', 'Mirar'),
    ((1048, 548, 1094, 580), 'puerta_jaen', 'Mirar'), ((922, 556, 946, 580), 'populo', 'Mirar'),
    ((756, 482, 782, 508), 'jabalquinto', 'Mirar'), ((396, 486, 412, 506), 'seminario', 'Mirar'),
    ((516, 690, 636, 766), 'monumento', 'Mirar'), ((410, 630, 490, 662), 'kiosco', 'Mirar'),
    ((640, 665, 812, 728), 'infantil', 'Mirar'), ((1255, 785, 1292, 815), 'toros', 'Mirar'),
    ((1280, 336, 1318, 378), 'fuente_parque', 'Mirar'), ((1146, 312, 1214, 366), 'templete', 'Mirar'),
  ],
  'zonas': [('Parque de Baeza', (1096, 126, 1500, 428)), ('Plaza de Santa María', (600, 258, 900, 362)), ('Plaza del Pópulo', (885, 570, 1100, 655)),
            ('Plaza de la Constitución', (250, 555, 860, 870)), ('Plaza de Toros', (1130, 660, 1475, 840)), ('Instituto', (340, 365, 670, 515)),
            ('Casa de Marta', (1480, 670, 1630, 840))],
  'npcs': [('vecina', (470, 700), 'down', 'quieto', 0, 'vecina'), ('vecino', (780, 345), 'left', 'pasear', 4, 'vecino'),
           ('guia', (940, 620), 'left', 'girar', 0, 'guia'), ('estudiante', (330, 470), 'down', 'pasear', 4, 'estudiante'),
           ('vecino', (650, 785), 'down', 'pasear', 4, 'paseante'), ('vecina', (330, 760), 'down', 'girar', 0, 'olivos'),
           ('vecina', (1400, 310), 'left', 'pasear', 4, 'paseante_parque')],
  'objetos': [('parada', (1592, 700), 'parada')],
}

def calcular_libre(im):
    a = np.array(im.convert('RGB')).astype(int); mx = a.max(2); mn = a.min(2); sat = (mx - mn) / np.maximum(mx, 1)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    m = (sat < 0.22) & (mx > 80) & (mx < 230) & ~((G > R + 6) & (G > B + 10))  # gris de calles y plazas, sin verdes
    m = ndi.median_filter(m.astype(np.uint8), size=5).astype(bool)
    m = ndi.binary_closing(m, structure=np.ones((3, 3)), iterations=4)
    m = ndi.binary_opening(m, structure=np.ones((3, 3)), iterations=2)
    # parque: tierra y césped claro se pisan; copas de árboles, setos, casa y fuentes no
    import matplotlib.colors as mc
    hsv = mc.rgb_to_hsv(a / 255.0); H, S, V = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    dirt = (H > 0.06) & (H < 0.15) & (S > 0.35) & (V > 0.7)
    grass = (H >= 0.15) & (H < 0.33) & (V > 0.5) & (S > 0.35)
    p = np.zeros_like(m)
    tan = (H > 0.04) & (H < 0.2) & (S > 0.08) & (S <= 0.35) & (V > 0.6)
    for x0, y0, x1, y1 in PARQUE: p[y0:y1, x0:x1] = (dirt | grass | tan | m)[y0:y1, x0:x1]
    p = ndi.binary_closing(p, structure=np.ones((3, 3)), iterations=1)
    p = ndi.binary_opening(p, structure=np.ones((3, 3)), iterations=2)
    m = m | p
    for x0, y0, x1, y1 in BLOQUEAR: m[y0:y1, x0:x1] = False
    for x0, y0, x1, y1 in LIBRE: m[y0:y1, x0:x1] = True
    from PIL import ImageDraw
    cam = Image.new('L', (m.shape[1], m.shape[0]), 0); d = ImageDraw.Draw(cam)
    for pl in CAMINOS:
        d.line([(int(x), int(y)) for x, y in pl], fill=255, width=ANCHO_CAMINO, joint='curve')
        for x, y in pl: d.ellipse([x - ANCHO_CAMINO / 2, y - ANCHO_CAMINO / 2, x + ANCHO_CAMINO / 2, y + ANCHO_CAMINO / 2], fill=255)
    m |= np.array(cam) > 0
    for x0, y0, x1, y1 in BLOQUEAR2: m[y0:y1, x0:x1] = False
    lab, n = ndi.label(m); id_ = lab[INICIO[1], INICIO[0]]
    if not id_: raise SystemExit(f'INICIO {INICIO} no está en una zona transitable')
    ids = {id_} | {lab[y, x] for x, y in SEMILLAS if lab[y, x]}
    res = np.isin(lab, list(ids))
    Image.fromarray((res * 255).astype(np.uint8)).save(os.path.join(AQUI, 'libre_debug.png'))
    return res

def rejilla(libre, ancho_px, alto_px):
    c = CELDA // ESC  # píxeles de imagen por casilla
    H = alto_px // 16 * 16 // CELDA; W = ancho_px // CELDA
    g = np.ones((H, W), dtype=bool)  # True = bloqueado
    h, w = libre.shape
    for y in range(H):
        for x in range(W):
            y0, x0 = y * c, x * c
            if y0 + c <= h and x0 + c <= w and libre[y0:y0 + c, x0:x0 + c].all(): g[y, x] = False
    return g

def rle(fila):
    out, i = [], 0
    while i < len(fila):
        j = i
        while j < len(fila) and fila[j] == fila[i]: j += 1
        out.append(f"{j - i}{'#' if fila[i] else '.'}"); i = j
    return ''.join(out)

def main():
    im = Image.open(ORIGEN).convert('RGB'); im.save(DESTINO, optimize=True)
    W, H = im.size; g = rejilla(calcular_libre(im), W * ESC, H * ESC)
    cols, filas = W * ESC // 16, -(-H * ESC // 16)
    if filas * 16 // CELDA > g.shape[0]: g = np.vstack([g, np.ones((filas * 16 // CELDA - g.shape[0], g.shape[1]), dtype=bool)])
    mascara = [rle(f) for f in g]
    libre_celda = lambda x0, y0, w, h: not g[int(y0) // CELDA:int(y0 + h - 0.01) // CELDA + 1, int(x0) // CELDA:int(x0 + w - 0.01) // CELDA + 1].any()
    cajas_puertas = [(b[0] * ESC, b[1] * ESC, b[2] * ESC, b[3] * ESC) for _, b, _, _, _ in DEFINICION['puertas']]
    def pies_libre(tx, ty):
        x0, y0 = tx * 16 + 4, ty * 16 + 9
        if any(x0 < c[2] and x0 + 8 > c[0] and y0 < c[3] and y0 + 5 > c[1] for c in cajas_puertas): return False  # las puertas son sólidas
        return libre_celda(x0, y0, 8, 5)
    def cercana(p, rmax=12):
        tx, ty = int(p[0] * ESC // 16), int(p[1] * ESC // 16)
        for r in range(rmax + 1):
            for dy in range(-r, r + 1):
                for dx in range(-r, r + 1):
                    if max(abs(dx), abs(dy)) == r and pies_libre(tx + dx, ty + dy): return tx + dx, ty + dy
        raise SystemExit(f'No hay suelo libre cerca de {p}')
    mapa = json.load(open(JSON_MAPA)) if os.path.exists(JSON_MAPA) and '--definir' not in sys.argv else None
    if mapa is None:
        caja = lambda b: {'x': b[0] * ESC, 'y': b[1] * ESC, 'w': (b[2] - b[0]) * ESC, 'h': (b[3] - b[1]) * ESC}
        salidas = {k: cercana(v) for k, v in DEFINICION['salidas'].items()}
        puertas = []
        for nombre, b, destino, texto, llegada in DEFINICION['puertas']:
            if destino: puertas.append({'caja': caja(b), 'destino': destino, 'dx': llegada[0], 'dy': llegada[1], 'mirar': llegada[2], 'texto': texto})
            else: puertas.append({'caja': caja(b), 'cerrada': 'casa_cerrada', 'texto': texto})
        npcs = []
        for pj, p, mirar, mov, radio, dlg in DEFINICION['npcs']:
            tx, ty = cercana(p); n = {'personaje': pj, 'x': tx, 'y': ty, 'mirar': mirar, 'movimiento': mov, 'dialogo': dlg}
            if radio: n['radio'] = radio
            npcs.append(n)
        objetos = []
        for tipo, p, dlg in DEFINICION['objetos']:
            tx, ty = cercana(p); objetos.append({'tipo': tipo, 'x': tx, 'y': ty, 'dialogo': dlg})
        mapa = {'_ayuda': 'Mapa hecho con una imagen. Las cajas (x, y, w, h) están en píxeles de mundo (la imagen se amplía x2). "mascara" (dónde se puede andar) se recalcula con tools/mapa_baeza.py; no la edites a mano.',
                'nombre': 'Baeza', 'tamano': [cols, filas], 'fondo': 'baeza_mapa', 'escalaFondo': ESC, 'celda': CELDA, 'mascara': mascara,
                'puntos': [{**caja(b), 'dialogo': d, 'texto': t} for b, d, t in DEFINICION['puntos']], 'objetos': objetos, 'puertas': puertas, 'npcs': npcs,
                'zonas': [{'nombre': n, 'x': b[0] * ESC / 16, 'y': b[1] * ESC / 16, 'w': (b[2] - b[0]) * ESC / 16, 'h': (b[3] - b[1]) * ESC / 16} for n, b in DEFINICION['zonas']]}
        json.dump({'salidas': {k: list(v) for k, v in salidas.items()},
                   'entradas': {n: [(b[0] + b[2]) // 2 * ESC, (b[1] + b[3]) // 2 * ESC] for n, b, d, t, l in DEFINICION['puertas'] if d}},
                  open(os.path.join(AQUI, 'salidas_baeza.json'), 'w'))
    else:
        mapa['mascara'] = mascara
    json.dump(mapa, open(JSON_MAPA, 'w'), ensure_ascii=False, indent=1)
    print('mapa', cols, 'x', filas, 'casillas; mascara', g.shape, 'libre %.1f%%' % (100 * (~g).mean()), 'bytes', len(json.dumps(mascara)))
if __name__ == '__main__': main()
