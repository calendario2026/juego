/** Cuadro de diálogo con escritura progresiva y opciones. */
export class DialogueBox {
  constructor(datos, nombreProta, alEvento) {
    this.datos = datos; this.prota = nombreProta; this.alEvento = alEvento;
    this.el = document.getElementById('dialogo'); this.lineas = null;
    this.el.onclick = () => this.accion('a');
  }
  get abierto() { return !!this.lineas; }
  abrir(id) {
    const l = this.datos[id];
    this.lineas = l?.length ? l : [{ texto: `(Falta el diálogo "${id}" en dialogues.json)` }];
    this.i = 0; this.el.hidden = false; this.pintar();
  }
  pintar() {
    const l = this.lineas[this.i], sust = s => (s ?? '').replaceAll('{protagonista}', this.prota);
    const movil = document.getElementById('controles').classList.contains('visible');
    this.texto = sust((movil && l.textoMovil) || l.texto); this.n = 0; this.sel = 0;
    this.el.querySelector('.nombre').textContent = sust(l.nombre);
    this.el.querySelector('.texto').textContent = '';
    this.el.querySelector('.opciones').replaceChildren();
    clearInterval(this.reloj);
    this.reloj = setInterval(() => { this.n += 2; this.el.querySelector('.texto').textContent = this.texto.slice(0, this.n); if (this.n >= this.texto.length) this.completar(); }, 30);
  }
  completar() {
    clearInterval(this.reloj); this.n = this.texto.length;
    this.el.querySelector('.texto').textContent = this.texto;
    const ops = this.lineas[this.i].opciones ?? [], caja = this.el.querySelector('.opciones');
    caja.replaceChildren(...ops.map((o, k) => {
      const b = document.createElement('button'); b.textContent = o.texto; b.className = k === this.sel ? 'sel' : '';
      b.onclick = e => { e.stopPropagation(); this.sel = k; this.siguiente(); }; return b;
    }));
  }
  accion(a) {
    if (!this.abierto) return;
    const ops = this.lineas[this.i].opciones;
    const completo = this.n >= this.texto.length;
    if (a === 'b') { if (!completo) this.completar(); else if (!ops) this.siguiente(); else this.cerrar(); return; }
    if (a === 'a') { if (!completo) this.completar(); else this.siguiente(); return; }
    if (completo && ops && ['up', 'down', 'left', 'right'].includes(a)) {
      this.sel = (this.sel + (a === 'up' || a === 'left' ? ops.length - 1 : 1)) % ops.length; this.completar();
    }
  }
  siguiente() {
    const l = this.lineas[this.i];
    if (l.evento) this.alEvento(l.evento);
    if (l.opciones) return this.abrir(l.opciones[this.sel].ir);
    if (++this.i < this.lineas.length) this.pintar(); else this.cerrar();
  }
  cerrar() { clearInterval(this.reloj); this.lineas = null; this.el.hidden = true; }
}
