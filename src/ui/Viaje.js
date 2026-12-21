import { sonidos } from '../systems/Sonidos.js';
import { entrada } from '../systems/InputSystem.js';

// Gráficos originales del trayecto, en coordenadas de 960 × 480.
const tinta='#302538', crema='#fff2d6', oro='#ffc15d';
function cajaV(c,x,y,w,h,color){c.fillStyle=color;c.fillRect(Math.round(x),Math.round(y),Math.round(w),Math.round(h));}
function formaV(c,color,...v){
  c.fillStyle=color;c.beginPath();c.moveTo(v[0],v[1]);
  for(let i=2;i<v.length;i+=2)c.lineTo(v[i],v[i+1]);
  c.closePath();c.fill();
}
function discoV(c,x,y,r,color){c.fillStyle=color;c.beginPath();c.arc(x,y,r,0,Math.PI*2);c.fill();}
function letraV(c,s,x,y,n=20,color=crema){
  c.textAlign='center';c.textBaseline='middle';c.font='bold '+n+'px monospace';c.fillStyle=color;c.fillText(s,x,y);
}
function arteV(j,id){return j.g.textures.get(id).getSourceImage();}
function perfilTesla(c,j){c.drawImage(arteV(j,'tesla_lateral'),0,4,240,80);}
function cenitalV(c,j,x,y,a,id='tesla_techo'){
  c.save();c.translate(Math.round(x),Math.round(y));c.rotate(a);
  cajaV(c,-46,-15,94,40,'#38243065');
  c.drawImage(arteV(j,id),-50,-23,100,46);
  c.restore();
}
const limiteV=(v,min,max)=>Math.max(min,Math.min(max,v));
const largoV=600;
// Los cruces se acercan progresivamente. En cada uno queda al menos un carril libre.
const filasV=[
 [45,0],[84,'p'],[121,-1],[157,0,1],[191,'p'],[224,-1,1],
 [256,0,-1],[287,'p',1],[317,-1,1],[346,0,1],[374,'p',-1],
 [401,0,-1],[427,1,-1],[452,'p',1],[476,1,0],[499,1,-1],
 [521,0,-1],[542,'p',-1],[562,1,-1],[582,1,0]
];
function peligrosV(distancia,t){
  const lista=[];
  filasV.forEach(([z,a,b],i)=>{
    const d=z-distancia;
    if(d>105||d< -5)return;
    if(a==='p'){
      const fase=d*.093+i*1.6;
      lista.push({d,x:Math.sin(fase),tipo:'persona',i,fila:Math.cos(fase)>0?1:2});
    }else lista.push({d,x:a,tipo:i%2?'valla':'cono',i});
    if(b!==undefined)lista.push({d,x:b,tipo:i%3===0?'caja':i%3===1?'maceta':'barril',i});
  });
  return lista;
}
const estacionadosV=[[370,131],[610,131],[771,131],[218,322],[741,322],[165,131]];
// Separación de rectángulos sobre los dos ejes de cada coche.
function tocaV(p,x,y,w=100,h=46){
  const dx=x-p.x,dy=y-p.y,cs=Math.cos(p.a),sn=Math.sin(p.a),u=Math.abs(cs),v=Math.abs(sn);
  return Math.abs(dx)<w/2+50*u+23*v && Math.abs(dy)<h/2+50*v+23*u &&
    Math.abs(dx*cs+dy*sn)<50+w*u/2+h*v/2 && Math.abs(dy*cs-dx*sn)<23+w*v/2+h*u/2;
}
function maniobraV(p,giro,pedal,dt){
  const meta=pedal*94;
  p.v+=limiteV(meta-p.v,-dt*420,dt*420);
  // El eje trasero guía el giro. El morro puede oscilar al recular.
  const ds=p.v*dt, da=ds*giro/52, brazo=31;
  p.x+=brazo*(Math.cos(p.a)-Math.cos(p.a+da))-Math.cos(p.a+da/2)*ds;
  p.y+=brazo*(Math.sin(p.a)-Math.sin(p.a+da))-Math.sin(p.a+da/2)*ds;
  p.a+=da;
  p.a=Math.atan2(Math.sin(p.a),Math.cos(p.a));
  const ux=50*Math.abs(Math.cos(p.a))+23*Math.abs(Math.sin(p.a)),uy=23*Math.abs(Math.cos(p.a))+50*Math.abs(Math.sin(p.a));
  if(p.y-uy<98||p.y+uy>414||p.x-ux<61||p.x+ux>899||estacionadosV.some(([x,y])=>tocaV(p,x,y)))return 'choque';
  const dentro=Math.abs(p.x-490)+ux<=61 && Math.abs(p.y-131)+uy<=31;
  if(dentro && Math.abs(p.a)<.12 && Math.abs(p.v)<.1)return 'aparcado';
  return dentro?'alinear':'mover';
}

function fachadaV(c,j,n,x,y,w,h){
  if(n<4)c.drawImage(arteV(j,'tienda'+n),x,y,w,h);
  else c.drawImage(arteV(j,'fachadas'),80*(n-4),0,80,150,x,y,w,h);
}
function calleV(c,j){
  const avance=limiteV(j.dist/largoV,0,1);
  // El acceso queda en el punto de fuga, enmarcado por dos hileras de fachadas.
  cajaV(c,0,0,960,180,'#96d4eb');
  for(let i=0;i<6;i++){
    const x=i*157-j.lado*7,y=17+(i%3)*16;
    cajaV(c,x,y,97,9,'#e1f4ef');cajaV(c,x+18,y-9,43,9,'#fff9e6');
  }
  for(const signo of [-1,1]){
    for(let i=0;i<5;i++){
      const x=480+signo*(159+i*78)-j.lado*12;
      fachadaV(c,j,(i*3+signo+2)%7,x-46,45-i*6,92,124+i*6);
    }
  }
  const fondo=arteV(j,'albacara_ruta');
  const k=.362+.122*avance*avance;
  c.save();c.translate(480-j.lado*17,156);c.scale(k,k);c.transform(1,-.128,0,1,0,0);c.translate(-555,-745);
  // Copas del jardín por detrás del muro de la terraza.
  for(const [x,y,t] of [[325,389,165],[442,333,178],[536,370,142],[628,326,195],[730,375,181],[830,366,162]])c.drawImage(arteV(j,'olivo'),x,y,t,t);
  c.beginPath();
  const borde=[[248,790],[250,540],[275,481],[290,348],[357,348],[357,410],[508,410],[508,444],[756,444],[756,411],[1042,411],[1067,475],[1067,840],[750,806]];
  for(const [x,y] of borde)c.lineTo(x,y);
  c.closePath();c.clip();c.drawImage(fondo,0,0);c.restore();
  for(const lado of [-1,1]){
    const x=480-j.lado*17+(lado<0?-300:510)*k;
    c.drawImage(arteV(j,'cipres'),x-19,61,38,109);
    c.drawImage(arteV(j,'naranjo'),x-32,100,58,72);
  }
  const escala=d=>1780/(d+8);
  const xy=(d,x)=>[480+(x-j.lado)*escala(d),142+escala(d)*.92];
  cajaV(c,0,166,960,220,'#d7bc91');
  const tramo=(a,b,l,r,color)=>formaV(c,color,...xy(a,l),...xy(a,r),...xy(b,r),...xy(b,l));
  tramo(120,-3,-1.62,1.62,'#887563');
  for(let i=60;i>=-1;i--){
    const d=i*.94-j.dist%.94;
    const fila=i+Math.floor(j.dist/.94);
    const offset=(fila%2)*.2;
    for(let k=0;k<9;k++){
      const x=-1.8+offset+k*.4;
      tramo(d,d+.84,x,x+.38,['#b7a08a','#c3ae99','#ae9986','#cbb59b'][(k*7+fila*5+(k*13+fila*17)%7+80)%4]);
    }
    for(const signo of [-1,1]){
      tramo(d,d+.93,signo*1.6,signo*2.25,'#d3b78f');
      tramo(d,d+.86,signo*1.6,signo*1.72,'#fae3ba');
      if(fila%5<2)tramo(d,d+.95,signo*.5,signo*.523,'#f9e3b2');
    }
  }
  for(let i=5;i>=0;i--){
    const d=i*6-j.dist%6;
    if(d< -2 || d>Math.min(25,largoV-j.dist))continue;
    for(const signo of [-1,1]){
      const n=i+Math.floor(j.dist/6)+(signo+1)*5;
      const [x,y]=xy(d,signo*3.6),k=escala(d)/100;
      if(x< -420||x>1380)continue;
      c.save();c.translate(x,y);c.scale(k,k);
      const h=184+12*(n%4);
      c.globalAlpha=limiteV((25-d)/4,0,1);
      if(n%6!==3)fachadaV(c,j,(n*3+Math.floor(n/7))%7,-72,-h,144,h);
      const id=['farola','banco','naranjo','cipres','olivo','farola','naranjo'][n%7];
      const obj=arteV(j,id),alto={farola:98,banco:36,naranjo:90,cipres:119,olivo:79}[id],an=alto*obj.width/obj.height;
      cajaV(c,-signo*131-an*.4,5,an*.8,6,'#53362c55');
      c.drawImage(obj,-signo*131-an/2,9-alto,an,alto);
      c.restore();
    }
  }
  for(const o of j.obst.slice().reverse()){
    const [x,y]=xy(o.d,o.x),k=escala(o.d)/100;
    c.save();c.translate(x,y);c.scale(k,k);
    cajaV(c,-24,-4,48,6,'#49302f69');
    if(o.tipo==='persona'){
      const img=j.g.textures.get('npc_0'+(1+o.i%8)).getSourceImage();
      const f=1+Math.floor(j.t*7)%3;
      c.drawImage(img,48*f,o.fila*64,48,64,-39,-105,78,105);
    }else if(o.tipo==='valla'){
      for(const a of [-23,17])cajaV(c,a,-47,7,47,'#644336');
      cajaV(c,-34,-43,68,24,'#fff4d7');
      for(let a=-32;a<25;a+=21)formaV(c,'#c34731',a,-20,a+10,-20,a+19,-42,a+9,-42);
    }else if(o.tipo==='caja'){
      cajaV(c,-24,-48,48,48,'#603629');cajaV(c,-21,-45,42,42,'#ce8640');
      for(let x=-16;x<21;x+=10)cajaV(c,x,-43,3,40,'#914321');
      for(const y of [-44,-9])cajaV(c,-22,y,44,6,'#ffd181');
      formaV(c,'#fbb05c',-21,-9,-14,-9,21,-36,13,-36);
    }else if(o.tipo==='maceta'){
      formaV(c,'#883d27',-24,-36,24,-36,17,0,-17,0);
      cajaV(c,-18,-32,27,26,'#d6753d');cajaV(c,-26,-38,52,9,'#ffb35a');
      for(let i=0;i<7;i++){
        const x=i*7-21,y=-43-(i*7)%13;
        discoV(c,x,y,10,'#356038');discoV(c,x,y-5,6,i%2?'#f5546e':'#ffce4d');
      }
    }else if(o.tipo==='barril'){
      cajaV(c,-19,-53,38,53,'#863d2a');cajaV(c,-15,-52,25,49,'#c26838');
      for(const a of [-47,-16])cajaV(c,-20,a,40,7,tinta);
    }else{
      formaV(c,'#eb5826',-20,-4,-4,-45,4,-45,20,-4);
      cajaV(c,-11,-28,22,9,'#fffae8');cajaV(c,-24,-7,48,7,'#87342c');
    }
    c.restore();
  }
}
function cabinaV(c,j){
  for(const lado of [-1,1]){
    c.save();if(lado>0){c.translate(960,0);c.scale(-1,1);}
    for(let i=0;i<20;i++){
      const w=46+i*4;
      cajaV(c,0,i*16,w,16,'#111122');cajaV(c,w-22,i*16,13,16,'#30304a');cajaV(c,w-8,i*16,4,16,'#555878');
    }
    c.restore();
  }
  const dash=arteV(j,'tesla_cabina');
  c.drawImage(dash,0,208,960,294);
  if(j.giro){
    c.save();c.translate(240,390);c.beginPath();c.arc(0,0,100,0,Math.PI*2);c.clip();
    c.rotate(.39*j.giro);c.drawImage(dash,-240,-182,960,294);c.restore();
  }
  cajaV(c,408,296,402,165,'#17243b');
  cajaV(c,412,300,146,157,'#f8eaca');
  letraV(c,Math.round(j.vel*3.6),486,350,48,'#292236');letraV(c,'km/h',486,390,20,'#514358');
  letraV(c,'D',486,429,22,'#15755d');
  cajaV(c,562,300,244,116,'#96b990');
  for(let k=0;k<6;k++)for(let l=0;l<3;l++){
    cajaV(c,562+k*42,300+l*41,35,34,'#c7bf99');
    cajaV(c,568+k*42,305+l*41,20,16,'#b3a688');
  }
  cajaV(c,562,332,244,12,'#fff2d6');cajaV(c,630,300,12,116,'#fff2d6');
  cajaV(c,632,334,8,66,'#3069b0');cajaV(c,632,334,112,8,'#3069b0');
  cajaV(c,736,328,18,18,'#8e2939');cajaV(c,740,332,10,10,'#ff7461');
  for(let i=0;i<6;i++)cajaV(c,634-i*3,367+i*4,4+6*i,4,'#173569');
  letraV(c,Math.max(0,Math.ceil(largoV-j.dist))+' m',684,437,23);
  cajaV(c,54,10,270,42,'#1c1425');cajaV(c,58,14,262,34,'#423047');
  letraV(c,'ALBACARA · '+Math.floor(100*j.dist/largoV)+' %',189,31,20);
  cajaV(c,56,52,266,6,'#615565');cajaV(c,56,52,266*j.dist/largoV,6,oro);
}
function plazaV(c,j){
  c.drawImage(arteV(j,'patio_coches'),0,0,960,480);
  for(const x of [307,429,551,671])for(let y=102;y<161;y+=16)cajaV(c,x,y,3,10,'#fff8dfab');
  // Señal de aparcamiento en el bordillo, dejando el suelo despejado.
  cajaV(c,471,60,38,33,'#fff8dd');cajaV(c,474,63,32,27,'#1d4e95');
  letraV(c,'P',490,77,24);
  for(const [i,[x,y]] of estacionadosV.entries())cenitalV(c,j,x,y,0,'aparcado'+(i+1));
  const p=j.p;
  cenitalV(c,j,p.x,p.y,p.a);
  cajaV(c,295,8,370,38,'#292236ef');letraV(c,'Aparca mirando a la izquierda',480,27,20);
  cajaV(c,304,401,352,72,'#292236ef');
  letraV(c,j.avisoParking==='alinear'?'Endereza y suelta':'Aparca bajo la señal P',480,418,19);
  letraV(c,(p.v<-.1?'R  ·  Marcha atrás':p.v>.1?'D  ·  Adelante':'P  ·  Detenido')+'   '+Math.round(p.a*180/Math.PI)+'°',480,452,19,oro);
}
// El plano de la calle conserva la escala y las posiciones del mapa.
function subidaV(c,j){
  const t=j.t;
  c.save();c.scale(5,5);c.translate(-1472,-772);
  c.drawImage(arteV(j,'baeza_mapa'),0,0);
  c.drawImage(arteV(j,'tesla_lateral'),1570,827,76,25);
  for(const [id,retardo,puerta] of [['protagonista',0,1597],['fam_miriam',.6,1620],['fam_claudia',1.2,1613]]){
    const u=t*1.22-retardo,fin=.86+(puerta-1547)/42;
    if(u<0 || u>fin+.18)continue;
    const x=1547+limiteV((u-.86)*42,0,puerta-1547),y=813+Math.min(1,u/.86)*43;
    const f=u<fin?Math.floor(u*8)%4:0;
    c.drawImage(arteV(j,id),48*f,u<.86?0:128,48,64,Math.round(x)-12,Math.round(y)-31,24,32);
  }
  c.restore();
  c.save();c.globalAlpha=limiteV(Math.max(1-t/.32,(t-3.32)/.42),0,1);
  cajaV(c,0,0,960,480,'#000');c.restore();
}
function despedidaV(c,j){
  const t=j.t;
  if(t<.42)plazaV(c,j);
  else{
    c.drawImage(arteV(j,'albacara_ruta'),108,438,1104,552,0,0,960,480);
    // Las dos salen por el lado de la acera, detrás del coche.
    for(const [id,demora,x0,x1] of [['fam_miriam',.94,487,425],['fam_claudia',1.32,531,495]]){
      const u=t-demora;
      if(u<0)continue;
      const progreso=limiteV(u/1.26,0,1);
      const x=x0+(x1-x0)*progreso;
      const y=390-115*progreso;
      const paso=Math.floor(u*8)%4;
      const fila=progreso<1?3:0;
      c.drawImage(arteV(j,id),fila?48*paso:0,fila*64,48,64,Math.round(x)-44,Math.round(y)-115,88,117);
    }
    c.drawImage(arteV(j,'tesla_lateral'),270,304,378,126);
    if(t>=2.76){
      cajaV(c,171,18,618,104,'#532f47');cajaV(c,175,22,610,96,'#e8b98a');cajaV(c,178,25,604,90,'#fff8ea');
      letraV(c,'Claudia y Miriam',480,51,23,'#922f50');
      letraV(c,'¡Gracias Marta te queremooos!',480,86,30,'#39243a');
    }
  }
  c.save();c.globalAlpha=limiteV(Math.max(1-Math.abs(t-.42)/.42,(t-5.93)/.63),0,1);
  cajaV(c,0,0,960,480,'#000');c.restore();
}
export class Viaje {
  constructor(g){
    this.g=g;
    this.el=document.createElement('div');this.el.id='viaje';
    this.el.innerHTML='<canvas width="960" height="480"></canvas><div class="pedales"></div><div class="mensaje"></div>';
    document.body.append(this.el);document.body.classList.add('enCoche');
    this.c=this.el.querySelector('canvas').getContext('2d');this.c.imageSmoothingEnabled=false;
    this.box=this.el.querySelector('.mensaje');
    this.pad=this.el.querySelector('.pedales');
    this.dedos=new Map();this.limpiar=()=>{this.toque=null;this.dedos.clear();this.pad.querySelectorAll('button').forEach(b=>b.classList.remove('pisado'));};
    addEventListener('soltar-controles',this.limpiar);
    for(const [a,txt] of [['left','◀'],['right','▶'],['down','Atrás'],['up','Avanza']]){
      const b=document.createElement('button');b.textContent=txt;b.dataset.tecla=a;this.pad.append(b);
      b.onpointerdown=e=>{e.preventDefault();try{b.setPointerCapture(e.pointerId);}catch{}if(this.fase==='ruta')this.toque=a;this.dedos.set(e.pointerId,a);b.classList.add('pisado');};
      b.onpointerup=b.onpointercancel=b.onlostpointercapture=e=>{this.dedos.delete(e.pointerId);b.classList.remove('pisado');};
    }
    entrada.soltar();this.pad.hidden=this.box.hidden=true;
    this.fase='subir';this.t=0;this.espera=0;
  }
  prepararPlaza(){
    this.p={x:248,y:231,a:0,v:0};
    this.avisoParking=null;this.fase='plaza';
  }
  iniciar(){
    entrada.soltar();this.dist=0;this.lado=0;this.vel=21;this.toque=null;this.giro=0;this.t=0;
    this.avisoParking=null;this.fase='salida';this.obst=peligrosV(0,0);
    this.panel('','',['Empezar']);
    sonidos.sonar('nueva');
  }
  panel(titulo,detalle,opciones){
    this.limpiar();this.pad.hidden=true;this.box.hidden=false;this.box.className='mensaje'+(this.fase==='salida'?' inicio':'');this.box.replaceChildren();
    this.sel=0;this.espera=.32;
    for(const [tag,txt] of [['h2',titulo],['p',detalle]]){
      if(!txt)continue;
      const e=document.createElement(tag);e.textContent=txt;this.box.append(e);
    }
    this.botones=opciones.map((txt,i)=>{
      const b=document.createElement('button');b.textContent=txt;b.className=i?'':'sel';
      b.onclick=()=>{if(this.espera<=0)this.elegir(i);};this.box.append(b);return b;
    });
  }
  elegir(i){
    if(i===1)return this.terminar(false);
    if(this.fase==='fallo'){
      if(this.falloEn==='parking')this.prepararPlaza();
      else this.iniciar();
    }
    this.fase=this.fase==='plaza'?'parking':'ruta';
    this.box.hidden=true;this.pad.hidden=false;
    const bs=this.pad.querySelectorAll('button');
    bs[2].hidden=bs[3].hidden=this.fase==='ruta';
    this.pad.className=this.fase==='ruta'?'pedales ruta':'pedales';
    entrada.soltar();sonidos.sonar('click');
  }
  fallo(){
    const f=this.g.estado.familia;
    f.fallos++;this.g.guardar();sonidos.sonar('error');
    const motivo=this.fase==='parking'?'Has rozado un coche o el bordillo.':'Has chocado en el trayecto.';
    this.falloEn=this.fase;this.fase='fallo';
    this.panel('Misión fallida',motivo+'  ·  Fallos: '+f.fallos,['Reintentar','Abandonar misión']);
  }
  terminar(ok){
    const g=this.g,f=g.estado.familia;
    removeEventListener('soltar-controles',this.limpiar);entrada.soltar();
    this.el.remove();document.body.classList.remove('enCoche');g.viaje=null;
    f.etapa=ok?'vuelta':'pendiente';
    Object.assign(g.estado,ok?{x:1544,y:830,mirar:'down'}:{x:300,y:129,mirar:'up'});
    g.cargarMapa(ok?'baeza':'casa_marta');g.guardar();
    g.cameras.main.fadeIn(520,0,0,0);
    if(ok)g.avisos.banner('completada','Un paseo al Albacara · Entra en casa y habla con Pilar.');
    else g.dialogo.abrir('fam_despues');
    g.musica.actualizar(g);
  }
  actualizar(dt,acciones){
    const s=dt/1000;this.espera-=s;
    if(this.fase==='subir'){
      this.t+=s;subidaV(this.c,this);
      if(this.t>=3.75)this.iniciar();
      return;
    }
    if(this.fase==='despedida'){
      this.t+=s;
      despedidaV(this.c,this);
      if(this.t>6.8)this.terminar(true);
      return;
    }
    if(!this.box.hidden){
      if(this.espera<=0)for(const a of acciones){
        if(['left','right','up','down'].includes(a)){
          this.sel=(this.sel+1)%this.botones.length;this.botones.forEach((b,i)=>b.className=i===this.sel?'sel':'');
        }else if(a==='a'){this.elegir(this.sel);return;}
        else if(a==='b'||a==='menu'){this.terminar(false);return;}
      }
      if(this.fase==='salida'){
        const c=this.c;c.fillStyle='#251f32';c.fillRect(0,0,960,480);
        c.save();c.translate(300,22);c.scale(1.5,1.5);perfilTesla(c,this);c.restore();
      }else if(this.fase==='plaza')plazaV(this.c,this);
      return;
    }
    const tecla=a=>entrada.pila.some(k=>k.d===a)||[...this.dedos.values()].includes(a);
    const giro=Number(tecla('right'))-Number(tecla('left'));
    this.t+=s;
    if(this.fase==='ruta'){
      // Un toque corto mueve una fracción del ancho. Al soltar se mantiene la posición.
      const pulso=this.toque || acciones.find(a=>a==='left'||a==='right');
      this.toque=null;
      this.giro=giro || (pulso==='left'?-1:pulso==='right'?1:0);
      this.vel=21+10*this.dist/largoV;
      this.dist+=s*this.vel;
      const paso=giro?s:Math.max(s,.035);
      this.lado=limiteV(this.lado+this.giro*4.25*paso,-1.23,1.23);
      this.obst=peligrosV(this.dist,this.t);
      calleV(this.c,this);cabinaV(this.c,this);
      if(this.obst.some(o=>Math.abs(o.d)<1.9 && Math.abs(o.x-this.lado)<(o.tipo==='persona'?.46:o.tipo==='valla'?.6:.5)))return this.fallo();
      if(this.dist>=largoV){
        this.prepararPlaza();
        this.panel('Aparca junto al Albacara','Entra marcha atrás. Gira a la derecha al retroceder y después a la izquierda para enderezar. Suelta los pedales para parar.',['Aparcar']);
      }
    }else{
      const pedal=Number(tecla('up'))-Number(tecla('down'));
      this.avisoParking=maniobraV(this.p,giro,pedal,s);
      plazaV(this.c,this);
      if(this.avisoParking==='choque')return this.fallo();
      if(this.avisoParking==='aparcado'){
        this.fase='despedida';this.t=0;this.pad.hidden=true;this.limpiar();
        sonidos.sonar('completada');
      }
    }
  }
}

// Estado independiente de los pasos de la historia principal.
export function datosFamilia(g){
  const personajes={pedro:['Pedro','#705137',.5],pilar:['Pilar','#784063',.5],claudia:['Claudia','#286252',.5],miriam:['Miriam','#8c3352',.5]};
  for(const [id,[nombre,color,escala]] of Object.entries(personajes)){
    const sprite='fam_'+id;
    g.characters[sprite]={nombre,color,escala,sprite,fotograma:[48,64]};
  }
  const pregunta={quien:'fam_miriam',texto:'¿Nos acercas en coche?',opciones:[
    {texto:'¡Vamos!',ir:'fam_si'},{texto:'Más tarde',ir:'fam_despues'}]};
  Object.assign(g.dialogues,{
    fam_pedro:[{quien:'fam_pedro',texto:'Que buena siesta me he echao... voy que tengo que hacer una cosilla en la nave.'}],
    fam_pedir:[{quien:'fam_claudia',texto:'Marta, Miriam y yo hemos quedado cerca del Albacara.'},pregunta],
    fam_si:[{quien:'protagonista',texto:'Venga, subid. ¡Y poneos el cinturón!',evento:'familia:viaje'}],
    fam_despues:[{quien:'protagonista',texto:'Más tarde os llevo, tengo que hacer una cosa',evento:'familia:luego'}],
    fam_padres:[{quien:'protagonista',texto:'Papá ha salido a la nave.'}],
    fam_pilar_fin:[{quien:'fam_pilar',texto:'Déjame las llaves aquí, que luego las necesito.'}]
  });
}
export function respuestaPilar(n){
  return [
    {quien:'fam_pilar',texto:'Marta, ¿ya has llevado a tus hermanas?'},
    {quien:'protagonista',texto:'Sí, mamá. Las he dejado junto al Albacara.'},
    {quien:'fam_pilar',texto:'¿Y qué tal has llevado el coche?'},
    {quien:'protagonista',texto:'Pues yo creo que lo he rozado...'},
    {quien:'fam_pilar',texto:'¿Qué? ¿Lo has rozado? ¿Cuántas veces?'},
    {quien:'protagonista',texto:n===0?'¡Ninguna, mamá! Era broma.':n===1?'Una vez…':n+' veces…'},
    {quien:'fam_pilar',texto:n===0?'¡Así me gusta! Pues la próxima vez conduces tú también.':
      n<5?'Anda, dame las llaves, que voy a echarle un vistazo.':'Madre mía, Marta. La próxima vez os llevo yo.',evento:'familia:hablado'}
  ];
}
function ponerPariente(g,id,x,y,dialogo){
  const ficha=g.datos.characters['fam_'+id];
  const def={id:'fam_'+id,personaje:ficha.sprite,dialogo};
  const obj=g.add.sprite(x,y,ficha.sprite,0).setOrigin(.5,31/32).setScale(ficha.escala).setDepth(y);
  g.npcs.push({def,ficha,x,y,sprite:obj,caja:{x:x-4,y:y-5,w:8,h:5},update(){},pintar(){}});
  return obj;
}
export function colocarFamilia(g,id){
  const f=g.estado.familia;
  if(!f || f.etapa==='vacia')return;
  if(id==='baeza'){
    g.add.image(1608,852,'tesla_lateral').setOrigin(.5,1).setScale(.53).setDepth(852);
    g.col.add({x:1573,y:841,w:70,h:10});
  }
  if(id==='casa_marta'){
    if(f.etapa==='pendiente'){
      ponerPariente(g,'pedro',280,76,'fam_pedro');
      ponerPariente(g,'claudia',304,111,'fam_pedir');
      ponerPariente(g,'miriam',324,111,'fam_pedir');
    }
    if(['vuelta','hablado'].includes(f.etapa)){
      g.datos.dialogues.fam_pilar=respuestaPilar(f.fallos);
      ponerPariente(g,'pilar',280,76,f.etapa==='hablado'?'fam_pilar_fin':'fam_pilar');
    }
  }
}
export function eventoFamilia(g,v){
  const f=g.estado.familia;
  if(v==='viaje'){
    f.etapa='pendiente'; g.guardar(); g.empezarViaje=true;
  }else if(v==='luego'){
    f.etapa='pendiente'; g.guardar();g.refrescar();
  }else if(v==='hablado'){
    f.etapa='hablado';g.guardar();g.refrescar();
  }
}
