import { url } from '../recursos.js';
/** Fotogramas: la pantalla se oscurece y se muestra una imagen fija (sin animaciones) con una frase. Intro/clic para seguir.
 *  Se definen en public/data/historia.json ("fotogramas") y se lanzan desde los diálogos con "foto:NOMBRE" (NOMBRE puede ser una lista "a,b,c").
 *  Las imágenes salen de recursos.js (src/assets/fotos/*.png): para cambiar una, pon otra con el mismo nombre. */
const limpia = t => String(t ?? '').replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
export class Fotogramas {
  constructor(datos) {
    this.datos = datos ?? {}; this.el = document.getElementById('escena'); this.lista = null; this.i = 0; this.fin = null;
    this.el.onclick = () => this.accion('a');
  }
  get abierto() { return !!this.lista; }
  /** Devuelve una promesa que se cumple al cerrar el último fotograma. */
  mostrar(clave) {
    const sec = this.datos[clave], nombres = typeof sec === 'string' ? sec.split(',') : [clave];
    const lista = nombres.map(n => this.datos[n.trim()]).filter(f => f && typeof f === 'object');
    if (!lista.length) return Promise.resolve();
    return new Promise(res => { this.lista = lista; this.i = 0; this.fin = res; this.el.hidden = false; document.body.classList.add('foto'); this.pintar(); requestAnimationFrame(() => this.el.classList.add('visible')); });
  }
  pintar() {
    const f = this.lista[this.i], src = f.imagen ? url(f.imagen) : '';
    this.el.innerHTML = `${src ? `<img alt="" src="${src}">` : ''}<p class="${f.grande ? 'grande' : ''}">${limpia(f.texto)}</p><small>${document.getElementById('controles').classList.contains('visible') ? 'Toca para seguir' : 'Intro para seguir'}</small>`;
  }
  accion(a) {
    if (!this.lista || !['a', 'b', 'menu'].includes(a)) return;
    if (++this.i < this.lista.length) return this.pintar();
    const fin = this.fin; this.lista = null; this.fin = null; this.el.classList.remove('visible'); document.body.classList.remove('foto');
    setTimeout(() => { if (!this.lista) { this.el.hidden = true; this.el.innerHTML = ''; } }, 350); fin?.();
  }
}
