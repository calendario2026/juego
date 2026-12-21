import { url } from '../recursos.js';
import { sonidos } from '../systems/Sonidos.js';
/** Vistas interactivas: "Mirar más de cerca" (paredes con pintadas) y el caldero de alquimia fantástica (ingredientes de mentira). */
// Coordenadas en las fotos originales, en orden de lectura.
const PINTADAS = {
  leones: [1311,1200, [
    [90,520,590,670,'MD CALVO'],[715,515,1160,675,'CARLA FEA'],
    [90,680,710,900,'@ccruzrodr10'],[780,680,1170,914,'PUTA PSOE'],
    [75,930,475,1150,'ROGELIO LLAVE'],[690,915,1305,1155,'LOS OCHÍOS SON DE ÚBEDA']]],
  instituto: [1536,1024, [
    [95,95,740,385,'BASURA DE INSTITUTO'],[880,80,1520,415,'LORITE MUÉRETE'],
    [18,390,775,610,'@carliitooss2011_'],[850,450,1525,650,'@romaan_lf'],
    [60,675,690,880,'@anaamg_012'],[860,655,1530,965,'LUISA APRUÉBAME']]],
  catedral: [1536,1024, [
    [55,80,730,375,'PEDRO CABRERA DIMISIÓN'],[980,110,1500,330,'17-07-2014'],
    [125,395,760,690,'SALUD Y LIBERTAD'],[845,450,1520,630,'BAEZA > ÚBEDA'],
    [80,710,800,920,'ISAÍAS 41:10'],[920,660,1520,960,'ELIZONDO ESTAFA']]],
  albacara: [1448,1086, [
    [20,35,840,415,'PEDRO ANTONIO ESTUVO AQUÍ'],[850,100,1435,470,'@irene_ch_c guarra'],[12,425,710,775,'BAJAD LOS PRECIOS'],
    [720,490,1440,750,'ALBA x JOSE'],[30,785,850,1020,'PERRO SANXE'],[870,765,1440,1010,'@queras_05']]]
};
export class Minijuegos {
  constructor(escena, juego) { this.g = juego; this.el = document.getElementById('mini'); this.modo = null; }
  get abierto() { return !!this.modo; }
  accion(a) { this.modo === 'pared' ? this.accionPared(a) : this.modo === 'alquimia' ? this.accionAlq(a) : null; }
  // ---------------------------------------------------------- PARED
  pared(id, correcta) {
    this.modo = 'pared'; this.id = id; this.correcta = correcta; this.sel = 0; this.hallado = false; this.vistos = 0; this.pintado = 0;
    const [w,h,zonas] = PINTADAS[id];
    this.zonas = zonas.map(([x,y,r,b,t]) => ({x,y,w:r-x,h:b-y,t,correcto:id === correcta && t === 'ROGELIO LLAVE'}));
    this.el.hidden = false; this.el.className = 'pared';
    this.el.innerHTML = '<div class="marcoPared"><canvas></canvas></div><div class="leyenda"></div><small></small>';
    this.el.querySelector('small').textContent = document.getElementById('controles').classList.contains('visible') ? 'Toca una pintada · B para salir' : 'Flechas + Intro para leer · Esc para salir';
    const cv = this.cv = this.el.querySelector('canvas');
    cv.width=w; cv.height=h;
    this.ley = this.el.querySelector('.leyenda');
    this.ley.textContent = 'Elige una pintada para leerla de cerca.';
    cv.onclick = e => {
      if (this.foco) return;
      const r=cv.getBoundingClientRect(), x=(e.clientX-r.left)*w/r.width, y=(e.clientY-r.top)*h/r.height;
      const k=this.zonas.findIndex(z => x>=z.x && x<=z.x+z.w && y>=z.y && y<=z.y+z.h);
      if (k>=0) { this.sel=k; this.leer(); }
    };
    this.foco=null;
    this.imagen=new Image();
    this.imagen.onload=()=>{ if (cv === this.cv) this.dibujarPared(); };
    this.imagen.src=url('cap_'+id);
  }
  dibujarPared() {
    if (this.modo !== 'pared' || !this.imagen.naturalWidth) return;
    const c=this.cv.getContext('2d'), {width:w,height:h}=this.cv, z=this.zonas[this.sel];
    c.save();
    if (this.foco) {
      const t=Math.min(1,(performance.now()-this.foco.t)/900), zoom=1+1.55*t*(2-t);
      const offset=(centro,lado)=>Math.min(lado*(zoom-1),Math.max(0,centro*zoom-lado/2));
      c.translate(-offset(z.x+z.w/2,w),-offset(z.y+z.h/2,h));
      c.scale(zoom,zoom);
      if (t<1) requestAnimationFrame(()=>this.dibujarPared());
    }
    c.drawImage(this.imagen,0,0,w,h);
    c.lineWidth=10; c.strokeStyle='#352135'; c.strokeRect(z.x,z.y,z.w,z.h);
    c.lineWidth=6; c.strokeStyle='#ffe27a'; c.strokeRect(z.x,z.y,z.w,z.h); c.restore();
  }
  accionPared(a) {
    if (this.foco) return;
    if (a === 'b' || a === 'menu') return this.cerrarPared();
    if (a === 'left' || a === 'up') this.sel = (this.sel + this.zonas.length - 1) % this.zonas.length;
    else if (a === 'right' || a === 'down') this.sel = (this.sel + 1) % this.zonas.length;
    else if (a === 'a') this.leer();
    if (a !== 'a') { this.dibujarPared(); sonidos.sonar('click'); }
  }
  leer() {
    const z = this.zonas[this.sel]; this.vistos++; this.dibujarPared();
    if (z.correcto) {
      this.foco = { z, t: performance.now() }; this.dibujarPared(); sonidos.sonar('misterio'); this.ley.textContent = '¡Ahí hay algo escrito con otra letra…!';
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
