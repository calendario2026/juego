/** Entrada unificada (teclado y táctil). Siempre gana la última dirección pulsada: no hay diagonales. */
const TECLAS = { KeyW: 'up', ArrowUp: 'up', KeyS: 'down', ArrowDown: 'down', KeyA: 'left', ArrowLeft: 'left', KeyD: 'right', ArrowRight: 'right' };
class Entrada {
  constructor() {
    this.pila = []; this.tactil = null; this.cola = [];
    this.shift = new Set(); this.correrFijo = false; // Shift mantenido / botón táctil
    addEventListener('keydown', e => {
      if (e.key === 'Shift') this.shift.add(e.code);
      const d = TECLAS[e.code];
      if (d || ['Space', 'KeyE', 'Escape', 'Enter', 'NumpadEnter'].includes(e.code)) e.preventDefault();
      if (e.repeat) return;
      if (d) { this.pila = this.pila.filter(k => k.code !== e.code); this.pila.push({ code: e.code, d }); this.cola.push(d); }
      else if (['Enter', 'NumpadEnter', 'Space', 'KeyE'].includes(e.code)) this.cola.push('a');
      else if (e.code === 'Escape') this.cola.push('menu');
      else if (e.code === 'KeyM') this.cola.push('mapa');
      else if (e.code === 'KeyL') this.cola.push('limites');
      else if (e.code === 'KeyJ') this.cola.push('diario');
      else if (e.code === 'KeyI') this.cola.push('inventario');
      else if (e.code === 'KeyN') this.cola.push('sonido');
    });
    addEventListener('keyup', e => { this.shift.delete(e.code); this.pila = this.pila.filter(k => k.code !== e.code); });
    addEventListener('blur', () => this.soltar());
    document.addEventListener('visibilitychange', () => this.soltar());
  }
  get direccion() { return this.tactil ?? this.pila.at(-1)?.d ?? null; }
  get corriendo() { return this.correrFijo || this.shift.size > 0; }
  pulsar(accion) { this.cola.push(accion); }
  leer() { const c = this.cola; this.cola = []; return c; }
  soltar() { this.pila = []; this.tactil = null; this.shift.clear(); dispatchEvent(new Event('soltar-controles')); }
}
export const entrada = new Entrada();
