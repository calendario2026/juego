/** Plano de Baeza: muestra dónde estás y a dónde tienes que ir. Se abre con M, con el botón MAPA o desde el menú. */
export class Plano {
  constructor(imagen) {
    this.img = imagen; this.el = document.getElementById('plano'); this.cv = this.el.querySelector('canvas');
    this.cv.width = imagen.width; this.cv.height = imagen.height; this.ctx = this.cv.getContext('2d'); this.reloj = null; this.fase = 0;
    this.el.addEventListener('pointerdown', e => { e.stopPropagation(); this.cerrar(); });
  }
  get abierto() { return !this.el.hidden; }
  /** yo = {x, y} sobre la imagen del plano; meta = {x, y, texto} o null; lugar = texto de dónde estás. */
  abrir(yo, meta, lugar) {
    this.yo = yo; this.meta = meta; this.el.hidden = false;
    this.el.querySelector('.donde').textContent = `Estás en: ${lugar}`;
    this.el.querySelector('.meta').textContent = meta ? `Objetivo: ${meta.texto}` : 'Sin objetivo por ahora.';
    this.pintar(); this.reloj = setInterval(() => { this.fase = (this.fase + 1) % 6; this.pintar(); }, 160);
  }
  cerrar() { clearInterval(this.reloj); this.el.hidden = true; }
  pintar() {
    const c = this.ctx, W = this.cv.width, f = this.fase, esc = W / 1672;
    c.drawImage(this.img, 0, 0);
    c.fillStyle = 'rgba(20,10,25,.18)'; c.fillRect(0, 0, W, this.cv.height);
    if(this.casa){
      const x=this.casa[0]*esc,y=this.casa[1]*esc;
      c.save();c.translate(x,y);c.scale(esc,esc);
      c.fillStyle='#1759cd';c.strokeStyle='#fff';c.lineWidth=5;
      c.beginPath();c.arc(0,-115,39,0,Math.PI*2);c.fill();c.stroke();
      c.fillStyle='#fff';c.textAlign='center';c.textBaseline='middle';
      c.font='bold 60px monospace';c.fillText('?',0,-112);c.restore();
    }
    const { yo, meta } = this;
    if (meta && !meta.todas?.length) {
      c.save(); c.strokeStyle = '#fff'; c.lineWidth = 7 * esc; c.setLineDash([22 * esc, 16 * esc]); c.lineDashOffset = -f * 5;
      c.beginPath(); c.moveTo(yo.x, yo.y); c.lineTo(meta.x, meta.y); c.stroke();
      c.strokeStyle = '#ff9d1c'; c.lineWidth = 3.5 * esc; c.stroke(); c.restore();
      const r = (24 + f * 3) * esc;
      c.beginPath(); c.arc(meta.x, meta.y, r, 0, 7); c.strokeStyle = `rgba(255,157,28,${1 - f / 7})`; c.lineWidth = 6 * esc; c.stroke();
      c.fillStyle = '#ff9d1c'; c.strokeStyle = '#5a3a52'; c.lineWidth = 5 * esc;
      c.beginPath(); c.moveTo(meta.x, meta.y); c.lineTo(meta.x - 20 * esc, meta.y - 52 * esc); c.lineTo(meta.x + 20 * esc, meta.y - 52 * esc); c.closePath(); c.fill(); c.stroke();
      c.beginPath(); c.arc(meta.x, meta.y - 62 * esc, 22 * esc, 0, 7); c.fill(); c.stroke();
      c.fillStyle = '#5a3a52'; c.beginPath(); c.arc(meta.x, meta.y - 62 * esc, 8 * esc, 0, 7); c.fill();
    }
    for (const q of meta?.todas ?? []) {   // varios sitios posibles, cada uno con su nombre
      c.beginPath(); c.arc(q.x, q.y, 20 * esc, 0, 7); c.fillStyle = '#ff9d1c'; c.fill(); c.strokeStyle = '#5a3a52'; c.lineWidth = 6 * esc; c.stroke();
      c.font = `bold ${30 * esc}px ui-monospace, Menlo, Consolas, monospace`; c.textAlign = 'center'; c.lineWidth = 9 * esc; c.strokeStyle = '#fff'; c.fillStyle = '#5a3a52';
      c.strokeText(q.nombre, q.x, q.y - 32 * esc); c.fillText(q.nombre, q.x, q.y - 32 * esc);
    }
    c.beginPath(); c.arc(yo.x, yo.y, 17 * esc, 0, 7); c.fillStyle = '#e83a5a'; c.fill(); c.strokeStyle = '#fff'; c.lineWidth = 6 * esc; c.stroke();
    if (f < 3) { c.beginPath(); c.arc(yo.x, yo.y, (30 + f * 6) * esc, 0, 7); c.strokeStyle = 'rgba(232,58,90,.8)'; c.lineWidth = 5 * esc; c.stroke(); }
    c.font = `bold ${34 * esc}px ui-monospace, Menlo, Consolas, monospace`; c.textAlign = 'center';
    c.lineWidth = 8 * esc; c.strokeStyle = '#fff'; c.fillStyle = '#a8195a'; c.strokeText('TÚ', yo.x, yo.y - 38 * esc); c.fillText('TÚ', yo.x, yo.y - 38 * esc);
  }
}
