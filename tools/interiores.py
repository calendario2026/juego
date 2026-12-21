"""Crea los interiores (Casa de Marta, casa del parque, instituto) y sus muebles de pixel art.
Uso: python3 tools/mapa_baeza.py --definir   (genera tools/salidas_baeza.json)
     python3 tools/interiores.py
La catedral usa tu imagen (tools/aplicar_imagenes.py) y sólo se le ajusta la puerta de salida.
Los mapas se pueden editar a mano después en public/data/maps/*.json; si vuelves a ejecutar esto se reescriben."""
import json, os
from PIL import Image, ImageDraw
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.join(AQUI, '..')
ASSETS = os.path.join(RAIZ, 'src', 'assets'); MAPAS = os.path.join(RAIZ, 'public', 'data', 'maps')
OL = (45, 30, 44, 255)
def C(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
def outline(im):
    src = im.copy(); p = src.load(); q = im.load(); w, h = im.size
    for y in range(h):
        for x in range(w):
            if p[x, y][3] == 0:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    a, b = x + dx, y + dy
                    if 0 <= a < w and 0 <= b < h and p[a, b][3]: q[x, y] = OL; break
    return im
def nuevo(w, h): im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
def R(g, a, b, c, d, col): g.rectangle([a, b, c, d], fill=C(col))
def guardar(n, im): outline(im).save(f'{ASSETS}/{n}.png')

def muebles():
    im, g = nuevo(48, 26); R(g, 1, 2, 46, 20, 'b0475b'); R(g, 1, 2, 46, 8, '8e3548'); R(g, 0, 8, 5, 22, '8e3548'); R(g, 42, 8, 47, 22, '8e3548'); R(g, 6, 12, 41, 22, 'c95b72'); R(g, 6, 12, 41, 13, 'dc7a8d'); R(g, 3, 22, 5, 24, '4e2f22'); R(g, 42, 22, 44, 24, '4e2f22'); guardar('sofa', im)
    im, g = nuevo(32, 30); R(g, 1, 2, 30, 20, '2c2c36'); R(g, 3, 4, 28, 18, '4a6a88'); R(g, 4, 5, 12, 8, '7ea3c4'); R(g, 10, 21, 21, 23, '2c2c36'); R(g, 6, 24, 25, 26, '4e2f22'); guardar('tele', im)
    im, g = nuevo(32, 40); R(g, 1, 14, 30, 38, 'e8e0d4'); R(g, 1, 14, 30, 19, 'c9c0b2'); R(g, 3, 22, 28, 28, 'b8d0d8'); R(g, 5, 8, 10, 14, '7a4a30'); R(g, 20, 6, 27, 14, 'd98a60'); R(g, 6, 30, 9, 33, '4a4a52'); R(g, 13, 30, 16, 33, '4a4a52'); R(g, 20, 30, 23, 33, '4a4a52'); R(g, 4, 36, 27, 38, 'a89c8c'); guardar('cocina', im)
    im, g = nuevo(20, 40); R(g, 1, 1, 18, 38, 'e6eef0'); R(g, 1, 14, 18, 15, '9fb0b5'); R(g, 15, 5, 16, 10, '8fa0a5'); R(g, 15, 18, 16, 26, '8fa0a5'); R(g, 3, 3, 7, 5, 'ffffff'); guardar('nevera', im)
    im, g = nuevo(28, 44); R(g, 1, 1, 26, 42, '8a5a36'); R(g, 3, 3, 12, 40, '9c6a45'); R(g, 14, 3, 24, 40, '9c6a45'); R(g, 11, 20, 12, 24, 'f3cf65'); R(g, 14, 20, 15, 24, 'f3cf65'); guardar('armario', im)
    im, g = nuevo(36, 26); R(g, 1, 3, 34, 14, 'c58c58'); R(g, 1, 3, 34, 5, 'dba670'); R(g, 3, 15, 5, 24, '7a4a34'); R(g, 30, 15, 32, 24, '7a4a34'); R(g, 6, 15, 18, 22, '9c6a45'); R(g, 22, 4, 28, 9, 'f6efe4'); R(g, 8, 5, 14, 8, '6cc3dd'); guardar('escritorio', im)
    im, g = nuevo(20, 22); R(g, 1, 2, 18, 9, 'd8a86a'); R(g, 1, 2, 18, 3, 'ecc28a'); R(g, 3, 10, 4, 16, '7a4a34'); R(g, 15, 10, 16, 16, '7a4a34'); R(g, 4, 14, 15, 19, '8a5a36'); guardar('pupitre', im)
    im, g = nuevo(56, 28); R(g, 1, 1, 54, 22, '6e4429'); R(g, 3, 3, 52, 20, '2f5a4a'); R(g, 8, 8, 22, 8, 'e8e8e8'); R(g, 8, 13, 30, 13, 'e8e8e8'); R(g, 40, 7, 46, 12, 'e8e8e8'); R(g, 10, 22, 45, 24, '8a5a36'); guardar('pizarra', im)
    im, g = nuevo(32, 40); R(g, 1, 1, 30, 38, '6f8aa6'); R(g, 15, 1, 16, 38, '4d6580'); R(g, 4, 6, 12, 9, '4d6580'); R(g, 19, 6, 27, 9, '4d6580'); R(g, 12, 20, 13, 22, 'f3cf65'); R(g, 18, 20, 19, 22, 'f3cf65'); guardar('taquilla', im)
    im, g = nuevo(36, 46); R(g, 1, 4, 34, 44, '8a5a46'); R(g, 5, 8, 30, 44, '2a1c1c'); R(g, 8, 36, 27, 43, 'e0702c'); R(g, 11, 32, 24, 40, 'f3a53a'); R(g, 0, 2, 35, 6, 'b89a7a'); guardar('chimenea', im)
    im, g = nuevo(20, 22); R(g, 1, 1, 18, 20, '6e4429'); R(g, 3, 3, 16, 18, '5f9bb8'); R(g, 3, 3, 16, 8, '8cc4dc'); R(g, 10, 3, 10, 18, '6e4429'); guardar('cuadro', im)
    im, g = nuevo(24, 28); R(g, 3, 2, 20, 12, 'a0522d'); R(g, 3, 2, 20, 4, 'c0713f'); R(g, 4, 13, 6, 24, '6e3f2c'); R(g, 17, 13, 19, 24, '6e3f2c'); R(g, 5, 14, 18, 16, '8a5238'); guardar('silla', im)

SOLIDOS = {'sofa': [44, 14], 'tele': [30, 8], 'cocina': [32, 12], 'nevera': [18, 10], 'armario': [26, 10], 'escritorio': [34, 12], 'pupitre': [16, 9],
           'pizarra': [54, 5], 'taquilla': [30, 8], 'chimenea': [34, 8], 'cuadro': [4, 2], 'silla': [14, 7]}

def mapa(nombre, filas, leyenda, objetos, puerta, npcs=()):
    n = len(filas[0]); assert all(len(f) == n for f in filas), (nombre, [len(f) for f in filas])
    sal = json.load(open(os.path.join(AQUI, 'salidas_baeza.json')))
    ident = {'Casa de Marta': 'casa_marta', 'Casa del parque': 'casa_parque', 'IES Santísima Trinidad': 'instituto'}[nombre]
    sx, sy = sal['salidas'][ident]
    px, py, mirar_in = puerta
    return {'_ayuda': 'Interior. Letras del suelo: ver "leyenda". Casillas de 16 px. Los objetos están en public/data/maps y se colocan por la casilla de abajo a la izquierda.',
            'nombre': nombre, 'entrada': sal['entradas'][ident],
            'leyenda': leyenda, 'suelo': filas, 'objetos': objetos,
            'puertas': [{'x': px, 'y': py, 'dibujo': True, 'destino': 'baeza', 'dx': sx, 'dy': sy, 'mirar': 'down', 'texto': 'Salir'}], 'npcs': list(npcs)}
def sym(filas, m): return [''.join(m.get(c, c) for c in f) for f in filas]
def ob(t, x, y, d=None):
    o = {'tipo': t, 'x': x, 'y': y}
    if d: o['dialogo'] = d
    return o
LEY = {'#': 'pared', '.': 'madera', 'a': 'alfombra', 'l': 'losa', 'e': 'empedrado', 'm': 'marmol'}

def casa_marta():
    f = ['################',
         '################',
         '.......#........',
         '.......#........',
         '.......#.llll...',   # cocina (losa) a la derecha
         '.......#.llll...',
         '.......#...aaa..',
         '................',
         '................',
         '................']
    f = [r.replace('.', '.') for r in f]
    f[4] = '.......#.....llll'[:16]; f[5] = '.......#.....llll'[:16]
    f = ['################', '################', '.......#llllllll', '.......#llllllll', '.......#........', '.......#..aaaa..', '.......#..aaaa..', '................', '................', '................']
    o = [ob('cama', 1, 4, 'cama_marta'), ob('armario', 3, 2, 'armario'), ob('escritorio', 4, 6, 'escritorio'), ob('planta', 1, 9),
         ob('estanteria', 5, 2, 'libros'), ob('cuadro', 5, 2, 'cuadro_marta'),
         ob('nevera', 8, 2, 'nevera'), ob('cocina', 10, 2, 'cocina'), ob('mesa', 13, 3, 'mesa_marta'), ob('silla', 12, 4), ob('silla', 14, 4),
         ob('tele', 11, 6, 'tele'), ob('sofa', 11, 9, 'sofa'), ob('planta', 14, 9)]
    # el cuadro es un detalle de pared: se quita del conjunto para no tapar la estantería
    o = [x for x in o if x['tipo'] != 'cuadro']
    return mapa('Casa de Marta', f, {'#': 'pared', '.': 'madera', 'a': 'alfombra', 'l': 'losa'}, o, (8, 9, 'up'))

def casa_parque():
    f = ['#################',
         '#################',
         '........#........',
         '........#........',
         '........#........',
         '..aaaa..#...aaaa.',
         '..aaaa..#...aaaa.',
         '..aaaa..#...aaaa.',
         '.................',
         '.................',
         '.................']
    o = [ob('estanteria', 0, 2, 'libros_parque'), ob('estanteria', 2, 2, 'libros_parque'), ob('estanteria', 4, 2, 'libros_parque'), ob('estanteria', 6, 2, 'libros_parque'),
         ob('escritorio', 3, 6, 'escritorio_parque'), ob('silla', 4, 7), ob('planta', 0, 7),
         ob('chimenea', 10, 2, 'chimenea'), ob('cuadro', 13, 2, 'cuadro_parque'), ob('sofa', 11, 6, 'sofa_parque'), ob('mesa', 13, 6, 'mesa_parque'),
         ob('planta', 15, 4), ob('planta', 9, 4), ob('planta', 16, 9), ob('planta', 0, 9)]
    return mapa('Casa del parque', f, {'#': 'pared', '.': 'madera', 'a': 'alfombra'}, o, (8, 10, 'up'),
                [{'personaje': 'vecina', 'x': 12, 'y': 8, 'mirar': 'left', 'movimiento': 'girar', 'dialogo': 'cuidadora'}])

def instituto():
    f = ['##########################',
         '##########################',
         '#.......##.......##......#',
         '#.......##.......##......#',
         '#.......##.......##......#',
         '#.......##.......##......#',
         '#.......##.......##......#',
         '####l#######l#########l###',
         '#llllllllllllllllllllllll#',
         '#llllllllllllllllllllllll#',
         '####l#######l#########l###',
         '#aaaaaaa#eeeeeeeee#......#',
         '#aaaaaaa#eeeeeeeee#......#',
         '#aaaaaaa#eeeeeeeee#......#',
         '#aaaaaaa#eeeeeeeee#......#',
         '#############e############']
    f = [r.replace('l#', 'l#') for r in f]
    # puertas de aula hacia el pasillo: casillas 'l' en las paredes (x=4,12,22 -> ajustado abajo)
    o = [ob('pizarra', 2, 2, 'pizarra'), ob('pupitre', 1, 4, 'pupitre'), ob('pupitre', 3, 4, 'pupitre'), ob('pupitre', 5, 4, 'pupitre'),
         ob('pupitre', 1, 6, 'pupitre'), ob('pupitre', 3, 6, 'pupitre'), ob('pupitre', 5, 6, 'pupitre'),
         ob('pizarra', 11, 2, 'pizarra'), ob('pupitre', 10, 4, 'pupitre'), ob('pupitre', 12, 4, 'pupitre'), ob('pupitre', 14, 4, 'pupitre'),
         ob('pupitre', 10, 6, 'pupitre'), ob('pupitre', 12, 6, 'pupitre'), ob('pupitre', 14, 6, 'pupitre'),
         ob('estanteria', 19, 2, 'biblioteca'), ob('estanteria', 21, 2, 'biblioteca'), ob('estanteria', 23, 2, 'biblioteca'), ob('mesa', 20, 5, 'mesa_biblioteca'), ob('silla', 19, 5), ob('silla', 23, 5),
         ob('taquilla', 22, 11, 'taquilla'), ob('taquilla', 24, 11, 'taquilla'), ob('escritorio', 2, 13, 'secretaria'), ob('silla', 3, 14), ob('estanteria', 5, 11, 'archivo'),
         ob('mesa', 20, 13, 'sala_profes'), ob('silla', 19, 13), ob('planta', 24, 14),
         ob('columna', 9, 12), ob('columna', 17, 12), ob('columna', 9, 14), ob('columna', 17, 14), ob('fuente', 11, 12, 'fuente_instituto'),
         ob('planta', 1, 9), ob('planta', 24, 9)]
    return f, o

def build():
    muebles()
    out = {}  # casa_parque ahora usa tu imagen de Villa Kunterbunt (interiores_imagen.py)  # casa_marta usa tu imagen DORMITORIO (ya no se genera aquí)
    f, o = instituto()
    # aulas: huecos de puerta alineados con el pasillo
    f = ['##########################', '##########################',
         '#.......##.......##......#', '#.......##.......##......#', '#.......##.......##......#', '#.......##.......##......#', '#.......##.......##......#',
         '####l#######l########l####', '#llllllllllllllllllllllll#', '#llllllllllllllllllllllll#', '####l#######l########l####',
         '#aaaaaaa#eeeeeeeee#......#', '#aaaaaaa#eeeeeeeee#......#', '#aaaaaaa#eeeeeeeee#......#', '#aaaaaaa#eeeeeeeee#......#',
         '#############e############']
    f[10] = '####l#######l#########l###'; f[7] = '####l#######l#########l###'
    # el patio central se une al pasillo por x=13 (fila 10) y la entrada es la casilla 'e' de la última fila
    f[10] = '####l####### ####l####l###'.replace(' ', 'l')[:26]
    f[10] = list('##########################'); 
    for x in (4, 13, 22): f[10][x] = 'l'
    f[10] = ''.join(f[10])
    f[7] = list('##########################')
    for x in (4, 13, 22): f[7][x] = 'l'
    f[7] = ''.join(f[7])
    f[15] = ''.join('e' if x == 13 else '#' for x in range(26))
    out['instituto'] = mapa('IES Santísima Trinidad', f, LEY, o, (13, 15, 'up'),
        [{'personaje': 'vecino', 'x': 5, 'y': 3, 'mirar': 'down', 'movimiento': 'quieto', 'dialogo': 'profesor'},
         {'personaje': 'estudiante', 'x': 11, 'y': 8, 'mirar': 'right', 'movimiento': 'pasear', 'radio': 3, 'dialogo': 'estudiante_instituto'},
         {'personaje': 'vecina', 'x': 16, 'y': 13, 'mirar': 'left', 'movimiento': 'quieto', 'dialogo': 'conserje'}])
    out.pop('instituto', None)  # el instituto ahora usa tu imagen (interiores_imagen.py)
    for k, m in out.items(): json.dump(m, open(f'{MAPAS}/{k}.json', 'w'), ensure_ascii=False, indent=1)
    # la catedral (imagen tuya): puerta de salida hacia la calle
    sal = json.load(open(os.path.join(AQUI, 'salidas_baeza.json')))
    cj = json.load(open(f'{MAPAS}/catedral.json')); sx, sy = sal['salidas']['catedral']
    cj['entrada'] = sal['entradas']['catedral']
    for p in cj['puertas']: p.update(dx=sx, dy=sy, mirar='down')
    json.dump(cj, open(f'{MAPAS}/catedral.json', 'w'), ensure_ascii=False, indent=1)
    print('interiores:', ', '.join(out), '+ catedral; SOLIDOS para config.js:', json.dumps(SOLIDOS))
if __name__ == '__main__': build()
