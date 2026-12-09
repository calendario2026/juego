/** Menú sencillo (título y pausa) navegable con teclado, botones táctiles o ratón. */
export class Menu {
  constructor() { this.el = document.getElementById('menu'); this.items = null; }
  get abierto() { return !!this.items; }
  abrir(titulo, nota, items, alCancelar) {
    this.items = items; this.alCancelar = alCancelar; this.sel = 0; this.el.hidden = false;
    this.el.querySelector('h1').textContent = titulo; this.el.querySelector('p').textContent = nota; this.pintar();
  }
  pintar() {
    this.el.querySelector('.lista').replaceChildren(...this.items.map((it, k) => {
      const b = document.createElement('button'); b.textContent = it.texto; b.className = k === this.sel ? 'sel' : '';
      b.onclick = () => { this.sel = k; it.accion(); }; return b;
    }));
  }
  accion(a) {
    if (!this.abierto) return;
    if (a === 'up' || a === 'down') { this.sel = (this.sel + (a === 'up' ? this.items.length - 1 : 1)) % this.items.length; this.pintar(); }
    else if (a === 'a') this.items[this.sel].accion();
    else if ((a === 'b' || a === 'menu') && this.alCancelar) this.alCancelar();
  }
  cerrar() { this.items = null; this.el.hidden = true; }
}
