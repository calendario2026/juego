import { entrada } from '../systems/InputSystem.js';
export function crearControles() {
  const raiz = document.getElementById('controles');
  const tactil = matchMedia('(pointer: coarse)').matches || navigator.maxTouchPoints > 0;
  raiz.classList.toggle('visible', tactil);
  addEventListener('pointerdown', e => { if (e.pointerType === 'touch') raiz.classList.add('visible'); });
  const joy = document.getElementById('cruceta');
  let id = null, anterior = null;
  const actualizar = e => {
    const r = joy.getBoundingClientRect(), radio = r.width / 2;
    const x = e.clientX - r.left - radio, y = e.clientY - r.top - radio, dist = Math.hypot(x, y);
    let d = null;
    if (dist > radio * 0.2) {
      const ax = Math.abs(x), ay = Math.abs(y);
      // histéresis: cerca de la diagonal se mantiene el eje anterior para que no tiemble
      const horizontal = anterior === 'left' || anterior === 'right' ? ax * 1.2 > ay : anterior ? ax > ay * 1.2 : ax > ay;
      d = horizontal ? (x < 0 ? 'left' : 'right') : (y < 0 ? 'up' : 'down');
    }
    if (d && d !== anterior) entrada.pulsar(d);
    anterior = entrada.tactil = d;
    joy.dataset.dir = d ?? '';
  };
  const soltar = () => { id = null; anterior = null; entrada.tactil = null; joy.dataset.dir = ''; };
  joy.addEventListener('pointerdown', e => { e.preventDefault(); if (id !== null) return; id = e.pointerId; try { joy.setPointerCapture(id); } catch {} actualizar(e); });
  joy.addEventListener('pointermove', e => { if (e.pointerId === id) actualizar(e); });
  for (const t of ['pointerup', 'pointercancel', 'lostpointercapture']) joy.addEventListener(t, e => { if (e.pointerId === id) soltar(); });
  addEventListener('soltar-controles', () => { soltar(); raiz.querySelectorAll('.activo').forEach(b => b.classList.remove('activo')); });
  for (const b of raiz.querySelectorAll('[data-accion]')) {
    b.addEventListener('pointerdown', e => { e.preventDefault(); b.classList.add('activo'); entrada.pulsar(b.dataset.accion); });
    for (const t of ['pointerup', 'pointercancel', 'pointerleave']) b.addEventListener(t, () => b.classList.remove('activo'));
  }
  const correr = document.getElementById('bR');
  // correr: se corre mientras el botón está pulsado (se puede mover la cruceta con el otro dedo)
  const correrId = { v: null }, fin = e => { if (e.pointerId !== correrId.v) return; correrId.v = null; entrada.correrFijo = false; correr.classList.remove('encendido'); correr.setAttribute('aria-pressed', 'false'); };
  correr.addEventListener('pointerdown', e => { e.preventDefault(); correrId.v = e.pointerId; try { correr.setPointerCapture(e.pointerId); } catch {} entrada.correrFijo = true; correr.classList.add('encendido'); correr.setAttribute('aria-pressed', 'true'); });
  for (const t of ['pointerup', 'pointercancel', 'lostpointercapture']) correr.addEventListener(t, fin);
  addEventListener('soltar-controles', () => { correrId.v = null; entrada.correrFijo = false; correr.classList.remove('encendido'); });
  for (const t of ['touchmove', 'contextmenu', 'gesturestart', 'dblclick']) document.addEventListener(t, e => { if (!e.target.closest?.('.panel')) e.preventDefault(); }, { passive: false });
}
