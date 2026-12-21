import { sonidos } from './Sonidos.js';

// En Safari la música usa el contexto que ya desbloquean los efectos.
// Solo se conservan comprimidas las próximas pistas. El reloj avanza con el sonido.
const usarAudioWeb = () => (/iPhone|iPad|iPod/.test(navigator.userAgent) || /Apple/.test(navigator.vendor))
  && /^https?:$/.test(location.protocol) && (window.AudioContext||window.webkitAudioContext);
let audioSafari;
export function prepararMusica() {
  if(usarAudioWeb()) audioSafari ??= new MusicaWeb();
}
class MusicaWeb {
  constructor() {
    this.archivos=new Map();
    this.cola=Promise.resolve();
    this.turno=0;
    this.tema=null;
    this.atenuacion=1;
    this.bloqueado=true;
    this.audio=this;
    this.precargar('intro');
    const activar=()=>{
      // Solicitar la salida multimedia al desbloquear el audio en iOS.
      try {
        if(navigator.audioSession && navigator.audioSession.type!=='playback')
          navigator.audioSession.type='playback';
      } catch {}
      if (!sonidos.iniciar()) {
        if(this.respaldo?.paused && !this.respaldo.ended) this.reintentar();
        else if(!this.respaldo) this.alternativa();
        return;
      }
      const c=sonidos.ctx;
      if (!this.ganancia) {
        this.ganancia=c.createGain();
        this.ganancia.connect(c.destination);
        this.volumenActual();
        // El gesto debe iniciar una fuente real en el contexto de iOS.
        const pulso=c.createBufferSource();
        pulso.buffer=c.createBuffer(1,1,c.sampleRate);
        pulso.connect(this.ganancia); pulso.start();
        c.addEventListener('statechange',()=>this.estado());
      }
      this.estado();
      if(this.tema && !this.fuente && !this.cargando && !this.ended && !this.respaldo) this.iniciar();
      if(this.respaldo?.paused && !this.respaldo.ended) this.reintentar();
    };
    for(const ev of ['touchend','click','keydown','pointerup']) addEventListener(ev,activar,true);
    addEventListener('pageshow',()=>{if(this.ganancia || this.respaldo)activar();});
    document.addEventListener('visibilitychange',()=>{
      if(document.hidden) {
        this.respaldo?.pause();
        if(this.ganancia && sonidos.ctx.state==='running') sonidos.ctx.suspend().catch(()=>{});
      } else if(this.ganancia || this.respaldo) activar();
    });
  }
  estado() {
    this.bloqueado=this.respaldo ? this.respaldo.paused : !this.ganancia || sonidos.ctx?.state!=='running';
  }
  get paused(){return this.respaldo?.paused ?? (!this.fuente || sonidos.ctx.state!=='running');}
  get currentTime(){
    if(this.respaldo) return this.respaldo.currentTime;
    if(!this.fuente) return 0;
    const t=Math.max(0,sonidos.ctx.currentTime-this.inicio);
    return this.fuente.loop ? t%this.duracion : Math.min(t,this.duracion);
  }
  ruta(k){return (window.__AUDIO__ ?? 'sonidos/')+k+'.mp3'+(k==='julio'?'?v=4':'');}
  precargar(k){
    if(!this.archivos.has(k)) {
      if(this.archivos.size>=4) this.archivos.delete(this.archivos.keys().next().value);
      const tarea=fetch(this.ruta(k)).then(r=>{
        if(!r.ok) throw Error(k);
        return r.arrayBuffer();
      }).catch(()=>{this.archivos.delete(k);return null;});
      this.archivos.set(k,tarea);
    }
    return this.archivos.get(k);
  }
  volumenActual(){
    const nivel=sonidos.mudo?0:Math.min(1,sonidos.musica/100*this.atenuacion);
    if(this.ganancia && nivel!==this.nivel) {
      this.nivel=nivel;
      this.ganancia.gain.setTargetAtTime(nivel,sonidos.ctx.currentTime,.015);
    }
    if(this.respaldo) { this.respaldo.muted=!nivel; this.respaldo.volume=nivel; }
  }
  poner(tema){
    this.volumenActual();
    if(tema===this.tema) return;
    if(this.tema==='intro' && !tema) this.precargar('calle');
    this.turno++;
    if(this.fuente) {this.fuente.onended=null;this.fuente.stop();this.fuente.disconnect();this.fuente=null;}
    if(this.respaldo) {this.respaldo.pause();this.respaldo=null;}
    this.tema=tema; this.fallo=this.ended=this.cargando=false;
    if(!tema) return;
    this.precargar(tema);
    this.estado();
    if(this.ganancia) this.iniciar();
  }
  iniciar(){
    const id=this.turno, tema=this.tema;
    this.cargando=true;
    this.precargar(tema).then(bytes=>{
      if(id!==this.turno) return;
      this.cola=this.cola.then(async()=>{
        if(id!==this.turno) return;
        if(!bytes) throw Error(tema);
        const c=sonidos.ctx;
        const buffer=await c.decodeAudioData(bytes.slice(0));
        if(id!==this.turno) return;
        const fuente=c.createBufferSource();
        fuente.buffer=buffer;
        fuente.loop=!['julio','final'].includes(tema);
        fuente.connect(this.ganancia);
        fuente.onended=()=>{if(id===this.turno)this.ended=true;};
        this.duracion=buffer.duration;
        this.inicio=c.currentTime;
        fuente.start(this.inicio);
        this.fuente=fuente; this.cargando=false;
        this.estado();
        if(tema==='intro') this.precargar('calle');
      }).catch(()=>{ if(id===this.turno) this.alternativa(); });
    });
  }
  alternativa(){
    if(!this.tema || this.respaldo) return;
    this.cargando=false;
    const a=this.respaldo=new Audio(this.ruta(this.tema));
    a.loop=!['julio','final'].includes(this.tema);
    a.onended=()=>{if(this.respaldo===a)this.ended=true;};
    this.volumenActual(); this.reintentar();
  }
  reintentar(){
    const a=this.respaldo;
    a.play().then(()=>{if(this.respaldo===a)this.bloqueado=this.fallo=false;})
      .catch(e=>{if(this.respaldo===a){this.bloqueado=e.name==='NotAllowedError';this.fallo=!this.bloqueado;}});
  }
}

// Un único reproductor, también al cambiar de mapa o cargar una partida.
export class Musica {
  constructor() {
    if(audioSafari) {
      audioSafari.actualizar=this.actualizar.bind(audioSafari);
      return audioSafari;
    }
    this.audio = new Audio();
    this.audio.volume = sonidos.musica/100;
    this.tema = null; this.atenuacion=1;
    // Autorizar durante el primer gesto, sin música audible en casa.
    const activar = () => {
      // Algunos móviles ignoran el volumen propio de HTMLAudioElement.
      if (!this.enrutado && window.location?.protocol === 'https:' && sonidos.iniciar()) {
        this.enrutado=true;
        try {
          const salida=sonidos.ctx.createGain();
          salida.gain.value=sonidos.musica/100;
          salida.connect(sonidos.ctx.destination);
          sonidos.ctx.createMediaElementSource(this.audio).connect(salida);
          this.ganancia=salida; this.audio.volume=1;
        } catch {}
      }
      if (!this.tema && !this.audio.src) this.audio.src = 'data:audio/wav;base64,UklGRsQAAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YaAAAACAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICA';
      const inicio = !this.tema && !this.activada && this.audio.src.startsWith('data:audio/wav');
      if (this.audio.paused && (inicio || (this.tema && !this.audio.ended))) this.tocar();
    };
    for (const e of ['pointerdown','keydown','touchend']) addEventListener(e, activar, true);
    document.addEventListener('visibilitychange', () => {
      if (document.hidden) this.audio.pause();
      else if (this.tema && !this.audio.ended) this.tocar();
    });
  }
  tocar() {
    this.audio.play().then(() => { this.activada = true; this.fallo = false; this.bloqueado=false; }).catch(e => {
      if (e.name !== 'AbortError') { this.bloqueado=e.name==='NotAllowedError'; this.fallo=true; }
    });
  }
  poner(tema) {
    const volumen = Math.min(1, sonidos.musica/100*this.atenuacion);
    if (this.audio.muted !== (sonidos.mudo || !volumen)) this.audio.muted = sonidos.mudo || !volumen;
    if (this.volumen !== volumen) {
      this.volumen = volumen;
      if (this.ganancia) this.ganancia.gain.setTargetAtTime(volumen, sonidos.ctx.currentTime, .02);
      else this.audio.volume = volumen;
    }
    if (tema === this.tema) return;
    this.audio.pause();
    this.tema = tema; this.bloqueado=false;
    this.fallo = false;
    if (!tema) return;
    this.audio.loop = !['final','julio'].includes(tema);
    this.audio.src = (window.__AUDIO__ ?? 'sonidos/') + tema + '.mp3' + (tema==='julio' && !window.__DATOS__ ? '?v=4' : '');
    this.tocar();
  }
  actualizar(g) {
    const {paso, mapa, flags} = g.estado;
    if (g.final) return this.poner(g.final.tema);
    if (g.titulo || paso === 's_inicio') return this.poner(null);
    if (g.explotando) return this.poner(null);
    if (g.recuerdo) return this.poner('recuerdo');
    if (g.dialogo.abierto && g.versionVista !== g.historia.version) return;
    if (paso === 's_alquimia' && !flags.derrumbado && ['instituto','laboratorio','baeza'].includes(mapa)) return this.poner('polvora');
    if (['s_paseo','s_pared'].includes(paso) && (mapa === 'baeza' || paso === 's_pared' && mapa === 'albacara' && !flags.salioAlbacara))
      return this.poner('mini');
    this.poner(({ baeza:'calle', albacara:'albacara', catedral:'catedral' })[mapa] ?? 'casa');
  }
}