import Phaser from 'phaser';
const png = import.meta.glob('../assets/*.png', { eager: true, query: '?url', import: 'default' });
export class BootScene extends Phaser.Scene {
  constructor() { super('boot'); }
  preload() {
    const hojas = this.registry.get('datos').characters;
    const sprites = new Set(Object.values(hojas).map(c => c.sprite).filter(Boolean));
    for (const [ruta, url] of Object.entries(png)) {
      const n = ruta.split('/').pop().replace('.png', '');
      if (sprites.has(n)) this.load.spritesheet(n, url, { frameWidth: 24, frameHeight: 32 });
      else this.load.image(n, url);
    }
  }
  create() { this.scene.start('juego'); }
}
