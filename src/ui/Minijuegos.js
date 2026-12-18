import { url } from '../recursos.js';
import { sonidos } from '../systems/Sonidos.js';
/** Vistas interactivas: "Mirar más de cerca" (paredes con pintadas) y el caldero de alquimia fantástica (ingredientes de mentira). */
const ESCRITOS = {
  leones: ['BAEZA 1985', 'LUCÍA + DANI', '¡ARRIBA JAÉN!', 'MARI WAS HERE', 'SOL', 'AQUÍ SE BEBE AGUA'],
  catedral: ['ANTONIO 1932', 'PAZ', 'A.M.D.G.', 'JUAN Y ELENA', 'PEDRO ESTUVO AQUÍ', 'GRACIAS'],
  instituto: ['SELECTIVIDAD YA', '3º B RULES', 'SUSPENSOS = 0', 'LAURA ♥ ??', 'NO HAY CLASE', 'LUNES NO'],
  albacara: ['ZAS', 'J + M', 'AMA', 'BAEZA', 'PACO WAS HERE', 'LA RONDA'],
};
const COLORES = ['#b0454a', '#4a6ab0', '#3a3a42', '#5a8a5a', '#8a4aa8', '#c07a2a'];
export class Minijuegos {
  constructor(escena, juego) { this.g = juego; this.el = document.getElementById('mini'); this.modo = null; }
  get abierto() { return !!this.modo; }
  accion(a) { this.modo === 'pared' ? this.accionPared(a) : this.modo === 'alquimia' ? this.accionAlq(a) : null; }
  // ---------------------------------------------------------- PARED
  pared(id, correcta) {
    this.modo = 'pared'; this.id = id; this.correcta = correcta; this.sel = 0; this.hallado = false; this.vistos = 0; this.pintado = 0;
    this.el.hidden = false; this.el.className = 'pared'; this.el.innerHTML = '<div class="marcoPared"><canvas width="320" height="180"></canvas></div><div class="leyenda"></div><small>Flechas + Intro para leer los garabatos · Esc cierra</small>';
    this.cv = this.el.querySelector('canvas'); this.ley = this.el.querySelector('.leyenda');
    this.cv.onclick = e => { const r = this.cv.getBoundingClientRect(), x = (e.clientX - r.left) / r.width * 320, y = (e.clientY - r.top) / r.height * 180; const k = this.zonas.findIndex(z => x >= z.x && x <= z.x + z.w && y >= z.y - z.h && y <= z.y + 4); if (k >= 0) { this.sel = k; this.leer(); } };
    // los garabatos
    const rnd = (() => { let a = [...id].reduce((s, c) => s * 31 + c.charCodeAt(0), 7); return () => { a = (a * 1664525 + 1013904223) >>> 0; return a / 4294967296; }; })();
    this.piedras = []; for (let y = 0; y < 180; y += 18) for (let x = (y / 18) % 2 ? -20 : 0; x < 320; x += 40) this.piedras.push({ x, y, w: 38, h: 16, c: 200 + Math.floor(rnd() * 30) });
    this.zonas = []; const textos = [...ESCRITOS[id]]; if (id === correcta) textos.splice(2, 0, 'ROGELIO LLAVE');
    textos.forEach((t, i) => { const col = i % 3, fila = Math.floor(i / 3); this.zonas.push({ t, x: 18 + col * 100 + rnd() * 20, y: 40 + fila * 70 + rnd() * 24, rot: (rnd() - .5) * .25, c: COLORES[Math.floor(rnd() * COLORES.length)], tam: 10 + Math.floor(rnd() * 4), w: 0, h: 11, correcto: t === 'ROGELIO LLAVE' }); });
    this.zonas.find(z => z.correcto) && Object.assign(this.zonas.find(z => z.correcto), { tam: 8, c: '#5a2a6a' });
    this.ley.textContent = 'Una pared de piedra llena de garabatos. Elige uno para leerlo de cerca.';
    this.t0 = performance.now(); this.zoom = 1; this.foco = null; this.bucle();
  }
  bucle() {
    if (this.modo !== 'pared') return; const c = this.cv.getContext('2d'), t = (performance.now() - this.t0) / 1000;
    c.save(); c.clearRect(0, 0, 320, 180);
    if (this.foco) { const f = this.foco, k = Math.min(1, (performance.now() - f.t) / 900), e = 1 - (1 - k) * (1 - k), z = 1 + e * 2.4, tx = f.z.x + f.z.w / 2, ty = f.z.y - 4; c.translate(160, 90); c.scale(z, z); c.translate(-tx, -ty); }
    for (const p of this.piedras) { c.fillStyle = `rgb(${p.c},${p.c - 28},${p.c - 70})`; c.fillRect(p.x, p.y, p.w, p.h); c.fillStyle = 'rgba(0,0,0,.12)'; c.fillRect(p.x, p.y + p.h - 2, p.w, 2); c.fillStyle = 'rgba(255,255,255,.12)'; c.fillRect(p.x, p.y, p.w, 1); }
    c.textBaseline = 'alphabetic';
    this.zonas.forEach((z, i) => {
      c.save(); c.translate(z.x, z.y); c.rotate(z.rot); c.font = `bold ${z.tam}px "Comic Sans MS", "Bradley Hand", cursive`; z.w = c.measureText(z.t).width; c.fillStyle = z.c; c.globalAlpha = z.correcto ? .85 : .75; c.fillText(z.t, 0, 0); c.restore();
      if (i === this.sel && !this.foco) { c.strokeStyle = '#ffe27a'; c.lineWidth = 1.5; c.setLineDash([3, 2]); c.lineDashOffset = -t * 8; c.strokeRect(z.x - 3, z.y - z.h - 1, z.w + 6, z.h + 6); c.setLineDash([]); }
    });
    if (this.foco && this.foco.z.correcto) { const z = this.foco.z; c.save(); c.globalAlpha = .5 + .4 * Math.sin(t * 8); c.strokeStyle = '#fff6a0'; c.lineWidth = 2; c.strokeRect(z.x - 5, z.y - z.h - 3, z.w + 10, z.h + 10); c.restore(); }
    c.restore(); requestAnimationFrame(() => this.bucle());
  }
  accionPared(a) {
    if (this.foco) return;
    if (a === 'b' || a === 'menu') return this.cerrarPared();
    if (a === 'left' || a === 'up') this.sel = (this.sel + this.zonas.length - 1) % this.zonas.length;
    else if (a === 'right' || a === 'down') this.sel = (this.sel + 1) % this.zonas.length;
    else if (a === 'a') this.leer();
    if (a !== 'a') sonidos.sonar('click');
  }
  leer() {
    const z = this.zonas[this.sel]; this.vistos++;
    if (z.correcto) {
      this.foco = { z, t: performance.now() }; sonidos.sonar('misterio'); this.ley.textContent = '¡Ahí hay algo escrito con otra letra…!';
      setTimeout(() => { this.ley.textContent = 'ROGELIO LLAVE'; this.ley.classList.add('hallazgo'); sonidos.sonar('completada'); }, 1000);
      setTimeout(() => { this.hallado = true; this.cerrarPared(); }, 3200);
    } else { this.ley.textContent = `«${z.t}» — no es lo que busco.`; sonidos.sonar('click'); }
  }
  cerrarPared() { const r = { hallado: this.hallado, id: this.id }; this.modo = null; this.el.hidden = true; this.g.alCerrarMini(r); }
  // ---------------------------------------------------------- ALQUIMIA (el caldero de Rogelio: solo un orden de mentira, sin cantidades ni procesos)
  alquimia() {
    this.modo = 'alquimia'; this.mezcla = []; this.sel = 0; this.fin = false; this.el.hidden = false; this.el.className = 'alquimia';
    const ing = ['luna', 'trueno', 'estrella'], d = this.g.historia.d.objetos;
    this.el.innerHTML = '<div class="panel"><h1>El caldero de Rogelio</h1><p>Echa los tres sacos al caldero en el mismo orden en que los recogiste.</p><img class="caldero" alt=""><div class="slots"></div><div class="ings"></div><div class="msg"></div><small>Flechas + Intro · Esc cierra</small></div>';
    this.el.querySelector('.caldero').src = url('obj_caldero');
    const caja = this.el.querySelector('.ings');
    this.botones = ing.map((k, i) => { const b = document.createElement('button'); b.className = 'ing'; b.innerHTML = `<img alt=""><span></span>`; b.querySelector('img').src = url(d[k].icono); b.querySelector('span').textContent = d[k].nombre; b.onclick = () => { this.sel = i; this.echar(k); }; caja.append(b); return b; });
    this.ingr = ing; this.pintarAlq();
  }
  pintarAlq() {
    this.botones.forEach((b, i) => { b.classList.toggle('sel', i === this.sel); b.disabled = this.mezcla.includes(this.ingr[i]); });
    const d = this.g.historia.d.objetos, s = this.el.querySelector('.slots'); s.replaceChildren(...[0, 1, 2].map(i => { const e = document.createElement('div'); e.className = 'slot'; if (this.mezcla[i]) { const im = document.createElement('img'); im.src = url(d[this.mezcla[i]].icono); e.append(im); } return e; }));
  }
  echar(k) {
    if (this.fin || this.mezcla.includes(k)) return; this.mezcla.push(k); sonidos.sonar('recoger'); this.pintarAlq();
    if (this.mezcla.length < 3) return;
    const orden = this.g.historia.estado.inv.filter(o => ['luna', 'trueno', 'estrella'].includes(o)).join(), bien = this.mezcla.join() === orden, m = this.el.querySelector('.msg'); this.fin = true;
    if (bien) { m.textContent = '¡Listo! El caldero ha dado el polvo de Rogelio.'; sonidos.sonar('completada'); setTimeout(() => this.cerrarAlq(true), 1800); }
    else { m.textContent = 'No pasa nada. Prueba otro orden.'; sonidos.sonar('error'); setTimeout(() => { this.mezcla = []; this.fin = false; m.textContent = ''; this.pintarAlq(); }, 1400); }
  }
  accionAlq(a) {
    if (a === 'b' || a === 'menu') return this.cerrarAlq(false);
    if (a === 'left' || a === 'up') { this.sel = (this.sel + 2) % 3; this.pintarAlq(); } else if (a === 'right' || a === 'down') { this.sel = (this.sel + 1) % 3; this.pintarAlq(); } else if (a === 'a') this.echar(this.ingr[this.sel]);
  }
  cerrarAlq(exito) { this.modo = null; this.el.hidden = true; this.g.alCerrarMini({ alquimia: true, exito }); }
}
