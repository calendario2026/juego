import { datosFamilia } from './ui/Viaje.js';
import { prepararMusica } from './systems/Musica.js';
import Phaser from 'phaser';
import './estilo.css';
import { ANCHO, ALTO, ZOOM, VISTA_ALTO_MOVIL } from './config.js';
import { BootScene } from './scenes/BootScene.js';
import { GameScene } from './scenes/GameScene.js';
import { cargarSonidos } from './systems/Sonidos.js';
import { crearControles } from './ui/VirtualControls.js';

async function leer(ruta) {
  if (window.__DATOS__) return window.__DATOS__[ruta]; // versión de un solo archivo
  const r = await fetch(`data/${ruta}.json?v=la-llave-2`, { cache: 'no-store' });
  if (!r.ok) throw new Error(`No se encuentra data/${ruta}.json?v=la-llave-2`);
  try { return await r.json(); } catch (e) { throw new Error(`Error de escritura en data/${ruta}.json: ${e.message}`); }
}
async function arrancar() {
  prepararMusica();
  const [characters, dialogues0, locations, objetivos, historia, dialoguesH] = await Promise.all(['characters', 'dialogues', 'locations', 'objetivos', 'historia', 'historia_dialogos'].map(leer));
  const dialogues = { ...dialogues0, ...dialoguesH };
  datosFamilia({characters,dialogues});
  try { cargarSonidos(await leer('sonidos')); } catch {}   // sonidos.json es opcional
  const maps = Object.fromEntries(await Promise.all(locations.mapas.map(async n => [n, await leer(`maps/${n}`)])));
  const juego = new Phaser.Game({ type: Phaser.AUTO, parent: 'juego', width: ANCHO * ZOOM, height: ALTO * ZOOM, pixelArt: true, backgroundColor: '#000000',
    scale: { mode: Phaser.Scale.NONE }, input: { keyboard: false }, audio: { noAudio: true }, banner: false, scene: [BootScene, GameScene],
    callbacks: { preBoot: g => g.registry.set('datos', { characters, dialogues, locations, objetivos, historia, maps }) } });
  const ajustar = () => {
    const dpr = devicePixelRatio || 1, v = window.visualViewport, cs = getComputedStyle(document.body), m = document.getElementById('marco');
    const w = (v?.width ?? innerWidth) - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
    const h = (v?.height ?? innerHeight) - parseFloat(cs.paddingTop) - parseFloat(cs.paddingBottom);
    if (matchMedia('(pointer: coarse)').matches) {
      // El mundo llega a los bordes. El marco de texto queda dentro del área segura.
      const ancho = v?.width ?? innerWidth, alto = v?.height ?? innerHeight;
      if (w <= 0 || h <= 0) return;
      const densidad = Math.min(dpr, 3, Math.sqrt(3800000 / (ancho * alto)));
      const cw = Math.round(ancho * densidad), ch = Math.round(alto * densidad);
      // Mantener 14 filas visibles incluso cuando Safari cambia la altura disponible.
      juego.camaraMovil = true;
      juego.zoomMundo = ch / VISTA_ALTO_MOVIL;
      m.style.width = w + 'px'; m.style.height = h + 'px';
      // La interfaz conserva su escala independientemente de la distancia de la cámara.
      m.style.setProperty('--k', 2 * Math.max(1, Math.round(ch / 300)) / densidad);
      if (juego.scale.width !== cw || juego.scale.height !== ch) juego.scale.resize(cw, ch);
      return;
    }
    juego.camaraMovil = false;
    juego.zoomMundo = ZOOM;
    if (juego.scale.width !== ANCHO * ZOOM) juego.scale.resize(ANCHO * ZOOM, ALTO * ZOOM);
    const exacto = Math.min(w * dpr / ANCHO, h * dpr / ALTO), entero = Math.floor(exacto);
    // múltiplo entero de píxeles físicos, salvo que desperdicie demasiada pantalla
    const k = (entero >= 1 && entero / exacto > 0.85 ? entero : exacto) / dpr;
    m.style.width = `${ANCHO * k}px`; m.style.height = `${ALTO * k}px`; m.style.setProperty('--k', k);
  };
  let pendiente;
  const programar = () => {
    cancelAnimationFrame(pendiente);
    pendiente = requestAnimationFrame(ajustar);
  };
  addEventListener('resize', programar); window.visualViewport?.addEventListener('resize', programar);
  addEventListener('pageshow', programar);
  addEventListener('orientationchange', () => setTimeout(ajustar, 250)); ajustar();
  crearControles();
}
arrancar().catch(e => { const p = document.getElementById('error'); p.hidden = false; p.textContent = e.message; });
