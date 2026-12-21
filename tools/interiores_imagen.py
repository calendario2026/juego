"""Interiores hechos con tus imágenes (Casa de Marta, instituto, Villa Kunterbunt).
Cada interior se reduce a la escala ESCALA para que no parezca enorme al lado de la protagonista (que mide 32 px).
Todas las coordenadas de este archivo están en PÍXELES DE LA IMAGEN ORIGINAL; el programa las convierte.
Uso: python3 tools/mapa_baeza.py --definir ; python3 tools/interiores_imagen.py
Para cambiar el tamaño de un interior, cambia su ESCALA (más pequeña = el edificio se ve más pequeño y la protagonista más grande)."""
import json, os, math
import numpy as np
from PIL import Image, ImageDraw
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.join(AQUI, '..')
CE = 2
sal = json.load(open(os.path.join(AQUI, 'salidas_baeza.json')))

INTERIORES = {
 'casa_marta': dict(
    nombre='Casa de Marta', original='interior_casa_marta.png', escala=0.26,
    libre=[('r', 115, 435, 845, 450), ('r', 750, 885, 210, 70), ('r', 960, 440, 70, 80), ('r', 1020, 245, 265, 295)],
    bloques=[(312, 435, 40, 350), (112, 450, 108, 145), (110, 610, 80, 175), (358, 430, 235, 375), (650, 440, 85, 100), (598, 468, 35, 85),
             (895, 555, 75, 300), (858, 695, 60, 130), (885, 905, 85, 65)],
    # el muro entre el dormitorio y la escalera se dibuja POR ENCIMA de la protagonista: parece que pasa por debajo
    superposiciones=[(962, 300, 58, 245)],
    puntos=[(1040, 150, 75, 100, 'puerta_padres', 'Mirar'), (1195, 535, 85, 70, 'subida_hermanas', 'Mirar'), (1030, 535, 85, 70, 'bajada_calle', 'Bajar')],
    salida_oculta=True, npcs=[]),
 'instituto': dict(
    nombre='IES Santísima Trinidad', original='interior_instituto.png', escala=0.40,
    libre=[('p', [(410, 520), (1125, 520), (1160, 570), (1335, 985), (200, 985), (375, 570)])],
    bloques=[(528, 528, 32, 52), (678, 528, 32, 52), (828, 528, 32, 52), (978, 528, 32, 52),     # columnas del fondo
             (420, 505, 75, 42), (594, 505, 72, 42), (870, 505, 74, 42), (1046, 505, 74, 42),     # bancos
             (700, 515, 30, 40), (805, 515, 30, 40), (360, 540, 50, 55), (1135, 540, 50, 55),     # macetas
             (228, 750, 36, 45), (1275, 750, 36, 45)],
    puntos=[(745, 440, 45, 95, 'instituto_puerta', 'Mirar')],
    salida=(640, 978, 260, 40), llegada=(768, 930, 'up'),
    npcs=[('vecino', (560, 700), 'down', 'quieto', 0, 'profesor'), ('estudiante', (800, 800), 'right', 'pasear', 3, 'estudiante_instituto'), ('vecina', (1000, 700), 'left', 'quieto', 0, 'conserje')]),
 'casa_parque': dict(
    nombre='Villa Kunterbunt (casa del parque)', original='interior_villa_kunterbunt.png', escala=0.28,
    libre=[('p', [(360, 430), (1180, 410), (1420, 865), (1240, 895), (115, 895)])],
    bloques=[(300, 410, 420, 300), (130, 600, 390, 290), (905, 375, 385, 410)],
    puntos=[(720, 330, 100, 170, 'kunterbunt_puerta', 'Mirar')],
    salida=(1250, 520, 190, 340), llegada=(1286, 850, 'left'),
    npcs=[('vecina', (760, 700), 'right', 'girar', 0, 'camarera_kunterbunt')]),
}

def hacer(id_, d):
    s = d['escala']; im = Image.open(os.path.join(AQUI, 'imagenes_originales', d['original'])).convert('RGB')
    W, H = round(im.width * s), round(im.height * s)
    im.resize((W, H), Image.LANCZOS).save(os.path.join(RAIZ, 'src', 'assets', f'{id_}_interior.png'))
    cols, filas = (W + 15) // 16 * 16 // CE, (H + 15) // 16 * 16 // CE
    libre = Image.new('L', (cols * CE, filas * CE), 0); g = ImageDraw.Draw(libre)
    sc = lambda v: v * s
    for t in d['libre']:
        if t[0] == 'r': g.rectangle([sc(t[1]), sc(t[2]), sc(t[1] + t[3]) - 1, sc(t[2] + t[4]) - 1], fill=255)
        else: g.polygon([(sc(x), sc(y)) for x, y in t[1]], fill=255)
    for x, y, w, h in d['bloques']: g.rectangle([sc(x), sc(y), sc(x + w) - 1, sc(y + h) - 1], fill=0)
    a = np.array(libre).reshape(filas, CE, cols, CE).min(axis=(1, 3)) > 0   # casilla libre si todos sus píxeles lo están
    def rle(f):
        o = ''; i = 0
        while i < len(f):
            j = i
            while j < len(f) and f[j] == f[i]: j += 1
            o += f"{j - i}{'.' if f[i] else '#'}"; i = j
        return o
    box = lambda x, y, w, h: {'x': round(sc(x)), 'y': round(sc(y)), 'w': round(sc(w)), 'h': round(sc(h))}
    m = {'_ayuda': f'Interior hecho con tu imagen ({d["original"]}), reducida a escala {s}. Se regenera con tools/interiores_imagen.py.',
         'nombre': d['nombre'], 'tamano': [cols * CE // 16, filas * CE // 16], 'fondo': f'{id_}_interior', 'celda': CE, 'mascara': [rle(f) for f in a],
         'puntos': [{**box(*p[:4]), 'dialogo': p[4], 'texto': p[5]} for p in d['puntos']], 'objetos': [], 'puertas': [], 'npcs': [], 'entrada': sal['entradas'][id_]}
    if d.get('superposiciones'): m['superposiciones'] = [box(*o) for o in d['superposiciones']]
    sx, sy = sal['salidas'][id_]
    if d.get('salida_oculta'): m['puertas'].append({'id': 'calle', 'oculta': True, 'destino': 'baeza', 'dx': sx, 'dy': sy, 'mirar': 'down'})
    else: m['puertas'].append({'caja': box(*d['salida']), 'solido': False, 'destino': 'baeza', 'dx': sx, 'dy': sy, 'mirar': 'down', 'texto': 'Salir'})
    for pj, (x, y), mirar, mov, radio, dlg in d['npcs']:
        n = {'personaje': pj, 'x': int(sc(x) // 16), 'y': int(sc(y) // 16), 'mirar': mirar, 'movimiento': mov, 'dialogo': dlg}
        if mov == 'pasear': n['radio'] = radio
        m['npcs'].append(n)
    json.dump(m, open(os.path.join(RAIZ, 'public', 'data', 'maps', f'{id_}.json'), 'w'), ensure_ascii=False, indent=1)
    if 'llegada' in d:
        x, y, mir = d['llegada']; return id_, (int(sc(x) // 16), int(sc(y) // 16), mir)
    return id_, None

if __name__ == '__main__':
    for k, v in INTERIORES.items(): print(*hacer(k, v), 'tamaño', json.load(open(os.path.join(RAIZ, 'public', 'data', 'maps', f'{k}.json')))['tamano'])
