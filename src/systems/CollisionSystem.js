import { T } from '../config.js';
export const solapa = (a, b) => a.x < b.x + b.w && a.x + a.w > b.x && a.y < b.y + b.h && a.y + a.h > b.y;
/** Caja de los pies de un personaje situado en (x, y). */
export const pies = (x, y) => ({ x: x - 4, y: y - 5, w: 8, h: 5 });
export class CollisionSystem {
  constructor(cols, rows) { this.ancho = cols * T; this.alto = rows * T; this.cajas = []; }
  add(c) { this.cajas.push(c); return c; }
  /** Rejilla de zonas bloqueadas para mapas hechos con una imagen. Cada fila son tramos como "12#5.3#" (# bloqueado, . libre). */
  setMascara(filas, celda) {
    const rows = filas.map(f => { const r = []; for (const [, n, c] of f.matchAll(/(\d+)([#.])/g)) for (let i = 0; i < +n; i++) r.push(c === '#' ? 1 : 0); return r; });
    this.celda = celda; this.mh = rows.length; this.mw = Math.max(...rows.map(r => r.length));
    this.grid = new Uint8Array(this.mw * this.mh).fill(1);
    rows.forEach((r, y) => r.forEach((v, x) => { this.grid[y * this.mw + x] = v; }));
  }
  /** Posición libre más cercana (para partidas guardadas de versiones anteriores del mapa). */
  cercano(x, y) {
    for (let r = 0; r <= 400; r += 4) for (let dy = -r; dy <= r; dy += 4) for (let dx = -r; dx <= r; dx += 4)
      if ((Math.abs(dx) === r || Math.abs(dy) === r) && this.libre(pies(x + dx, y + dy))) return { x: x + dx, y: y + dy };
    return { x, y };
  }
  libre(caja, otras = []) {
    if (caja.x < 0 || caja.y < 0 || caja.x + caja.w > this.ancho || caja.y + caja.h > this.alto) return false;
    if (this.grid) {
      const c = this.celda, x0 = Math.floor(caja.x / c), x1 = Math.floor((caja.x + caja.w - 0.001) / c), y0 = Math.floor(caja.y / c), y1 = Math.floor((caja.y + caja.h - 0.001) / c);
      for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) if (x >= this.mw || y >= this.mh || this.grid[y * this.mw + x]) return false;
    }
    return !this.cajas.some(c => solapa(caja, c)) && !otras.some(c => solapa(caja, c));
  }
  /** Avanza píxel a píxel (o fracción) hasta chocar. Devuelve la nueva posición. */
  mover(x, y, dx, dy, otras = []) {
    let resto = Math.abs(dx || dy);
    const sx = Math.sign(dx), sy = Math.sign(dy);
    while (resto > 0) {
      const p = Math.min(1, resto);
      if (!this.libre(pies(x + sx * p, y + sy * p), otras)) {
        // esquinas: si basta con desplazarse unos píxeles hacia un lado para pasar, se desliza en vez de quedarse pegado
        let d = 0;
        for (let k = 1; k <= 6 && !d; k++) for (const s of [1, -1]) {
          const ox = sx ? 0 : s * k, oy = sx ? s * k : 0;
          if (this.libre(pies(x + sx * p + ox, y + sy * p + oy), otras) && this.libre(pies(x + (sx ? 0 : s * p), y + (sx ? s * p : 0)), otras)) { d = s; break; }
        }
        if (!d) break;
        if (sx) y += d * p; else x += d * p;
        resto -= p; continue;
      }
      x += sx * p; y += sy * p; resto -= p;
    }
    return { x, y };
  }
}
