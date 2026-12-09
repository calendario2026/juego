import { T } from '../config.js';
export const solapa = (a, b) => a.x < b.x + b.w && a.x + a.w > b.x && a.y < b.y + b.h && a.y + a.h > b.y;
/** Caja de los pies de un personaje situado en (x, y). */
export const pies = (x, y) => ({ x: x - 5, y: y - 7, w: 10, h: 7 });
export class CollisionSystem {
  constructor(cols, rows) { this.ancho = cols * T; this.alto = rows * T; this.cajas = []; }
  add(c) { this.cajas.push(c); return c; }
  libre(caja, otras = []) {
    if (caja.x < 0 || caja.y < 0 || caja.x + caja.w > this.ancho || caja.y + caja.h > this.alto) return false;
    return !this.cajas.some(c => solapa(caja, c)) && !otras.some(c => solapa(caja, c));
  }
  /** Avanza píxel a píxel (o fracción) hasta chocar. Devuelve la nueva posición. */
  mover(x, y, dx, dy, otras = []) {
    let resto = Math.abs(dx || dy);
    const sx = Math.sign(dx), sy = Math.sign(dy);
    while (resto > 0) {
      const p = Math.min(1, resto);
      if (!this.libre(pies(x + sx * p, y + sy * p), otras)) break;
      x += sx * p; y += sy * p; resto -= p;
    }
    return { x, y };
  }
}
