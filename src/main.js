import Phaser from 'phaser';
import './estilo.css';
import { ANCHO, ALTO, ZOOM } from './config.js';
import { BootScene } from './scenes/BootScene.js';
import { GameScene } from './scenes/GameScene.js';
import { crearControles } from './ui/VirtualControls.js';

async function leer(ruta) {
  if (window.__DATOS__) return window.__DATOS__[ruta]; // versión de un solo archivo
  const r = await fetch(`data/${ruta}.json`, { cache: 'no-store' });
  if (!r.ok) throw new Error(`No se encuentra data/${ruta}.json`);
  try { return await r.json(); } catch (e) { throw new Error(`Error de escritura en data/${ruta}.json: ${e.message}`); }
}
async function arrancar() {
  const [characters, dialogues, locations] = await Promise.all(['characters', 'dialogues', 'locations'].map(leer));
  const maps = Object.fromEntries(await Promise.all(locations.mapas.map(async n => [n, await leer(`maps/${n}`)])));
  const juego = new Phaser.Game({ type: Phaser.AUTO, parent: 'juego', width: ANCHO * ZOOM, height: ALTO * ZOOM, pixelArt: true, backgroundColor: '#241724',
    scale: { mode: Phaser.Scale.NONE }, input: { keyboard: false }, audio: { noAudio: true }, banner: false, scene: [BootScene, GameScene],
    callbacks: { preBoot: g => g.registry.set('datos', { characters, dialogues, locations, maps }) } });
  const ajustar = () => {
    const dpr = devicePixelRatio || 1, v = window.visualViewport, w = v?.width ?? innerWidth, h = v?.height ?? innerHeight;
    const exacto = Math.min(w * dpr / ANCHO, h * dpr / ALTO), entero = Math.floor(exacto);
    // múltiplo entero de píxeles físicos, salvo que desperdicie demasiada pantalla
    const k = (entero >= 1 && entero / exacto > 0.85 ? entero : exacto) / dpr;
    const m = document.getElementById('marco');
    m.style.width = `${ANCHO * k}px`; m.style.height = `${ALTO * k}px`; m.style.setProperty('--k', k);
  };
  addEventListener('resize', ajustar); window.visualViewport?.addEventListener('resize', ajustar);
  addEventListener('orientationchange', () => setTimeout(ajustar, 250)); ajustar();
  crearControles();
}
arrancar().catch(e => { const p = document.getElementById('error'); p.hidden = false; p.textContent = e.message; });
