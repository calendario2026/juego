import { sonidos } from '../systems/Sonidos.js';

// Tiempos en segundos desde el cierre del portal.
const carta = [
 [
  0,
  "FIN DEL CAPÍTULO 1 - LA LLAVE"
 ],
 [
  5,
  "Parecerá una tontería pero llevo haciéndote|esto desde hace más de un mes y..."
 ],
 [
  12,
  "espero que te haya gustado tanto como a mí|hacerlo, aunque no lo creas me entretienen|estas cosas."
 ],
 [
  19,
  "Sé que es corto pero tiene mucho trabajo, todos|los edificios han sido creados uno a uno"
 ],
 [
  26,
  "al igual que los personajes, los interiores,|los diálogos, las misiones y los easter eggs|repartidos por el mapa."
 ],
 [
  33,
  "Y nada... gracias por jugarlo :)."
 ],
 [
  40,
  "Yo creo que ha quedado chulo pero, como has|podido ver, el juego no ha acabado."
 ],
 [
  47,
  "Han aparecido Lucía y Moha, y te estarás|preguntando... ¿Que hacen esos dos juntos|si no se conocen de nada?"
 ],
 [
  55,
  "Bueno..."
 ],
 [
  59,
  "pues es por culpa de..."
 ]
];
const silencioFinal = carta.at(-1)[0]+2, arranqueBMW = 7.5;
const nivelCarta = t => 1-suave((t-carta.at(-2)[0])/(silencioFinal-carta.at(-2)[0]));

// Sintetizador de una sola voz PCM de 8 bits para pasos, puerta y motor.
function efectoBMW(nombre) {
  const hz=22050, dur={paso:.16,puerta:.32,contacto:1.24,motor:2}[nombre];
  const pcm=new Float32Array(Math.round(hz*dur));
  let fase=0, semilla=419, ruido=0;
  for(let i=0;i<pcm.length;i++) {
    const t=i/hz;
    if(i%5===0) { semilla=(semilla*16807)%2147483647; ruido=semilla/1073741824-1; }
    let v;
    if(nombre==='paso'||nombre==='puerta') {
      const puerta=nombre==='puerta';
      fase+=(puerta?75:132)*Math.exp(-5*t)/hz;
      v=(.26*ruido+.23*Math.sign(Math.sin(fase*6.283)))*Math.exp(-t*(puerta?17:34));
      if(t>.048) v+=ruido*(puerta?.39:.13)*Math.exp(-42*(t-.048));
    } else {
      const marcha=nombre==='motor', cambio=t>.86;
      const f=marcha ? (cambio?91+104*(t-.86):60+104*t)
        : t<.34?33+7*Math.sin(66*t):58+47*Math.exp(-4*(t-.34));
      fase+=f/hz;
      const carga=marcha ? .38*(1-.52*suave((t-1.42)/.55)) : t<.34?.48:1;
      v=carga*(.14*(fase%1<.37?1:-1)+.09*(2*((fase*2.013)%1)-1)+.12*Math.sin(fase*6.283)+.045*ruido);
    }
    pcm[i]=Math.round(127*v*suave(t/.006)*suave((dur-t)/.065))/127;
  }
  return pcm;
}
const golpesBMW = [...Array.from({length:8},(_,i)=>[1.86+i*.52,'paso']),[6.05,'puerta'],[6.26,'contacto']];
function sonarBMW(nombre) {
  if(sonidos.mudo || !sonidos.efectos || !sonidos.iniciar()) return;
  const c=sonidos.ctx, pcm=efectoBMW(nombre), b=c.createBuffer(1,pcm.length,22050);
  b.getChannelData(0).set(pcm);
  const fuente=c.createBufferSource();
  fuente.buffer=b; fuente.connect(sonidos.salida); fuente.start();
}

// Cada fila del glifo es una máscara de cinco píxeles. Solo se usa en la carta.
const letrasCarta={
 A:[14,17,17,31,17,17,17],B:[30,17,17,30,17,17,30],C:[14,17,16,16,16,17,14],
 D:[30,17,17,17,17,17,30],E:[31,16,16,30,16,16,31],F:[31,16,16,30,16,16,16],
 G:[14,17,16,23,17,17,14],H:[17,17,17,31,17,17,17],I:[14,4,4,4,4,4,14],
 J:[7,2,2,2,2,18,12],K:[17,18,20,24,20,18,17],L:[16,16,16,16,16,16,31],
 M:[17,27,21,21,17,17,17],N:[17,25,25,21,19,19,17],O:[14,17,17,17,17,17,14],
 P:[30,17,17,30,16,16,16],Q:[14,17,17,17,21,18,13],R:[30,17,17,30,20,18,17],
 S:[15,16,16,14,1,1,30],T:[31,4,4,4,4,4,4],U:[17,17,17,17,17,17,14],
 V:[17,17,17,17,17,10,4],W:[17,17,17,21,21,21,10],X:[17,17,10,4,10,17,17],
 Y:[17,17,10,4,4,4,4],Z:[31,1,2,4,8,16,31],
 a:[0,0,14,1,15,17,15],b:[16,16,30,17,17,17,30],c:[0,0,14,17,16,17,14],
 d:[1,1,15,17,17,17,15],e:[0,0,14,17,31,16,15],f:[6,8,8,30,8,8,8],
 g:[0,0,15,17,17,15,1,14],h:[16,16,30,17,17,17,17],i:[4,0,12,4,4,4,14],
 j:[2,0,6,2,2,2,18,12],k:[16,16,18,20,24,20,18],l:[12,4,4,4,4,4,14],
 m:[0,0,26,21,21,21,21],n:[0,0,30,17,17,17,17],o:[0,0,14,17,17,17,14],
 p:[0,0,30,17,17,30,16,16],q:[0,0,15,17,17,15,1,1],r:[0,0,22,25,16,16,16],
 s:[0,0,15,16,14,1,30],t:[8,8,30,8,8,8,6],u:[0,0,17,17,17,17,15],
 v:[0,0,17,17,17,10,4],w:[0,0,17,17,21,21,10],x:[0,0,17,10,4,10,17],
 y:[0,0,17,17,17,15,1,14],z:[0,0,31,2,4,8,31],
 '1':[4,12,4,4,4,4,14],'-':[0,0,0,14],'.':[0,0,0,0,0,0,4],',':[0,0,0,0,0,4,4,8],
 ':':[0,0,4,0,0,4],')':[8,4,2,2,2,4,8],'¿':[4,0,4,8,16,17,14],'?':[14,17,1,2,4,0,4],' ':[0]
};
const trazosCarta=new Map();
function rotuloCarta(c,linea,y,titulo){
  if(!trazosCarta.has(linea)){
    const trazos=[];
    let x=0;
    for(const letra of linea){
      const [base,acento]=letra.normalize('NFD');
      const filas=letrasCarta[base]??letrasCarta['?'];
      const ancho='ilI-)'.includes(base)?4:'.,:'.includes(base)?3:base===' '?4:6;
      const origen=x-Math.floor((6-ancho)/2);
      const fila=(bits,r)=>{
        for(let i=0;i<5;i++)if(bits&(16>>i))trazos.push([origen+i,r]);
      };
      filas.forEach((bits,r)=>{if(!(base==='i' && acento && r===0))fila(bits,r);});
      if(acento){
        const r=base===base.toUpperCase()?-2:-1;
        fila(acento==='\u0303'?10:2,r);fila(acento==='\u0303'?20:4,r+1);
      }
      x+=ancho;
    }
    trazosCarta.set(linea,{trazos,ancho:x-1});
  }
  const {trazos,ancho}=trazosCarta.get(linea);
  const px=Math.min(titulo?6:4,1060/ancho);
  const izq=600-ancho*px/2,arriba=Math.round(y-3.5*px);
  for(const [x,r] of trazos)c.fillRect(izq+x*px,arriba+r*px,px,px);
}

function dibujarCarta(c,t) {
  const alfa=suave((silencioFinal-t)/.55), salto=46;
  c.save();
  for(const [inicio,texto] of carta) {
    const edad=t-inicio;
    if(edad<0 || edad>17) continue;
    const titulo=inicio===0, y=538-35*edad;
    const filas=texto.split('|');
    c.save();
    c.fillStyle=titulo?'#ffda91':'#fff9ed';
    c.globalAlpha=alfa*suave(edad/.95)*suave((y-10)/115);
    filas.forEach((f,j)=>rotuloCarta(c,f,y+(j-(filas.length-1)/2)*salto,titulo));
    c.restore();
  }
  c.restore();
}

function dibujarBMW(c,imgs,t,s) {
  const {raul,m8,continuara}=imgs;
  if(s>=2) { c.drawImage(continuara,84,128,1032,344); return; }
  const dentro=t>=6.05, avance=acotar((t-1.6)/4.16);
  // Seguimiento lateral. El coche permanece aparcado hasta que corta al conductor.
  const viaje=965*(.34*s+.66*s*s/2)/2;
  const desplazamiento=avance<.85?avance/.925:1-(1-avance)**2/.2775;
  // El conductor entra por la puerta izquierda, al otro lado del BMW.
  if(!dentro) {
    const paso=Math.floor(avance*16)%4;
    const cuadro=t<1.46?[88,13,160,310]:[[68,690,200,310],[333,690,200,310],[604,690,200,310],[885,690,200,310]][avance===0||avance===1?0:[1,2,3,2][paso]];
    const alto=290, ancho=alto*cuadro[2]/310;
    const pies=474-4*Math.abs(Math.sin(avance*8*Math.PI));
    c.save(); c.globalAlpha=suave(t/1.1);
    c.drawImage(raul,...cuadro,600-ancho/2,pies-alto,ancho,alto);c.restore();
  }
  c.save();
  c.translate(250+1040*(1-desplazamiento)+viaje,239);
  c.scale(.38,.38);
  c.drawImage(m8,0,0);
  if(s>0) for(const [cx,cy] of [[437,571],[1581,571]]) {
    c.save();c.translate(cx,cy);c.beginPath();c.arc(0,0,133,0,Math.PI*2);c.clip();
    c.rotate(viaje/(.38*161));c.drawImage(m8,-cx,-cy);c.restore();
  }
  if(dentro) {
    c.save();
    c.beginPath();c.moveTo(785,169);c.lineTo(936,160);c.lineTo(1098,241);c.lineTo(1090,292);c.lineTo(820,285);c.clip();
    c.globalAlpha=.94; c.drawImage(raul,80,699,165,160,848,169,143,139);
    c.fillStyle='#09366349';c.fillRect(780,150,340,150);c.restore();
  }
  c.restore();

}

// Las cuatro hojas tienen distribuciones diferentes. Cada rectángulo se
// ancla a los pies, para que el cambio de silueta no desplace al personaje.
const hojas = {
  cap_sMohamed: [34,290,[160,416,674,938],164],
  cap_sLucia: [19,295,[247,506,755,1009],172],
  cap_mohamed: [34,290,[160],164],
  cap_lucia: [13,303,[247,506,755,1009],172]
};
// Studio Megaane: primer golpe a 8,307 s. Negras a 132 ppm.
const pulso = 60/132, golpe = 8.307;
const acotar = x => Math.max(0, Math.min(1,x));
function suave(t) { const x=acotar(t); return x*x*(3-2*x); }

export class Final {
  constructor(g) {
    this.g=g; this.tema=null; this.t=0;
    this.el=document.createElement('div');
    this.el.id='final';
    this.el.onclick=()=>this.avanzar();
    document.getElementById('marco').append(this.el);
  }
  abrir() {
    const g=this.g;
    g.musica.precargar?.('final');
    g.avisos.limpiar(); g.aviso.hidden=true; g.musica.poner(null);
    document.body.classList.add('portal');
    g.historia.poner('puerta_abierta');
    Object.assign(g.estado,{x:215,y:157,mirar:'up'});
    g.cargarMapa('casa_parque');
    const cam=g.cameras.main;
    cam.stopFollow();
    this.encuadre(162,138);
    for (const [k,[y,h,xs,w]] of Object.entries(hojas)) {
      const tx=g.textures.get(k);
      xs.forEach((x,i)=>{ if (!tx.has('paso'+i)) tx.add('paso'+i,0,x-w/2,y,w,h); });
    }
    this.actores=['cap_sMohamed','cap_sLucia'].map(k=>g.add.image(214,110,k,'paso0').setOrigin(.5,1).setDepth(150).setAlpha(0));
    this.fase='salir';
  }
  mover(p, vuelta=false) {
    this.actores.forEach((a,i)=>{
      const u=Math.max(0,Math.min(1,(p-.14*i)/.86)), v=vuelta?1-u:u;
      const x=214+(i?1:-1)*Math.max(0,(v-.23)/.77)*23;
      a.setPosition(x,110+Math.min(1,v*1.6)*26).setAlpha(Math.min(1,v*4));
      const paso=Math.floor(u*10)%4;
      if (!vuelta) a.setFrame('paso'+(u===1?0:paso));
      else {
        const tx=a.texture, name='vuelta'+paso;
        if (!tx.has(name)) {
          if (i) tx.add(name,0,[247,500,753,1007][paso]-86,935,172,307);
          else tx.add(name,0,hojas.cap_sMohamed[2][paso]-82,1014,164,295);
        }
        a.setFrame(name);
      }
      a.setScale((21+11*v)/a.height);
    });
  }
  frase(id,i) {
    const l=this.g.datos.dialogues[id][i];
    if (this.linea===l) return;
    this.linea=l;
    const caja=document.createElement('div'), nombre=document.createElement('b');
    caja.className='panel'; nombre.textContent=l.nombre ?? 'Marta';
    caja.append(nombre,document.createTextNode(l.texto));
    this.el.replaceChildren(caja);
  }
  avanzar() {
    if (this.fase==='hablar' && this.t>350) {
      this.t=0;
      if (this.linea===this.g.datos.dialogues.h_revelacion[0]) this.frase('h_revelacion',1);
      else {
        this.el.replaceChildren();
        this.fase='volver';
        // Iniciar en el próximo pulso, sea cual sea el tiempo de lectura.
        this.inicio=golpe+Math.ceil((this.segundos-golpe)/pulso)*pulso;
        this.negro=document.createElement('div');
        this.negro.className='fundido';
        this.el.append(this.negro);
      }
    } else if (this.fase==='creditos' && this.viaje>=6) {
      const g=this.g;
      this.el.remove(); document.body.classList.remove('portal');
      g.musica.atenuacion=1; g.final=null; g.cameras.main.setZoom(g.zoomMundo); g.refrescar();
      g.musica.actualizar(g);
    }
  }
  creditos() {
    const g=this.g;
    this.fase='creditos'; this.t=0;
    // Guardar justo ante la puerta para poder volver a interactuar con ella.
    g.historia.irA('s_fin'); g.guardar();
    g.musica.precargar?.('julio');
    this.el.className='creditos';
    this.cv=document.createElement('canvas');
    this.cv.setAttribute('role','img');
    this.cv.setAttribute('aria-label','FIN DEL CAPÍTULO 1 - LA LLAVE');
    this.el.replaceChildren(this.cv);
    this.imgs=Object.fromEntries(['raul','m8','continuara'].map(k=>[k,g.textures.get(k).getSourceImage()]));
    this.golpe=0; this.viaje=0;
    this.cierre(0);
  }
  cierre(dt) {
    const m=this.g.musica, t=this.t/1000, u=t-silencioFinal;
    if(document.hidden) { this.t-=dt; return; }
    if(u<0) {
      m.atenuacion=(1+.95*suave(t/1.5))*nivelCarta(t);
      m.poner(this.tema);
    } else {
      if(!this.silencio) {
        this.silencio=true; this.tema=null; m.atenuacion=0; m.poner(null);
      }
      while(this.golpe<golpesBMW.length && u>=golpesBMW[this.golpe][0]) sonarBMW(golpesBMW[this.golpe++][1]);
      if(u>=arranqueBMW && this.tema!=='julio') {
        this.tema='julio'; m.atenuacion=2.2; m.poner('julio');
        this.esperaJulio=0;
      }
      if(this.tema==='julio') {
        const actual=m.audio.currentTime;
        this.esperaJulio=actual>this.viaje?0:this.esperaJulio+dt;
        if(!this.respaldo && (m.fallo || m.audio.error || this.esperaJulio>5000)) {
          this.respaldo=true;
          m.poner(null);
        }
        this.viaje=this.respaldo?this.viaje+dt/1000:Math.max(this.viaje,actual);
        if(this.viaje>0 && !this.motor) { this.motor=true; sonarBMW('motor'); }
        if(this.viaje>=2 && !this.cartel) {
          this.cartel=true; this.cv.setAttribute('aria-label','Continuará');
        }
        if(this.viaje>=6 && !this.pie) {
          this.pie=document.createElement('footer');
          this.pie.textContent='Intro o toca para volver'; this.el.append(this.pie);
        }
      }
    }
    const cv=this.cv, aspecto=cv.clientWidth/Math.max(1,cv.clientHeight);
    const alto=1200/Math.max(1,aspecto);
    if(this.cartel && this.dibujado && this.aspecto===aspecto) return;
    this.aspecto=aspecto;
    if(cv.width!==1800 || cv.height!==Math.round(1.5*alto)) {
      cv.width=1800;cv.height=Math.round(1.5*alto);
    }
    const c=cv.getContext('2d');
    c.setTransform(1,0,0,1,0,0); c.fillStyle='#000'; c.fillRect(0,0,cv.width,cv.height);
    const escala=Math.min(cv.width/1200,cv.height/600);
    c.setTransform(escala,0,0,escala,cv.width/2-600*escala,cv.height/2-300*escala);
    if(u<0) dibujarCarta(c,t);
    else dibujarBMW(c,this.imgs,u,this.viaje);
    this.dibujado=this.cartel;
  }
  encuadre(alto, y) {
    this.altoVista=alto; this.centroY=y;
    const cam=this.g.cameras.main;
    cam.setZoom(cam.height/alto);
    cam.centerOn(214,y);
  }
  reloj(dt) {
    const m=this.g.musica, actual=m.audio.currentTime;
    this.parado=actual>this.ultimo ? 0 : this.parado+dt;
    this.ultimo=actual;
    // Si la pista termina durante una pausa de lectura, conservar el pulso.
    if (!this.sinAudio && (m.fallo || m.audio.error || m.audio.ended || this.parado>12000)) {
      this.sinAudio=true;
      this.tema=null;
      m.poner(null);
    }
    this.segundos=this.sinAudio ? this.segundos+dt/1000 : Math.max(this.segundos,actual);
    return this.segundos;
  }
  revelar(s) {
    if (!this.sombras) {
      this.sombras=this.actores;
      this.actores=this.sombras.map((a,i)=>{
        const nuevo=this.g.add.image(i?237:191,136,i?'cap_lucia':'cap_mohamed','paso0');
        return nuevo.setOrigin(.5,1).setDepth(151).setScale(32/nuevo.height).setAlpha(0);
      });
    }
    // El color empieza en el segundo 8 y alcanza plena intensidad con el golpe.
    const luz=suave((s-8)/(golpe-8));
    this.sombras.forEach((a,i)=>{
      a.setAlpha(1-luz);
      this.actores[i].setAlpha(luz);
    });
    this.encuadre(145-9*luz,134-2*luz);
    if (luz>=1) {
      this.sombras.forEach(a=>a.destroy());
      this.fase='hablar'; this.t=0;
      this.frase('h_revelacion',0);
    }
  }
  entrar() {
    const pulsos=(this.segundos-this.inicio)/pulso;
    if (pulsos<0) return;
    const g=this.g, m=g.prota.sprite;
    this.mover(acotar(pulsos/4),true);
    // Marta espera a que se despeje el centro y cruza el umbral tras Lucía.
    const paso=acotar((pulsos-2.5)/4.5);
    if (paso>0) {
      if (!this.camina) { this.camina=true; m.anims.play(g.prota.clave+'-up',true); }
      m.setPosition(215-paso,157-50*paso);
      m.setScale(g.ficha.escala*(1-.32*suave((paso-.58)/.42)));
      m.setAlpha(1-suave((paso-.80)/.20));
    }
    const avance=suave((pulsos-1)/7), cerca=suave((pulsos-5)/4);
    this.encuadre(136-65*avance-47*cerca,132-36*avance-6*cerca);
    this.negro.style.opacity=String(suave((pulsos-7)/2));
    if (pulsos>=9.5) this.creditos();
  }
  actualizar(dt, acciones) {
    this.t+=dt;
    const g=this.g;
    if (this.fase==='salir') {
      this.mover(acotar((this.t-700)/1700));
      if (this.t>=2400) {
        this.fase='sombras'; this.t=0; this.ultimo=0; this.parado=0; this.segundos=0;
        this.tema='final'; g.musica.poner(this.tema); this.frase('h_sombras',0);
      }
      return;
    }
    if (this.fase==='creditos') this.cierre(dt);
    else this.reloj(dt);
    if (acciones.some(a=>['a','b','menu'].includes(a))) this.avanzar();
    if (!g.final) return;
    const s=this.segundos;
    if (this.fase==='sombras') {
      this.frase('h_sombras',s<2.35?0:s<5.8?1:2);
      const acercar=suave((s-5.8)/2.2);
      this.encuadre(162-17*acercar,138-4*acercar);
      if (s>=8) { this.el.replaceChildren(); this.fase='revelar'; }
    }
    if (this.fase==='revelar') this.revelar(s);
    else if (this.fase==='volver') this.entrar();
  }
}
