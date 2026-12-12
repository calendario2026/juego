const FILA = { down: 0, left: 1, right: 2, up: 3 };
export const VEC = { down: [0, 1], up: [0, -1], left: [-1, 0], right: [1, 0] };
export function crearAnimaciones(scene, clave) {
  for (const [d, f] of Object.entries(FILA)) if (!scene.anims.exists(`${clave}-${d}`))
    scene.anims.create({ key: `${clave}-${d}`, frames: scene.anims.generateFrameNumbers(clave, { start: f * 4, end: f * 4 + 3 }), frameRate: 8, repeat: -1 });
}
export class Personaje {
  constructor(scene, clave, x, y, mirar = 'down', escala = 1) {
    this.clave = clave; this.x = x; this.y = y; this.mirar = mirar;
    crearAnimaciones(scene, clave);
    this.sprite = scene.add.sprite(x, y, clave, 0).setOrigin(0.5, 31 / 32).setScale(escala);
    this.pintar(false);
  }
  pintar(andando) {
    this.sprite.setPosition(Math.round(this.x), Math.round(this.y)).setDepth(this.y);
    if (andando) this.sprite.anims.play(`${this.clave}-${this.mirar}`, true);
    else { this.sprite.anims.stop(); this.sprite.setFrame(FILA[this.mirar] * 4); }
  }
}
