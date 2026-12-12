import Phaser from 'phaser';
const png = import.meta.glob('../assets/*.png', { eager: true, query: '?url', import: 'default' });
export class BootScene extends Phaser.Scene {
  constructor() { super('boot'); }
  preload() {
    const hojas = this.registry.get('datos').characters;
    const sprites = new Map(Object.values(hojas).filter(c => c.sprite).map(c => [c.sprite, c.fotograma ?? [24, 32]]));
    for (const [ruta, url] of Object.entries(png)) {
      const n = ruta.split('/').pop().replace('.png', '');
      if (sprites.has(n)) { const [frameWidth, frameHeight] = sprites.get(n); this.load.spritesheet(n, url, { frameWidth, frameHeight }); }
      else this.load.image(n, url);
    }
  }
  create() { this.scene.start('juego'); }
}
