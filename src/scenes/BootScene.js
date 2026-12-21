import Phaser from 'phaser';
import { PNG } from '../recursos.js';
export class BootScene extends Phaser.Scene {
  constructor() { super('boot'); }
  preload() {
    const hojas = this.registry.get('datos').characters;
    const sprites = new Map(Object.values(hojas).filter(c => c.sprite).map(c => [c.sprite, c.fotograma ?? [24, 32]]));
    for (const [n, { url, carpeta }] of Object.entries(PNG)) {
      if (!['cap_sLucia','cap_sMohamed','cap_lucia','cap_mohamed'].includes(n) && (carpeta === 'retratos' || carpeta === 'fotos')) continue;   // retratos y fotogramas los usa el HTML, no Phaser
      if (sprites.has(n)) { const [frameWidth, frameHeight] = sprites.get(n); this.load.spritesheet(n, url, { frameWidth, frameHeight }); }
      else this.load.image(n, url);
    }
  }
  create() { this.scene.start('juego'); }
}
