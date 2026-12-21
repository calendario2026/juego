"""Interior del laboratorio del instituto (tu imagen LABORATORIO_DEL_INSTITUTO, reducida a 0.26) -> public/data/maps/laboratorio.json.
Primero ejecuta tools/sprites_modelos.py (crea src/assets/laboratorio_interior.png). Las zonas están en píxeles de la imagen original."""
import json, os
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.join(AQUI, '..'); ESC = 0.26; C = 2; W, H = 400, 266
LIBRE = [(80, 238, 1462, 925), (705, 925, 830, 990)]
BLOQUEOS = [(160, 225, 250, 300), (68, 235, 135, 262),
            (198, 335, 662, 472), (198, 515, 662, 652), (198, 696, 662, 833), (903, 335, 1336, 472), (903, 515, 1336, 652), (903, 696, 1336, 833),
            (1055, 185, 1235, 275), (1240, 120, 1358, 345), (1360, 98, 1470, 352)]
def P(x, y, w, h, d): return {"x": x, "y": y, "w": w, "h": h, "dialogo": d, "texto": "Mirar"}
PUNTOS = [P(209, 55, 29, 10, "h_lab_almacen"), P(45, 45, 120, 16, "h_lab_pizarra"), P(168, 36, 28, 18, "h_lab_poster"), P(323, 60, 57, 26, "h_lab_matraces"),
          P(275, 52, 48, 18, "h_lab_botiquin"), P(378, 68, 14, 24, "h_lab_extintor"), P(22, 84, 22, 90, "h_lab_aparatos"), P(40, 60, 22, 18, "h_lab_ordenador"), P(22, 36, 20, 26, "h_lab_planta")]
gw, gh = (W + C - 1) // C, (H + C - 1) // C
g = [[True] * gw for _ in range(gh)]
for r, val in ((LIBRE, False), (BLOQUEOS, True)):
    for x0, y0, x1, y1 in r:
        for cy in range(int(y0 * ESC // C), int(y1 * ESC // C) + 1):
            for cx in range(int(x0 * ESC // C), int(x1 * ESC // C) + 1):
                if 0 <= cy < gh and 0 <= cx < gw: g[cy][cx] = val
def rle(f):
    out, n, cur = '', 0, f[0]
    for v in f:
        if v == cur: n += 1
        else: out += f'{n}{"#" if cur else "."}'; n, cur = 1, v
    return out + f'{n}{"#" if cur else "."}'
mapa = {"_ayuda": "Interior hecho con tu imagen LABORATORIO_DEL_INSTITUTO (escala 0.26). Se regenera con tools/laboratorio.py.",
 "nombre": "Laboratorio del IES", "tamano": [(W + 15) // 16, (H + 15) // 16], "fondo": "laboratorio_interior", "celda": C, "mascara": [rle(f) for f in g], "bloques": [], "objetos": [],
 "puntos": PUNTOS,
 "puertas": [{"caja": {"x": 183, "y": 240, "w": 34, "h": 16}, "solido": False, "destino": "instituto", "dx": 19, "dy": 14, "mirar": "down", "texto": "Salir al patio"}],
 "npcs": [], "entrada": [330, 322]}
json.dump(mapa, open(os.path.join(RAIZ, 'public', 'data', 'maps', 'laboratorio.json'), 'w'), ensure_ascii=False, indent=1)
print('ok', gw, gh)
