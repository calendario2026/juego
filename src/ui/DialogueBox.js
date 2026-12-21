/** Cuadro de diálogo con escritura progresiva, opciones y retrato. Una línea puede tener:
 *  quien (id de personaje: pone su nombre, color y retrato), expresion, nombre, texto, textoMovil, opciones, estilo ('megafono'|'narrador'),
 *  antes (evento al mostrarse) y evento (al salir). Si un evento devuelve una promesa, el diálogo espera a que acabe. */
export class DialogueBox {
  constructor(datos, nombreProta, alEvento, info = () => null) {
    this.datos = datos; this.prota = nombreProta; this.alEvento = alEvento; this.info = info; this.alCerrar = null;
    this.el = document.getElementById('dialogo'); this.lineas = null; this.espera = false;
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
    const movil = document.getElementById('controles').classList.contains('visible'), inf = l.quien ? this.info(l.quien, l.expresion) : null;
    this.el.scrollTop = 0;
    this.texto = sust((movil && l.textoMovil) || l.texto); this.n = 0; this.sel = 0;
    const nombre = sust(l.nombre ?? inf?.nombre ?? ''), ret = this.el.querySelector('.retrato'), img = ret.querySelector('img');
    this.el.querySelector('.nombre').textContent = nombre; this.el.querySelector('.nombre').hidden = !nombre;
    this.el.style.setProperty('--c', inf?.color ?? '#a8395a');
    this.el.className = `panel ${l.estilo ?? ''} ${inf?.lado === 'der' ? 'der' : ''}`;
    ret.hidden = !inf?.retrato; if (inf?.retrato) img.src = inf.retrato;
    this.el.querySelector('.texto').textContent = '';
    this.el.querySelector('.opciones').replaceChildren();
    clearInterval(this.reloj);
    const empezar = () => { this.espera = false; this.el.hidden = false; this.reloj = setInterval(() => { this.n += 2; this.el.querySelector('.texto').textContent = this.texto.slice(0, this.n); if (this.n >= this.texto.length) this.completar(); }, 30); };
    const r = l.antes ? this.alEvento(l.antes) : null;
    if (r?.then) { this.espera = true; this.el.hidden = true; r.then(empezar); } else empezar();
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
    if (!this.abierto || this.espera) return;
    const ops = this.lineas[this.i].opciones;
    const completo = this.n >= this.texto.length;
    if (a === 'b') { if (!completo) this.completar(); else if (!ops) this.siguiente(); else this.cerrar(); return; }
    if (a === 'a') { if (!completo) this.completar(); else this.siguiente(); return; }
    if (completo && ops && ['up', 'down', 'left', 'right'].includes(a)) {
      this.sel = (this.sel + (a === 'up' || a === 'left' ? ops.length - 1 : 1)) % ops.length; this.completar();
    }
  }
  siguiente() {
    if (this.espera) return;
    const l = this.lineas[this.i], r = l.evento ? this.alEvento(l.evento) : null;
    const seguir = () => { this.espera = false; if (l.opciones) return this.abrir(l.opciones[this.sel].ir); if (++this.i < this.lineas.length) this.pintar(); else this.cerrar(); };
    if (r?.then) { this.espera = true; this.el.hidden = true; clearInterval(this.reloj); r.then(seguir); } else seguir();
  }
  cerrar() { clearInterval(this.reloj); this.lineas = null; this.el.hidden = true; this.alCerrar?.(); }
}
