import { Personaje, VEC } from './Personaje.js';
import { pies } from '../systems/CollisionSystem.js';
import { T } from '../config.js';
export class NPC extends Personaje {
  constructor(scene, def, ficha) {
    super(scene, ficha.sprite, def.x * T + 8, def.y * T + 14, def.mirar, ficha.escala);
    this.def = def; this.origen = { x: this.x, y: this.y }; this.espera = 1500; this.andar = 0;
  }
  update(dt, colisiones, otras) {
    if (this.def.movimiento !== 'pasear' && this.def.movimiento !== 'girar') return this.pintar(false);
    if (this.andar > 0) {
      const [vx, vy] = VEC[this.mirar], paso = 30 * dt / 1000;
      const p = colisiones.mover(this.x, this.y, vx * paso, vy * paso, otras);
      const lejos = Math.hypot(p.x - this.origen.x, p.y - this.origen.y) > (this.def.radio ?? 3) * T;
      if (lejos || (p.x === this.x && p.y === this.y)) this.andar = 0; else { this.x = p.x; this.y = p.y; this.andar -= dt; }
      return this.pintar(this.andar > 0);
    }
    this.espera -= dt;
    if (this.espera <= 0) {
      this.mirar = Object.keys(VEC)[Math.random() * 4 | 0];
      this.andar = this.def.movimiento === 'pasear' ? 500 + Math.random() * 900 : 0;
      this.espera = 900 + Math.random() * 1800;
    }
    this.pintar(false);
  }
  get caja() { return pies(this.x, this.y); }
}
