import { sonidos } from '../systems/Sonidos.js';
import { url } from '../recursos.js';
/** Avisos de misión (cartel arriba), avisos pequeños de objeto, y paneles de Misiones e Inventario. */
export class Avisos {
  constructor(historia) {
    this.h = historia; this.cola = []; this.activo = false;
    this.el = document.getElementById('banner'); this.panel = document.getElementById('panel2'); this.panel.onclick = () => this.cerrarPanel();
  }
  banner(tipo, texto) { this.cola.push({ tipo, texto });  }
  limpiar() {
    this.cola = []; this.activo = false; this.el.hidden = true;
  }
  actualizar(dt, pausa) {
    if (pausa) { this.el.hidden = true; return; }
    if (this.activo) { this.el.hidden = false; this.restante -= dt; }
    if (this.activo ? this.restante <= 0 : this.cola.length) this.siguiente();
  }
  siguiente() {
    const a = this.cola.shift(); if (!a) { this.activo = false; this.el.hidden = true; return; }
    this.activo = true; this.el.hidden = false; this.el.className = `panel ${a.tipo}`;
    const rot = { nueva: 'Misión nueva', completada: 'Misión completada', capitulo: 'Capítulo', objeto: 'Objeto' }[a.tipo];
    this.el.replaceChildren(Object.assign(document.createElement('small'), { textContent: rot }), Object.assign(document.createElement('b'), { textContent: a.texto }));
    void this.el.offsetWidth; this.el.classList.add('entra');
    sonidos.sonar(a.tipo === 'objeto' ? 'recoger' : a.tipo);
    this.restante = a.tipo === 'capitulo' ? 6500 : a.tipo === 'objeto' ? 2200 : 3600;
  }
  get panelAbierto() { return !this.panel.hidden; }
  cerrarPanel() { this.panel.hidden = true; }
  abrirPanel(titulo, nodos) {
    this.panel.hidden = false; this.panel.querySelector('h1').textContent = titulo; this.panel.querySelector('.cuerpo').replaceChildren(...nodos);
  }
  diario() {
    const nodos = [], el = (t, c, tx) => Object.assign(document.createElement(t), { className: c ?? '', textContent: tx ?? '' });
    const f=this.h.estado.familia;
    if(f && this.h.cumple('ya:s_albacara')){
      const hecha=['vuelta','hablado','vacia'].includes(f.etapa);
      const fila=el('div','mision '+(hecha?'hecha':'activa'));
      fila.append(el('h2','',(hecha?'✔':'▶')+' Un paseo al Albacara · Secundaria'),
        el('p','desc',hecha?'Claudia y Miriam ya están en el Albacara. Fallos: '+f.fallos:
          'Habla con tus hermanas en casa para llevarlas al Albacara y aparcar el Tesla.'));
      nodos.push(fila);
    }
    for (const m of this.h.misiones()) {
      const caja = el('div', `mision ${m.estado}`); const n = this.h.d.misiones;
      caja.append(el('h2', '', `${m.estado === 'hecha' ? '✔ ' : m.estado === 'activa' ? '▶ ' : '· '}${m.nombre}`));
      if (m.estado === 'pendiente') continue;   // las misiones futuras no se enseñan
      caja.append(el('p', 'desc', m.descripcion));
      const ul = el('ul'); for (const p of m.pasos.filter(p => p.hecho || p.actual)) ul.append(el('li', p.actual ? 'actual' : 'hecho', `${p.hecho ? '✔' : '○'} ${p.texto}`));
      caja.append(ul); nodos.push(caja);
    }
    this.abrirPanel('Misiones', nodos);
  }
  inventario() {
    const nodos = [], inv = this.h.estado.inv;
    if (!inv.length) nodos.push(Object.assign(document.createElement('p'), { textContent: 'Todavía no llevas ningún objeto.' }));
    for (const o of inv) {
      const d = this.h.d.objetos[o] ?? { nombre: o }, f = document.createElement('div'); f.className = 'objeto';
      const im = document.createElement('img'); im.src = url(d.icono) ?? ''; im.alt = '';
      const t = document.createElement('div'); t.innerHTML = '<b></b><br><span></span>'; t.querySelector('b').textContent = d.nombre; t.querySelector('span').textContent = d.desc ?? '';
      f.append(im, t); nodos.push(f);
    }
    this.abrirPanel('Inventario', nodos);
  }
}
