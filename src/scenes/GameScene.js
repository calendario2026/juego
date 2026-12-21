import { Viaje, colocarFamilia, eventoFamilia } from '../ui/Viaje.js';
import { Portada } from '../ui/Portada.js';
import { Musica } from '../systems/Musica.js';
import { Final } from '../ui/Final.js';
import Phaser from 'phaser';
import { ZOOM, T, SOLIDOS } from '../config.js';
import { TILES, TILES_SOLIDOS } from '../systems/tiles.js';
import { CollisionSystem, pies, solapa } from '../systems/CollisionSystem.js';
import { entrada } from '../systems/InputSystem.js';
import { SaveSystem } from '../systems/SaveSystem.js';
import { Personaje, VEC } from '../entities/Personaje.js';
import { NPC } from '../entities/NPC.js';
import { DialogueBox } from '../ui/DialogueBox.js';
import { Menu } from '../ui/Menu.js';
import { Plano } from '../ui/Plano.js';
import { Historia } from '../systems/Historia.js';
import { sonidos } from '../systems/Sonidos.js';
import { Avisos } from '../ui/Avisos.js';
import { Fotogramas } from '../ui/Fotogramas.js';
import { Minijuegos } from '../ui/Minijuegos.js';
import { retrato } from '../recursos.js';

const OPUESTO = { up: 'down', down: 'up', left: 'right', right: 'left' };

export class GameScene extends Phaser.Scene {
  constructor() { super('juego'); }
  create() {
    this.musica = new Musica();
    this.datos = this.registry.get('datos');
    this.ficha = this.datos.characters.protagonista;
    this.historia = new Historia(this.datos.historia); this.avisos = new Avisos(this.historia); this.fotos = new Fotogramas(this.datos.historia.fotogramas); this.mini = new Minijuegos(null, this);
    this.dialogo = new DialogueBox(this.datos.dialogues, this.ficha.nombre.replace(/\s*\(EDITABLE\)/, ''), ev => this.ejecutar(ev), (q, ex) => this.infoHabla(q, ex));
    this.dialogo.alCerrar = () => this.alCerrarDialogo();
    this.menu = new Menu();
    this.plano = new Plano(this.textures.get('baeza_mapa').getSourceImage());
    this.scale.on('resize', () => {
      if (!this.tamMapa) return;
      this.encuadrar();
      if (this.final) this.final.encuadre(this.final.altoVista, this.final.centroY);
      else {
        const cam = this.cameras.main;
        cam.zoomEffect?.reset();
        cam.setZoom(this.zoomMundo * (this.vistaPared ? 3 : 1));
      }
    });
    this.aviso = document.getElementById('aviso');
    this.cambiando = false;
    this.nuevoEstado();
    this.cargarMapa(this.estado.mapa);
    this.portada=new Portada(this);
    this.menuTitulo();
    window.__juego = this; // usado por las pruebas automáticas
  }
  prepararNombres() {
    // Se guarda el reparto, no se vuelve a sortear al cambiar de mapa.
    const nombres=this.estado.nombresNPC ??= {};
    const cambios=new Map([
      ['Mateo','Antoñita'],['Andrea','Maricarmen'],['Alejandra','Julia'],
      ['Ana','Carlos'],['Rubén','Natalia'],['Sara','Gonzalo'],
      ['Fernando','Anacleto'],['Gonzalo','P. Cabrera'],['José','Pepe'],
      ['Paula','Patricia'],['Pablo','Blas']
    ]);
    const sustituir=n=>cambios.get(n)??n;
    // Migrar una sola vez, para que el nuevo Gonzalo conserve su nombre.
    if(!this.estado.nombresActualizados){
      for(const id of Object.keys(nombres))nombres[id]=sustituir(nombres[id]);
      this.estado.nombresActualizados=true;
    }
    const usados=new Set(Object.values(nombres));
    const repartir=(ids,lista)=>{
      const libres=[...new Set(lista.split(' ').map(sustituir))].filter(n=>!usados.has(n));
      for(const id of ids.split(' ')){
        if(nombres[id])continue;
        const i=Math.floor(Math.random()*libres.length);
        nombres[id]=libres.splice(i,1)[0];
        usados.add(nombres[id]);
      }
    };
    repartir('vecino vecino2 guia estudiante estudiante2 profesor conserje pn_01 pn_05 pn_07 pn_09 pn_11 pn_13 pn_15 manifestante_a manifestante_lider alcalde vigilante sacerdote loco h_gato_6',
      'Paco Antonio Rafa Dani Marcos José Manuel Juan Andrés Jesús Óscar Sergio Mateo Miguel Ignacio Luis Tomás Álvaro Diego Víctor Javier Emilio Rubén Ángel Fernando Pablo Nicolás Joaquín Jaime Francisco Gonzalo Carlos Pepe');
    repartir('vecina vecina2 vecina3 camarera sacristana pn_02 pn_04 pn_06 pn_10 pn_12 pn_14 pn_16 chica_a chica_b chica_c chica_d manifestante_b manifestante_c h_gato_4 h_gato_5 h_gato_7',
      'Alba Ana Irene Sofía Carolina Laura Elena Isabel Inés María Paula Carmen Lola Clara Noelia Rosa Sara Nerea Rocío Marina Julia Anaís Eva Esther Andrea Celia Nuria Aitana Alejandra Patricia Alicia');
    // Los siete manifestantes reutilizan tres retratos.
    for(const id of ['h_gato_4','h_gato_5','h_gato_6','h_gato_7']){
      const linea=this.datos.dialogues[id]?.[0];
      if(linea)linea.nombre=nombres[id];
    }
    nombres.pn_03=nombres.pn_08='Guiri';
    nombres.manifestante_lider_sin=nombres.manifestante_lider;
  }
  nuevoEstado() {
    this.empezarViaje=false; const i = this.datos.locations.inicio; this.estado = { mapa: i.mapa, x: i.x * T + 8, y: i.y * T + 14, mirar: i.mirar, eventos: {}, objetivo: this.datos.objetivos.inicial }; this.historia.preparar(this.estado); this.prepararNombres(); }
  menuTitulo() { this.portada.abrir(); }
  silenciarPortada() { sonidos.alternar(); this.menu.refrescar(); }
  continuar() {
    const e = SaveSystem.cargar(); if (!e || !this.datos.maps[e.mapa]) return;
    this.titulo = false; this.avisos.limpiar(); this.menu.cerrar(); this.estado = { objetivo: this.datos.objetivos.inicial, ...e }; this.historia.preparar(this.estado, !e.paso); this.prepararNombres(); this.cargarMapa(e.mapa);
    if (!this.col.libre(pies(this.prota.x, this.prota.y))) { const q = this.col.cercano(this.prota.x, this.prota.y); this.prota.x = q.x; this.prota.y = q.y; }
    return true;
  }
  niveles() {
    return ['musica','efectos'].map(canal => ({
      texto: canal === 'musica' ? 'Música' : 'Sonidos',
      valor: () => sonidos.mudo ? 0 : sonidos[canal],
      ajustar: valor => {
        sonidos.nivel(canal, valor);
        if (canal === 'efectos') sonidos.sonar('click');
      }
    }));
  }
  menuPausa(nota = '') {
    const seguir = () => this.menu.cerrar();
    this.menu.abrir('Pausa', nota, [
      { texto: 'Seguir jugando', accion: seguir },
      ...(this.estado.paso === 's_inicio' ? [] : [{ texto: 'Misiones (J)', accion: () => { this.menu.cerrar(); this.avisos.diario(); } }]),
      { texto: 'Inventario (I)', accion: () => { this.menu.cerrar(); this.avisos.inventario(); } },
      { texto: 'Abrir mapa (M)', accion: () => { this.menu.cerrar(); this.abrirPlano(); } },
      ...this.niveles(),
      { texto: 'Guardar partida', accion: () => this.menuPausa(this.guardar() ? 'Partida guardada.' : 'Este navegador no permite guardar.') },
      { texto: 'Cargar partida', accion: () => SaveSystem.cargar() ? this.continuar() : this.menuPausa('No hay partida guardada.') },
      { texto: 'Volver al título', accion: () => this.menuTitulo() },
    ], seguir);
  }
  fijarObjetivo() { this.pintarObjetivo(); }   // (compatibilidad: el objetivo ahora sale del paso actual de la historia)
  /** Dónde está el objetivo actual sobre la imagen del plano de Baeza. */
  metaPlano() {
    if (['s_inicio','s_fin'].includes(this.estado.paso)) return null;
    const p = this.historia.paso, m = p?.meta; if (!m) return null;
    const pos = m.edificio ? this.datos.maps[m.edificio]?.entrada : [m.x, m.y];
    const todas = (p.metas ?? []).map(q => ({ x: q.x, y: q.y, nombre: q.nombre }));
    return pos ? { x: pos[0], y: pos[1], texto: this.textoPaso(p), todas } : null;
  }
  /** Texto del objetivo; {sacos} y {esq} se sustituyen por lo que llevas hecho. */
  textoPaso(p) {
    const H = this.historia, sacos = ['luna', 'trueno', 'estrella'].filter(o => H.tiene(o)).length, esq = H.esquinas;
    const v = p.variantes?.find(q => H.cumple(q.si));
    return (v?.texto ?? p.texto).replaceAll('{sacos}', sacos).replaceAll('{esq}', esq);
  }
  pintarObjetivo() {
    const m = this.metaPlano(), el = document.getElementById('objetivo');
    el.hidden = !m; if (m) el.textContent = `Objetivo: ${m.texto}`;
  }
  abrirPlano() {
    const yo = this.mapa.fondo ? { x: this.prota.x * (1 / (this.mapa.escalaFondo ?? 1)), y: this.prota.y / (this.mapa.escalaFondo ?? 1) } : { x: this.mapa.entrada[0], y: this.mapa.entrada[1] };
    const etapa=this.estado.familia?.etapa;
    this.plano.casa=this.historia.cumple('ya:s_albacara') && ['pendiente','vuelta'].includes(etapa)
      ? this.datos.maps.casa_marta.entrada : null;
    if(this.estado.mapa==='casa_marta') [yo.x,yo.y]=this.datos.maps.casa_marta.entrada;
    this.plano.abrir(yo, this.metaPlano(), document.getElementById('lugar').textContent);
  }
  guardar() { Object.assign(this.estado, { x: this.prota.x, y: this.prota.y, mirar: this.prota.mirar }); return SaveSystem.guardar(this.estado); }

  cargarMapa(id) {
    const m = this.datos.maps[id];
    this.children.removeAll(true);
    this.mapa = m; this.estado.mapa = id;
    const ex = this.datos.historia.colocacion?.[id] ?? {}, H = this.historia, ok = d => H.cumple(d.si) && ![].concat(d.no ?? []).some(c => H.cumple(c));
    if (id === 'laboratorio' && H.cumple('en:s_alquimia') && !H.cumple('patioDesalojado')) H.poner('patioDesalojado');
    const desalojado = id === 'instituto' && H.cumple('en:s_alquimia') &&
      (H.cumple('patioDesalojado') || ['luna','trueno','estrella','polvo'].some(o => H.tiene(o)));
    const presente = d => !desalojado || d.id === 'rogelio';
    this.espera = false;
    const filas = m.suelo ? m.suelo.length : m.tamano[1], cols = m.suelo ? m.suelo[0].length : m.tamano[0];
    this.col = new CollisionSystem(cols, filas);
    this.interactivos = [];
    if (m.fondo) {  // mapa hecho con una imagen: 'mascara' (rejilla) y/o 'bloques' (cajas) marcan lo que no se puede pisar
      this.add.image(0, 0, ex.fondos?.find(f => H.cumple(f.si))?.fondo ?? m.fondo).setOrigin(0).setScale(m.escalaFondo ?? 1).setDepth(-10);
      if (m.mascara) this.col.setMascara(m.mascara, m.celda ?? 4);
      for (const b of m.bloques ?? []) this.col.add({ ...b });
    } else {
    const lienzo = `suelo-${id}`;
    if (!this.textures.exists(lienzo)) {
      const tx = this.textures.createCanvas(lienzo, cols * T, filas * T), ctx = tx.getContext(), hoja = this.textures.get('baldosas').getSourceImage();
      m.suelo.forEach((f, y) => [...f].forEach((c, x) => ctx.drawImage(hoja, TILES.indexOf(m.leyenda[c]) * T, 0, T, T, x * T, y * T, T, T)));
      tx.refresh();
    }
    this.add.image(0, 0, lienzo).setOrigin(0).setDepth(-10);
    m.suelo.forEach((f, y) => [...f].forEach((c, x) => { if (TILES_SOLIDOS.has(m.leyenda[c])) this.col.add({ x: x * T, y: y * T, w: T, h: T }); }));
    }
    for (const o of m.superposiciones ?? []) {  // trozos de la imagen que se dibujan POR ENCIMA de la protagonista (p. ej. un muro que se cruza por debajo)
      const e = m.escalaFondo ?? 1;
      this.add.image(0, 0, m.fondo).setOrigin(0).setScale(e).setCrop(o.x / e, o.y / e, o.w / e, o.h / e).setDepth(100000);
    }
    for (const p of m.puntos ?? []) {
      if(p.dialogo==='puerta_padres' && H.cumple('ya:s_albacara') && this.estado.familia?.etapa!=='vacia')continue;
      this.interactivos.push({ caja: { x: p.x, y: p.y, w: p.w, h: p.h }, texto: p.texto ?? 'Mirar', usar: () => this.dialogo.abrir(p.dialogo==='puerta_padres' && this.historia.cumple('ya:s_albacara') ? 'fam_padres' : p.dialogo) });
    }
    for (const o of m.objetos) {
      const img = this.add.image(0, 0, o.tipo).setOrigin(0.5, 1);
      // x,y = casilla inferior izquierda del objeto
      const cx = o.x * T + Math.ceil(img.width / T) * T / 2, base = (o.y + 1) * T;
      img.setPosition(cx, base).setDepth(base - 2);
      const [w, h] = SOLIDOS[o.tipo] ?? [img.width, T];
      const caja = this.col.add({ x: cx - w / 2, y: base - h, w, h });
      if (o.dialogo) this.interactivos.push({ caja, texto: 'Mirar', usar: () => this.dialogo.abrir(o.dialogo) });
    }
    for (const p of m.puertas) {
      if (p.oculta || ex.quitarPuertas?.includes(p.caja?.x) || (p.no && H.cumple(p.no))) continue;
      const caja = p.caja ? { ...p.caja } : { x: p.x * T, y: p.y * T, w: T, h: T };
      if (p.dibujo) this.add.image(p.x * T + 8, (p.y + 1) * T, 'puerta').setOrigin(0.5, 1).setDepth(-5);
      if (p.solido !== false) this.col.add(caja);
      this.interactivos.unshift({ caja, texto: p.texto, usar: () => p.cerrada ? this.dialogo.abrir(p.cerrada) : this.cruzar(p) });
    }
    this.decorId = {};
    this.npcs = m.npcs.filter(d => presente(d) && (!d.si || H.cumple(d.si))).map(d => new NPC(this, d, this.datos.characters[d.personaje]));
    // ---- Historia: personajes, objetos, puntos y puertas que dependen del progreso (public/data/historia.json)
    for (const d of ex.decor ?? []) {
      if (!ok(d)) continue;
      const im = this.add.image(d.px, d.py, d.tipo).setOrigin(0.5, 1).setScale(d.escala ?? 1).setDepth(d.py + (d.dp ?? -2));
      if (d.id) (this.decorId ??= {})[d.id] = im;
      if (d.solido) this.col.add({ x: d.px - d.solido[0] / 2, y: d.py - d.solido[1], w: d.solido[0], h: d.solido[1] });
    }
    for (const p of ex.puntos ?? []) {
      const c = { ...p.caja }, centro = { x: c.x + c.w / 2, y: c.y + c.h / 2 };
      if (p.flecha && ok(p)) {   // flecha amarilla que rebota sobre el punto
        const fl = this.add.image(centro.x, c.y - 4, 'obj_flecha').setOrigin(0.5, 1).setDepth(8000);
        this.tweens.add({ targets: fl, y: c.y + 2, duration: 420, yoyo: true, repeat: -1, ease: 'Sine.easeInOut' });
      }
      this.interactivos.unshift({ caja: c, texto: p.texto ?? 'Mirar', cond: () => ok(p), usar: () => {
        if (p.dialogo) this.dialogo.abrir(p.dialogo==='puerta_padres' && this.historia.cumple('ya:s_albacara') ? 'fam_padres' : p.dialogo); else if (p.juego) this.abrirMini(p.juego, centro); else if (p.accion) {
          if (!p.accion.includes('foto:')) { this.ejecutar(p.accion); this.refrescar(); if (p.despues) this.dialogo.abrir(p.despues); }
          else Promise.resolve(this.ejecutar(p.accion)).then(() => { this.refrescar(); if (p.despues) this.dialogo.abrir(p.despues); }); } } });
    }
    for (const p of ex.puertas ?? []) {
      const caja = this.col.add({ ...p.caja });
      this.interactivos.unshift({ caja, texto: p.texto, usar: () => H.cumple(p.si) ? this.cruzar(p) : this.dialogo.abrir(H.dialogo(p, p.cerrada)) });
    }
    for (const d of ex.npcs ?? []) if (presente(d) && ok(d)) this.npcs.push(new NPC(this, { ...d, x: (d.px - 8) / T, y: (d.py - 14) / T }, this.datos.characters[d.personaje]));
    if(H.cumple('ya:s_albacara')){
      this.estado.familia ??= {etapa:'pendiente',fallos:0};
      if(this.estado.familia.etapa==='oferta')this.estado.familia.etapa='pendiente';
      colocarFamilia(this,id);
    }
    this.versionVista = H.version;
    this.prota = new Personaje(this, this.ficha.sprite, this.estado.x, this.estado.y, this.estado.mirar, this.ficha.escala);
    const an = cols * T, al = filas * T, cam = this.cameras.main;
    cam.setZoom(this.zoomMundo).setBackgroundColor('#000000').setRoundPixels(true);
    this.tamMapa = { an, al }; this.encuadrar();
    cam.startFollow(this.prota.sprite, true, 1, 1, 0, this.desfaseMarta);
    this.rotulo(); this.pintarObjetivo();
  }
  rotulo() {
    const x = this.prota.x / T, y = (this.prota.y - 4) / T;
    const z = this.mapa.zonas?.find(z => x >= z.x && x < z.x + z.w && y >= z.y && y < z.y + z.h);
    const texto = z ? `Baeza · ${z.nombre}` : this.mapa.nombre, el = document.getElementById('lugar');
    if (el.textContent !== texto) el.textContent = texto;
  }
  /** Límites de la cámara según el mapa y el tamaño actual de la pantalla; si el mapa es pequeño queda centrado. */
  // El origen del sprite está en los pies. Seguir el centro visual solo en móvil.
  get desfaseMarta() {
    const s = this.prota.sprite;
    return this.game?.camaraMovil ? (s.originY - .5) * s.displayHeight : 0;
  }
  get zoomMundo() { return this.game?.zoomMundo ?? ZOOM; }
  encuadrar() {
    const cam = this.cameras.main, { an, al } = this.tamMapa, vw = cam.width / this.zoomMundo, vh = cam.height / this.zoomMundo;
    cam.setBounds(Math.min(0, (an - vw) / 2), Math.min(0, (al - vh) / 2), Math.max(an, vw), Math.max(al, vh));
  }
  cruzar(p) {
    this.cambiando = true;
    const cam = this.cameras.main;
    cam.fadeOut(220, 20, 10, 20);
    cam.once('camerafadeoutcomplete', () => {
      Object.assign(this.estado, { x: p.dx * T + 8, y: p.dy * T + 14, mirar: p.mirar });
      if (this.estado.paso === 's_pared' && this.estado.mapa === 'albacara') this.historia.poner('salioAlbacara');
      const sale=this.estado.mapa==='casa_marta' && p.destino==='baeza';
      if(sale && this.estado.familia?.etapa==='hablado')this.estado.familia.etapa='vacia';
      this.cargarMapa(p.destino);
      if (p.destino === 'baeza' && this.estado.paso === 's_inicio') {
        this.evento1('paso:s_alcalde'); this.refrescar(); this.salida = true;
      }
      if(sale && this.estado.familia?.etapa==='vacia')this.guardar();
      cam.fadeIn(220, 20, 10, 20);
      this.cambiando = false;
    });
  }
  /** Lo más cercano con lo que se puede interactuar, en cualquier dirección (alcance ALCANCE píxeles alrededor de los pies). */
  objetivo() {
    const c = pies(this.prota.x, this.prota.y), ALCANCE = 20;
    const dist = r => Math.hypot(Math.max(r.x - (c.x + c.w), c.x - (r.x + r.w), 0), Math.max(r.y - (c.y + c.h), c.y - (r.y + r.h), 0));
    let mejor = null, md = ALCANCE + 1;
    for (const n of this.npcs) {
      if (!n.def.dialogo && !n.def.reglas?.length) continue;
      const d = dist(n.caja) - 4; if (d <= ALCANCE && d < md) { md = d; mejor = { npc: n }; } }
    for (const i of this.interactivos) { if (i.cond && !i.cond()) continue; const d = dist(i.caja); if (d <= ALCANCE && d < md) { md = d; mejor = { i }; } }
    if (!mejor) return null;
    if (mejor.i) return mejor.i;
    const npc = mejor.npc;
    return { texto: 'Hablar', usar: () => {
      if (npc.ficha?.principal && npc.def.id !== 'sacerdote') {   // solo los importantes se giran hacia ti
        const dx = this.prota.x - npc.x, dy = this.prota.y - npc.y;
        npc.mirar = Math.abs(dx) > Math.abs(dy) ? (dx > 0 ? 'right' : 'left') : (dy > 0 ? 'down' : 'up'); npc.andar = 0; npc.pintar(false);
      }
      this.dialogo.abrir(this.historia.dialogo(npc.def, npc.def.dialogo)); } };
  }
  // ------------------------------------------------------------------ historia: eventos, escenas y minijuegos
  infoHabla(q, ex) {
    const f = this.datos.characters[q]; if (!f) return null;
    const alias=this.estado.nombresNPC?.[q];
    const rol=f.nombre.replace(/\s*\(EDITABLE\)/, '');
    const nombre=alias && ['alcalde','sacerdote','vigilante','loco'].includes(q)?alias+' · '+rol:(alias??rol);
    return { nombre, color: f.color, retrato: retrato(f.retrato ?? q, ex), lado: q === 'protagonista' ? 'der' : 'izq' };
  }
  /** Ejecuta eventos "a;b;c" uno detrás de otro; si alguno es una animación devuelve una promesa. */
  ejecutar(ev) {
    const partes = String(ev).split(';').filter(Boolean);
    const correr = i => { for (; i < partes.length; i++) { const r = this.evento1(partes[i]); if (r?.then) return r.then(() => correr(i + 1)); } };
    return correr(0);
  }
  evento1(e) {
    const k = e.split(':')[0], v = e.slice(k.length + 1), H = this.historia;
    switch (k) {
      case 'familia': return eventoFamilia(this,v);
      case 'recuerdo': this.recuerdo = v === 'on'; return;
      case 'paso': H.irA(v).forEach(a => this.avisos.banner(a.tipo, a.texto)); this.pintarObjetivo(); try { this.guardar(); } catch {} return;
      case 'flag': H.poner(v); return this.pintarObjetivo();
      case 'unflag': return H.poner(v, false);
      case 'dar': H.dar(v); this.pintarObjetivo(); return this.avisos.banner('objeto', `Has conseguido: ${H.d.objetos[v]?.nombre ?? v}`);
      case 'quitar': H.quitar(v); return this.pintarObjetivo();
      case 'sonido': return sonidos.sonar(v);
      case 'marcha': return this.marcha(v);
      case 'explosion': return this.explosion();
      case 'huir': return this.huir(v);
      case 'banner': return this.avisos.banner('nueva', v);
      case 'foto': return this.fotos.mostrar(v);
      case 'juego': return void setTimeout(() => this.abrirMini(v), 0);
      case 'objetivo': return;
      case 'ir': return void setTimeout(() => { const p = this.mapa.puertas.find(q => q.id === v); if (p) this.cruzar(p); }, 30);
      default: this.estado.eventos[e] = true;
    }
  }
  /** Los manifestantes (tus 4 figuras caminando) salen del Paseo hacia abajo; v = id del decorado del grupo. */
  marcha(v) {
    const g = this.decorId?.[v]; if (!g) return;
    const x0 = g.x, y0 = g.y - 8; g.destroy();
    return new Promise(res => {
      const fig = [-48, -16, 16, 48].map((dx, i) => this.add.image(x0 + dx, y0 - 22 * (i % 2), `manif_marcha${i + 1}`).setOrigin(0.5, 1).setDepth(7000));
      this.tweens.add({ targets: fig, y: '+=150', duration: 4200, ease: 'Linear',
        onComplete: () => { fig.forEach(f => f.destroy()); res(); } });
      this.tweens.add({ targets: fig, angle: { from: -3, to: 3 }, duration: 260, yoyo: true, repeat: -1 });
    });
  }
  /** Pantalla en negro con el sonido 'explosion' (la duración está en historia.json → ajustes.explosionNegroMs); después Marta y Rogelio aparecen fuera, con el instituto derrumbado. */
  explosion() {
    const neg = document.getElementById('negro'), H = this.historia, ms = this.datos.historia.ajustes?.explosionNegroMs ?? 3600;
    return new Promise(res => {
      this.explotando = true; this.musica.poner(null); this.cambiando = true; neg.classList.add('on'); sonidos.sonar('explosion');
      setTimeout(() => {
        this.explotando = false; H.poner('derrumbado'); H.quitar('polvo');
        Object.assign(this.estado, { x: 504, y: 526, mirar: 'right' }); this.cargarMapa('baeza');
        this.pendiente = 'h_rog_fuera'; this.cambiando = false; neg.classList.remove('on'); res();
      }, ms + 350);
    });
  }
  /** El personaje (id del overlay) sale corriendo hacia abajo y desaparece. */
  huir(id) {
    const n = this.npcs.find(q => q.def.id === id); if (!n) return;
    return new Promise(res => {
      n.mirar = 'down'; n.huyendo = true;
      this.tweens.add({ targets: n, y: n.y + 170, duration: 1700, ease: 'Sine.easeIn', onComplete: () => { n.huyendo = false; this.historia.poner('rogelio_huyo'); res(); } });
    });
  }
  alCerrarDialogo() {
    if(this.empezarViaje){
      this.empezarViaje=false;this.viaje=new Viaje(this);
      this.musica.poner('coche');return;
    }
    if (!this.cambiando && this.historia.version !== this.versionVista) this.refrescar();
    if (this.pendiente) { const d = this.pendiente; this.pendiente = null; this.dialogo.abrir(d); }
  }
  /** Vuelve a colocar personajes y objetos del mapa actual según el progreso (la protagonista no se mueve). */
  refrescar() {
    if (!this.prota || this.cambiando) return;
    Object.assign(this.estado, { x: this.prota.x, y: this.prota.y, mirar: this.prota.mirar }); this.cargarMapa(this.estado.mapa);
  }
  abrirMini(v, centro) {
    const [tipo, arg] = v.split(':'), cam = this.cameras.main, H = this.historia;
    if (tipo === 'portal') {
      this.final = new Final(this); this.final.abrir(); return;
    }
    if (tipo === 'pared') {
      this.ocupado = true; cam.stopFollow(); sonidos.sonar('click');
      cam.pan(centro.x, centro.y, 600, 'Sine.easeInOut', true); this.vistaPared = true; cam.zoomTo(this.zoomMundo * 3, 600);
      setTimeout(() => { this.ocupado = false; this.mini.pared(arg, H.d.paredCorrecta); }, 700);
    } else if (tipo === 'alquimia') {
      if (['luna', 'trueno', 'estrella'].every(o => H.tiene(o))) this.mini.alquimia(); else this.dialogo.abrir('h_caldero_falta');
    } else if (tipo === 'esquina') {
      H.poner(arg); sonidos.sonar('recoger'); this.pintarObjetivo(); this.refrescar();
      { const n = H.esquinas; this.dialogo.abrir(n >= 4 ? 'h_esquinas_ok' : `h_esquina${n}`); }
    }
  }
  /** Se llama al cerrar una vista interactiva (pared o caldero). */
  alCerrarMini(r) {
    const cam = this.cameras.main, H = this.historia;
    if (r.alquimia) { if (r.exito) { this.ejecutar('quitar:luna;quitar:trueno;quitar:estrella;dar:polvo'); this.refrescar(); } return; }
    this.ocupado = true; this.vistaPared = false; cam.zoomTo(this.zoomMundo, 400); cam.pan(this.prota.x, this.prota.y - this.desfaseMarta, 400, 'Sine.easeInOut', true);
    setTimeout(() => {
      this.ocupado = false; cam.startFollow(this.prota.sprite, true, 1, 1, 0, this.desfaseMarta);
      this.dialogo.abrir(r.hallado ? 'h_pared_ok' : r.id !== H.d.paredCorrecta ? 'h_pared_vacia' : 'h_pared_otra');
    }, 450);
  }
  update(_, delta) {
    const dt = Math.min(delta, 50);
    const acciones = entrada.leer();
    if (this.portada.fase) { this.portada.actualizar(dt, acciones); return; }
    if(this.viaje){
      if(window.matchMedia?.('(orientation:portrait) and (pointer:coarse)').matches){this.viaje.limpiar();return;}
      this.viaje.actualizar(dt,acciones);return;
    }
    if (this.final) { this.final.actualizar(dt, acciones); return; }
    for (const a of acciones) {
      if(this.viaje)break;
      if (this.salida || (a === 'diario' && this.estado.paso === 's_inicio')) continue;
      if (this.final || this.cambiando || this.ocupado) continue;
      if (this.fotos.abierto) { this.fotos.accion(a); continue; }
      if (this.avisos.panelAbierto) { if (['a', 'b', 'menu', 'diario', 'inventario'].includes(a)) this.avisos.cerrarPanel(); continue; }
      if (this.mini.abierto) { this.mini.accion(a); continue; }
      if (a === 'sonido') { this.avisos.banner('objeto', `Sonido: ${sonidos.alternar() ? 'no' : 'sí'}`); if (this.menu.abierto) this.menu.refrescar(); continue; }
      if ((a === 'diario' || a === 'inventario') && !this.menu.abierto && !this.dialogo.abierto && !this.plano.abierto) { a === 'diario' ? this.avisos.diario() : this.avisos.inventario(); continue; }
      if (this.plano.abierto) { if (['a', 'b', 'menu', 'mapa'].includes(a)) this.plano.cerrar(); continue; }
      if (a === 'mapa') { if (!this.menu.abierto && !this.dialogo.abierto) this.abrirPlano(); continue; }
      if (this.menu.abierto) this.menu.accion(a);
      else if (this.dialogo.abierto) this.dialogo.accion(a === 'menu' ? 'b' : a);
      else if (a === 'menu') this.menuPausa();
      else if (a === 'a') this.objetivo()?.usar();
    }
    if (this.final || this.viaje) return;
    this.musica.actualizar(this);
    const pausaAvisos = this.dialogo.abierto || this.menu.abierto || this.plano.abierto || this.avisos.panelAbierto || this.fotos.abierto || this.mini.abierto || this.cambiando || this.ocupado;
    this.avisos.actualizar(dt, pausaAvisos);
    document.body.classList.toggle('anuncio', this.avisos.activo && !pausaAvisos);
    if (this.salida && !this.avisos.activo && !this.avisos.cola.length) {
      this.salida = false; this.dialogo.abrir('h_salida');
    }
    const parado = this.salida || this.menu.abierto || this.dialogo.abierto || this.cambiando || this.plano.abierto || this.ocupado || this.mini.abierto || this.fotos.abierto || this.avisos.panelAbierto;
    document.body.classList.toggle('conversando', this.dialogo.abierto);
    if (parado) { this.prota.pintar(false); this.npcs.forEach(n => !n.guion && n.pintar(false)); this.aviso.hidden = true; return; }
    const d = entrada.direccion;
    let andando = false;
    if (d) {
      this.prota.mirar = d;
      const v = entrada.corriendo ? this.ficha.velocidadCorriendo ?? this.ficha.velocidad * 1.75 : this.ficha.velocidad;
      const [vx, vy] = VEC[d], paso = v * dt / 1000;
      const p = this.col.mover(this.prota.x, this.prota.y, vx * paso, vy * paso, this.npcs.map(n => n.caja));
      andando = p.x !== this.prota.x || p.y !== this.prota.y;
      this.prota.x = p.x; this.prota.y = p.y;
    }
    this.prota.pintar(andando);
    const corre = andando && entrada.corriendo;
    this.prota.sprite.anims.timeScale = corre ? 1.7 : 1;
    document.getElementById('correr').classList.toggle('activo', corre);
    this.rotulo();
    for (const n of this.npcs) !n.guion && n.update(dt, this.col, [pies(this.prota.x, this.prota.y), ...this.npcs.filter(o => o !== n).map(o => o.caja)]);
    const o = this.objetivo();
    this.aviso.hidden = !o;
    if (o) this.aviso.textContent = `${document.getElementById('controles').classList.contains('visible') ? 'A' : 'Intro'} · ${o.texto}`;
  }
}
