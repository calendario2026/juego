import Phaser from 'phaser';
import './estilo.css';
import { ANCHO, ALTO, ZOOM, VISTA_ALTO_MOVIL } from './config.js';
import { BootScene } from './scenes/BootScene.js';
import { GameScene } from './scenes/GameScene.js';
import { cargarSonidos } from './systems/Sonidos.js';
import { crearControles } from './ui/VirtualControls.js';

async function leer(ruta) {
  if (window.__DATOS__) return window.__DATOS__[ruta]; // versión de un solo archivo
  const r = await fetch(`data/${ruta}.json`, { cache: 'no-store' });
  if (!r.ok) throw new Error(`No se encuentra data/${ruta}.json`);
  try { return await r.json(); } catch (e) { throw new Error(`Error de escritura en data/${ruta}.json: ${e.message}`); }
}
async function arrancar() {
  const [characters, dialogues0, locations, objetivos, historia, dialoguesH] = await Promise.all(['characters', 'dialogues', 'locations', 'objetivos', 'historia', 'historia_dialogos'].map(leer));
  const dialogues = { ...dialogues0, ...dialoguesH };
  try { cargarSonidos(await leer('sonidos')); } catch {}   // sonidos.json es opcional
  const maps = Object.fromEntries(await Promise.all(locations.mapas.map(async n => [n, await leer(`maps/${n}`)])));
  const juego = new Phaser.Game({ type: Phaser.AUTO, parent: 'juego', width: ANCHO * ZOOM, height: ALTO * ZOOM, pixelArt: true, backgroundColor: '#241724',
    scale: { mode: Phaser.Scale.NONE }, input: { keyboard: false }, audio: { noAudio: true }, banner: false, scene: [BootScene, GameScene],
    callbacks: { preBoot: g => g.registry.set('datos', { characters, dialogues, locations, objetivos, historia, maps }) } });
  const ajustar = () => {
    const dpr = devicePixelRatio || 1, v = window.visualViewport, cs = getComputedStyle(document.body), m = document.getElementById('marco');
    const w = (v?.width ?? innerWidth) - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
    const h = (v?.height ?? innerHeight) - parseFloat(cs.paddingTop) - parseFloat(cs.paddingBottom);
    if (matchMedia('(pointer: coarse)').matches) {
      // Móvil: el juego ocupa toda la pantalla y se ve más grande. s = píxeles de pantalla por píxel de mundo (entero en píxeles físicos).
      const s = Math.max(1, Math.round(h * dpr / VISTA_ALTO_MOVIL)) / dpr;
      const cw = Math.floor(w / s * ZOOM), ch = Math.floor(h / s * ZOOM);
      if (juego.scale.width !== cw || juego.scale.height !== ch) juego.scale.resize(cw, ch);
      m.style.width = `${cw * s / ZOOM}px`; m.style.height = `${ch * s / ZOOM}px`; m.style.setProperty('--k', s);
      return;
    }
    if (juego.scale.width !== ANCHO * ZOOM) juego.scale.resize(ANCHO * ZOOM, ALTO * ZOOM);
    const exacto = Math.min(w * dpr / ANCHO, h * dpr / ALTO), entero = Math.floor(exacto);
    // múltiplo entero de píxeles físicos, salvo que desperdicie demasiada pantalla
    const k = (entero >= 1 && entero / exacto > 0.85 ? entero : exacto) / dpr;
    m.style.width = `${ANCHO * k}px`; m.style.height = `${ALTO * k}px`; m.style.setProperty('--k', k);
  };
  addEventListener('resize', ajustar); window.visualViewport?.addEventListener('resize', ajustar);
  addEventListener('orientationchange', () => setTimeout(ajustar, 250)); ajustar();
  crearControles();
}
arrancar().catch(e => { const p = document.getElementById('error'); p.hidden = false; p.textContent = e.message; });
