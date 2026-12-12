import Phaser from 'phaser';
import { ANCHO, ALTO, ZOOM, T, SOLIDOS } from '../config.js';
import { TILES, TILES_SOLIDOS } from '../systems/tiles.js';
import { CollisionSystem, pies, solapa } from '../systems/CollisionSystem.js';
import { entrada } from '../systems/InputSystem.js';
import { SaveSystem } from '../systems/SaveSystem.js';
import { Personaje, VEC } from '../entities/Personaje.js';
import { NPC } from '../entities/NPC.js';
import { DialogueBox } from '../ui/DialogueBox.js';
import { Menu } from '../ui/Menu.js';

const OPUESTO = { up: 'down', down: 'up', left: 'right', right: 'left' };

export class GameScene extends Phaser.Scene {
  constructor() { super('juego'); }
  create() {
    this.datos = this.registry.get('datos');
    this.ficha = this.datos.characters.protagonista;
    this.dialogo = new DialogueBox(this.datos.dialogues, this.ficha.nombre.replace(/\s*\(EDITABLE\)/, ''), ev => { this.estado.eventos[ev] = true; });
    this.menu = new Menu();
    this.aviso = document.getElementById('aviso');
    this.cambiando = false;
    this.nuevoEstado();
    this.cargarMapa(this.estado.mapa);
    this.menuTitulo();
    window.__juego = this; // usado por las pruebas automáticas
  }
  nuevoEstado() { const i = this.datos.locations.inicio; this.estado = { mapa: i.mapa, x: i.x * T + 8, y: i.y * T + 14, mirar: i.mirar, eventos: {} }; }
  menuTitulo() {
    const items = [];
    if (SaveSystem.cargar()) items.push({ texto: 'Continuar', accion: () => this.continuar() });
    items.push({ texto: 'Nueva partida', accion: () => { this.menu.cerrar(); this.nuevoEstado(); this.cargarMapa(this.estado.mapa); this.dialogo.abrir('intro'); } });
    this.menu.abrir('Mi RPG', 'Título provisional · EDITABLE', items);
  }
  continuar() {
    const e = SaveSystem.cargar(); if (!e || !this.datos.maps[e.mapa]) return;
    this.menu.cerrar(); this.estado = e; this.cargarMapa(e.mapa);
  }
  menuPausa(nota = '') {
    const seguir = () => this.menu.cerrar();
    this.menu.abrir('Pausa', nota, [
      { texto: 'Seguir jugando', accion: seguir },
      { texto: 'Guardar partida', accion: () => this.menuPausa(this.guardar() ? 'Partida guardada.' : 'Este navegador no permite guardar.') },
      { texto: 'Cargar partida', accion: () => SaveSystem.cargar() ? this.continuar() : this.menuPausa('No hay partida guardada.') },
      { texto: 'Volver al título', accion: () => this.menuTitulo() },
    ], seguir);
  }
  guardar() { Object.assign(this.estado, { x: this.prota.x, y: this.prota.y, mirar: this.prota.mirar }); return SaveSystem.guardar(this.estado); }

  cargarMapa(id) {
    const m = this.datos.maps[id];
    this.children.removeAll(true);
    this.mapa = m; this.estado.mapa = id;
    const filas = m.suelo.length, cols = m.suelo[0].length;
    this.col = new CollisionSystem(cols, filas);
    this.interactivos = [];
    const lienzo = `suelo-${id}`;
    if (!this.textures.exists(lienzo)) {
      const tx = this.textures.createCanvas(lienzo, cols * T, filas * T), ctx = tx.getContext(), hoja = this.textures.get('baldosas').getSourceImage();
      m.suelo.forEach((f, y) => [...f].forEach((c, x) => ctx.drawImage(hoja, TILES.indexOf(m.leyenda[c]) * T, 0, T, T, x * T, y * T, T, T)));
      tx.refresh();
    }
    this.add.image(0, 0, lienzo).setOrigin(0).setDepth(-10);
    m.suelo.forEach((f, y) => [...f].forEach((c, x) => { if (TILES_SOLIDOS.has(m.leyenda[c])) this.col.add({ x: x * T, y: y * T, w: T, h: T }); }));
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
      const caja = { x: p.x * T, y: p.y * T, w: T, h: T };
      if (p.dibujo) this.add.image(p.x * T + 8, (p.y + 1) * T, 'puerta').setOrigin(0.5, 1).setDepth(-5);
      this.col.add(caja);
      this.interactivos.unshift({ caja, texto: p.texto, usar: () => p.cerrada ? this.dialogo.abrir(p.cerrada) : this.cruzar(p) });
    }
    this.npcs = m.npcs.map(d => new NPC(this, d, this.datos.characters[d.personaje]));
    this.prota = new Personaje(this, this.ficha.sprite, this.estado.x, this.estado.y, this.estado.mirar, this.ficha.escala);
    const an = cols * T, al = filas * T, cam = this.cameras.main;
    cam.setZoom(ZOOM).setBackgroundColor('#241724').setRoundPixels(true);
    cam.setBounds(Math.min(0, (an - ANCHO) / 2), Math.min(0, (al - ALTO) / 2), Math.max(an, ANCHO), Math.max(al, ALTO));
    cam.startFollow(this.prota.sprite, true);
    this.rotulo();
  }
  rotulo() {
    const x = this.prota.x / T, y = (this.prota.y - 4) / T;
    const z = this.mapa.zonas?.find(z => x >= z.x && x < z.x + z.w && y >= z.y && y < z.y + z.h);
    const texto = z ? `Baeza · ${z.nombre}` : this.mapa.nombre, el = document.getElementById('lugar');
    if (el.textContent !== texto) el.textContent = texto;
  }
  cruzar(p) {
    this.cambiando = true;
    const cam = this.cameras.main;
    cam.fadeOut(220, 20, 10, 20);
    cam.once('camerafadeoutcomplete', () => {
      Object.assign(this.estado, { x: p.dx * T + 8, y: p.dy * T + 14, mirar: p.mirar });
      this.cargarMapa(p.destino);
      cam.fadeIn(220, 20, 10, 20);
      this.cambiando = false;
    });
  }
  objetivo() {
    const [vx, vy] = VEC[this.prota.mirar], c = pies(this.prota.x, this.prota.y);
    const zona = { x: c.x + vx * 10, y: c.y + vy * 10, w: c.w, h: c.h };
    const npc = this.npcs.find(n => solapa(zona, n.caja));
    if (npc) return { texto: 'Hablar', usar: () => { npc.mirar = OPUESTO[this.prota.mirar]; npc.andar = 0; npc.pintar(false); this.dialogo.abrir(npc.def.dialogo); } };
    return this.interactivos.find(i => solapa(zona, i.caja));
  }
  update(_, delta) {
    const dt = Math.min(delta, 50);
    for (const a of entrada.leer()) {
      if (this.cambiando) continue;
      if (this.menu.abierto) this.menu.accion(a);
      else if (this.dialogo.abierto) this.dialogo.accion(a === 'menu' ? 'b' : a);
      else if (a === 'menu') this.menuPausa();
      else if (a === 'a') this.objetivo()?.usar();
    }
    const parado = this.menu.abierto || this.dialogo.abierto || this.cambiando;
    document.body.classList.toggle('conversando', this.dialogo.abierto);
    if (parado) { this.prota.pintar(false); this.npcs.forEach(n => n.pintar(false)); this.aviso.hidden = true; return; }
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
    for (const n of this.npcs) n.update(dt, this.col, [pies(this.prota.x, this.prota.y), ...this.npcs.filter(o => o !== n).map(o => o.caja)]);
    const o = this.objetivo();
    this.aviso.hidden = !o;
    if (o) this.aviso.textContent = `${document.getElementById('controles').classList.contains('visible') ? 'A' : 'Intro'} · ${o.texto}`;
  }
}
