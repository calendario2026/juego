/** Sonidos provisionales creados con WebAudio. Para usar tus propios sonidos edita public/data/sonidos.json
 *  (por ejemplo { "llave": "sonidos/llave.mp3" }) y sube el archivo a la carpeta public/sonidos: se usará en lugar del sintetizado. */
const ARCHIVOS = {};
export function cargarSonidos(tabla) { for (const [k, v] of Object.entries(tabla ?? {})) if (typeof v === 'string' && v.trim() && !k.startsWith('_')) ARCHIVOS[k] = v.trim(); }
class Sonidos {
  constructor() {
    this.ctx = null;
    this.mudo = false;
    this.musica = 45;
    this.efectos = 100;
    try {
      this.mudo = localStorage.getItem('mi-rpg-mudo') === '1';
      for (const canal of ['musica','efectos']) {
        const valor = localStorage.getItem('mi-rpg-' + canal);
        if (valor !== null && Number(valor)>=0 && Number(valor)<=100) this[canal]=Number(valor);
      }
    } catch {}
  }
  nivel(canal, porcentaje) {
    this[canal] = Math.min(100, Math.max(0, porcentaje));
    try { localStorage.setItem('mi-rpg-' + canal, this[canal]); } catch {}
    if (this.mudo && porcentaje > 0) this.alternar();
    this.aplicar();
  }
  aplicar() {
    if (this.salida) this.salida.gain.setTargetAtTime(this.mudo ? 0 : this.efectos/100, this.ctx.currentTime, .012);
  }
  iniciar() {
    if (!this.ctx) { const A = window.AudioContext || window.webkitAudioContext; if (!A) return false; try { this.ctx = new A();
      this.salida = this.ctx.createGain();
      this.salida.gain.value = this.mudo ? 0 : this.efectos/100;
      this.salida.connect(this.ctx.destination); } catch { return false; } }
    if (['suspended','interrupted'].includes(this.ctx.state)) this.ctx.resume().catch(() => {});
    return true;
  }
  alternar() { this.mudo = !this.mudo; try { localStorage.setItem('mi-rpg-mudo', this.mudo ? '1' : '0'); } catch {} this.aplicar(); return this.mudo; }
  tono(f0, f1, dur, tipo = 'sine', vol = 0.12, ini = 0) {
    const c = this.ctx, t = c.currentTime + ini, o = c.createOscillator(), g = c.createGain();
    o.type = tipo; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(Math.max(20, f1), t + dur);
    g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(vol, t + 0.015); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    o.connect(g).connect(this.salida); o.start(t); o.stop(t + dur + 0.05);
  }
  ruido(dur, vol = 0.2, f0 = 2000, f1 = 200, ini = 0) {
    const c = this.ctx, t = c.currentTime + ini, n = Math.floor(c.sampleRate * dur), b = c.createBuffer(1, n, c.sampleRate), d = b.getChannelData(0);
    for (let i = 0; i < n; i++) d[i] = Math.random() * 2 - 1;
    const s = c.createBufferSource(), fl = c.createBiquadFilter(), g = c.createGain(); s.buffer = b; fl.type = 'lowpass';
    fl.frequency.setValueAtTime(f0, t); fl.frequency.exponentialRampToValueAtTime(Math.max(30, f1), t + dur);
    g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    s.connect(fl).connect(g).connect(this.salida); s.start(t);
  }
  /** Reproduce un efecto por nombre. */
  sonar(n) {
    if (this.mudo || !this.efectos || !this.iniciar()) return;
    if (ARCHIVOS[n]) { const a=new Audio(ARCHIVOS[n]); a.volume=this.efectos/100; a.play().catch(() => {}); return; }
    switch (n) {
      case 'nueva': [523, 659, 784].forEach((f, i) => this.tono(f, f, 0.35, 'triangle', 0.12, i * 0.11)); break;
      case 'completada': [523, 659, 784, 1047].forEach((f, i) => this.tono(f, f, 0.4, 'triangle', 0.12, i * 0.1)); break;
      case 'capitulo': [392, 523, 659, 784, 1047, 1319].forEach((f, i) => this.tono(f, f, 0.8, 'triangle', 0.1, i * 0.18)); break;
      case 'recoger': this.tono(660, 990, 0.18, 'square', 0.06); this.tono(990, 1320, 0.22, 'square', 0.06, 0.12); break;
      case 'error': this.tono(160, 90, 0.3, 'sawtooth', 0.1); this.ruido(0.3, 0.1, 800, 100); break;
      case 'llave':   // llavero tintineando, giro de la cerradura, "clac" y chirrido de la puerta
        [2400, 3300, 2800, 3600, 3000].forEach((f, i) => this.tono(f, f * 0.97, 0.3, 'sine', 0.05, i * 0.06));
        this.ruido(0.1, 0.08, 7000, 2000, 0.35); this.tono(180, 150, 0.06, 'square', 0.09, 0.62); this.tono(120, 90, 0.08, 'square', 0.1, 0.72);
        this.tono(220, 330, 0.9, 'sawtooth', 0.03, 1.0); this.ruido(0.8, 0.05, 1500, 400, 1.0); break;
      case 'explosion':   // sonido de prueba (3 s): estruendo grave + estallido + ruido que se apaga
        this.tono(90, 30, 2.4, 'sawtooth', 0.28); this.tono(60, 25, 3.0, 'sine', 0.35); this.ruido(0.5, 0.5, 6000, 800); this.ruido(2.8, 0.3, 1500, 60, 0.15); this.ruido(1.2, 0.18, 500, 80, 1.8); break;
      case 'chispa': this.tono(1800, 2800, 0.1, 'sine', 0.04); this.tono(2400, 3400, 0.1, 'sine', 0.03, 0.06); break;
      case 'burbuja': this.tono(300, 700, 0.12, 'sine', 0.08); break;
      case 'misterio': [220, 233, 311].forEach((f, i) => this.tono(f, f * 0.99, 1.4, 'sine', 0.06, i * 0.3)); break;
      case 'click': this.tono(700, 500, 0.05, 'square', 0.04); break;
    }
  }
  /** (Ya no hay sonido ambiental: se conserva para no romper llamadas antiguas.) */
  ambiente() {}
}
export const sonidos = new Sonidos();
addEventListener('pointerdown', () => sonidos.iniciar(), { once: true });
addEventListener('keydown', () => sonidos.iniciar(), { once: true });
