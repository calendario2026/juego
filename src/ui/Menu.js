/** Menú de título y pausa para teclado, táctil y ratón. */
export class Menu {
  constructor() { this.el = document.getElementById('menu'); this.items = null; }
  get abierto() { return !!this.items; }
  abrir(titulo, nota, items, alCancelar) {
    this.items = items; this.alCancelar = alCancelar; this.sel = 0; this.el.hidden = false;
    this.el.querySelector('h1').textContent = titulo;
    this.el.querySelector('p').textContent = nota;
    this.el.classList.toggle('pausa', !!alCancelar);
    this.pintar();
  }
  seleccionar(k, desplazar=false) {
    this.sel=k;
    this.filas.forEach((f,i)=>f.classList.toggle('sel',k===i));
    if (desplazar) this.filas[k].scrollIntoView({block:'nearest'});
  }
  refrescar() {
    this.items.forEach((it,k)=>{
      if (!it.ajustar) return;
      this.filas[k].querySelector('input').value = it.valor();
      this.filas[k].querySelector('output').textContent = it.valor()+'%';
    });
  }
  pintar() {
    this.filas=this.items.map((it,k)=>{
      if (!it.ajustar) {
        const b=document.createElement('button'); b.textContent=it.texto;
        b.onclick=()=>{ this.sel=k; it.accion(); };
        return b;
      }
      const fila=document.createElement('label');
      fila.className='nivel';
      fila.innerHTML='<span></span><input type="range" min="0" max="100" step="5"><output></output>';
      fila.querySelector('span').textContent=it.texto;
      const barra=fila.querySelector('input');
      barra.onpointerdown=()=>this.seleccionar(k);
      barra.onfocus=()=>this.seleccionar(k);
      barra.oninput=()=>{it.ajustar(Number(barra.value)); this.refrescar();};
      return fila;
    });
    this.el.querySelector('.lista').replaceChildren(...this.filas);
    this.seleccionar(this.sel); this.refrescar();
  }
  accion(a) {
    if (!this.abierto) return;
    const it=this.items[this.sel];
    if (a==='up'||a==='down') this.seleccionar((this.sel+(a==='up'?-1:1)+this.items.length)%this.items.length,true);
    else if (it.ajustar && ['left','right','a'].includes(a)) {
      it.ajustar(it.valor()+(a==='left'?-5:5)); this.refrescar();
    } else if (a==='a') it.accion();
    else if ((a==='b'||a==='menu') && this.alCancelar) this.alCancelar();
  }
  cerrar() { this.items=null; this.el.hidden=true; }
}
