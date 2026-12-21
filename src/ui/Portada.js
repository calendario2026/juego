import { SaveSystem } from '../systems/SaveSystem.js';

// El mapa y las dos marcas se dibujan una sola vez. Las animaciones
// posteriores solo cambian la opacidad o la posición de cada capa.
const INICIO_TITULO = 2.95;
export class Portada {
  constructor(g) {
    this.g=g;
    this.el=document.getElementById('portada');
    this.aviso=document.getElementById('activarIntro');
    this.negro=document.getElementById('cortina');
    this.marca=this.dibujar('adricece','intro_adricece',256);
    this.dibujar('marcaJuego','intro_portada',window.matchMedia?.('(pointer: coarse)').matches ? 0 : 560);
    this.mapa=this.dibujar('mapaInicio','baeza_mapa',1672);
    this.grupo=document.getElementById('paisaje');
  }
  dibujar(id,nombre,ancho) {
    const imagen=this.g.textures.get(nombre).getSourceImage();
    const cv=document.getElementById(id);
    ancho ||= imagen.width;
    cv.width=ancho; cv.height=Math.round(ancho*imagen.height/imagen.width);
    const ctx=cv.getContext('2d');
    ctx.imageSmoothingQuality='high';
    ctx.drawImage(imagen,0,0,cv.width,cv.height);
    return cv;
  }
  abrir() {
    const g=this.g;
    g.titulo=true; g.avisos.limpiar(); g.menu.cerrar(); g.musica.poner(null);
    this.el.hidden=false; this.aviso.hidden=!g.musica.bloqueado; this.negro.hidden=true;
    document.body.classList.add('presentacion');
    this.grupo.style.opacity='0'; this.marca.style.opacity='1';
    this.el.className=''; this.t=0; this.fase='marca';
  }
  opciones() {
    const g=this.g, partida=SaveSystem.cargar(), items=[];
    if (partida && g.datos.maps[partida.mapa]) items.push({texto:'Continuar',accion:()=>this.elegir(true)});
    items.push({texto:'Nueva partida',accion:()=>this.elegir(false)});
    items.push({texto:'Ajustes',accion:()=>this.ajustes()});
    this.fase='menu'; this.el.className='visible';
    g.menu.el.classList.add('principal');
    g.menu.abrir('Marta Cruz Adventures','',items);
  }
  ajustes() {
    if (this.fase!=='menu') return;
    this.fase='ajustes'; this.el.className='ajustes';
    const volver=()=>{ this.opciones(); this.g.menu.seleccionar(this.g.menu.items.length-1); };
    this.g.menu.el.classList.remove('principal');
    this.g.menu.abrir('Ajustes','',[...this.g.niveles(),{texto:'Volver',accion:volver}],volver);
  }
  elegir(continuar) {
    if (this.fase!=='menu') return;
    this.continuar=continuar; this.fase='salida'; this.t=0;
    this.negro.hidden=false; this.negro.style.opacity='0';
  }
  cargar() {
    const g=this.g;
    g.musica.poner(null); g.musica.atenuacion=1;
    g.menu.el.classList.remove('principal'); g.menu.cerrar();
    this.el.hidden=true; g.titulo=false;
    if (this.continuar && g.continuar()) return;
    g.nuevoEstado(); g.cargarMapa(g.estado.mapa); g.dialogo.abrir('h_intro');
  }
  actualizar(dt, acciones) {
    const g=this.g, m=g.musica;
    this.t+=dt;
    const curva=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x);};
    if (this.fase==='marca') {
      this.aviso.hidden=!m.bloqueado;
      if (this.t>=1700) {
        this.fase='mapa'; this.t=0; this.sinAudio=false;
        m.poner('intro');
      }
    } else if (this.fase==='mapa') {
      // Si el navegador bloquea el arranque, el primer gesto reintenta
      // play() en Musica. No adelantar la portada durante esa espera.
      const bloqueado=m.bloqueado && m.audio.paused;
      this.aviso.hidden=!bloqueado;
      if (bloqueado) { this.t=0; return; }
      if(m.cargando && this.t<30000) return;
      if (!this.sinAudio && (m.audio.error || (m.fallo && !m.bloqueado) || (this.t>12000 && !m.audio.currentTime))) {
        this.sinAudio=true; this.t=m.audio.currentTime*1000; m.poner(null);
      }
      const s=this.sinAudio?this.t/1000:m.audio.currentTime;
      this.marca.style.opacity=String(1-curva(s/.58));
      this.grupo.style.opacity=String(curva(s/INICIO_TITULO));
      if (s>=INICIO_TITULO) this.opciones();
    } else if (this.fase==='menu'||this.fase==='ajustes') {
      for (const a of acciones) {
        const antes=this.fase;
        if (a==='sonido') g.silenciarPortada();
        else g.menu.accion(a);
        if (antes!==this.fase) break;
      }
      if (!this.sinAudio) m.poner('intro');
    } else if (this.fase==='salida') {
      const mezcla=curva(this.t/850);
      this.negro.style.opacity=String(mezcla);
      m.atenuacion=1-mezcla; m.poner(m.tema);
      if (this.t>=950) {
        this.cargar(); this.t=0; this.fase='entrada';
      }
    } else if (this.fase==='entrada') {
      this.negro.style.opacity=String(1-curva(this.t/680));
      if (this.t>=680) {
        this.negro.hidden=true; this.fase=null;
        document.body.classList.remove('presentacion');
      }
    }
  }
}
