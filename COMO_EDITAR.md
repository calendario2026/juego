# Cómo editar sonidos y diálogos

## Sonidos
1. Consigue tu sonido en **.mp3 u .ogg** (por ejemplo `llave.mp3`).
2. Súbelo a la carpeta `public/sonidos/` (en GitHub: `docs/sonidos/` para que se vea ya en la web).
3. Abre `data/sonidos.json` (en GitHub: `docs/data/sonidos.json`, lápiz de editar) y escribe la ruta entre las comillas:

   `"llave": "sonidos/llave.mp3"`

   Si lo dejas vacío (`""`) suena el sonido de prueba del juego.
4. Nombres de sonidos: `llave` (abrir la puerta de Villa), `nueva` (misión nueva), `completada` (misión completada), `capitulo` (fin del capítulo),
   `recoger` (coger un objeto), `error`, `chispa`, `burbuja`, `misterio`, `click`.
5. Para usar un sonido en otro momento de la historia, en un diálogo o acción de `historia.json` puedes poner el evento `sonido:NOMBRE`
   (ejemplo: `"evento": "sonido:llave"`).

## Diálogos
Todos los diálogos de la historia están en `data/historia_dialogos.json` (en GitHub: `docs/data/historia_dialogos.json`; pulsa el lápiz, edita y "Commit changes").
Cada conversación tiene un nombre (por ejemplo `"h_rog_1"`) y una lista de frases:

    {"quien": "rogelio", "texto": "Hola Marta.", "expresion": "feliz"}

- `quien`: quién habla (`protagonista`, `rogelio`, `alcalde`, `loco`, `sacerdote`...). Si no hay `quien` es narrador.
- `texto`: lo que dice. Solo cambia lo que hay entre comillas, y no borres comas ni comillas.
- `expresion` (opcional): `feliz`, `serio`, `enfado`, `sorpresa`.
- `evento` (opcional): lo que pasa al terminar esa frase. No lo toques si no sabes lo que hace.

Cuidado: si cambias a mano `docs/data/historia_dialogos.json` y luego me pides una versión nueva, la nueva puede sobrescribir tus cambios. Pásame antes lo que hayas cambiado.

## Sonido de la explosión
La pantalla se pone en negro unos 3,6 segundos mientras suena `explosion`. Haz tu sonido de unos 4 segundos, súbelo a `docs/sonidos/explosion.mp3` y escribe en `docs/data/sonidos.json`: `"explosion": "sonidos/explosion.mp3"`.
Si quieres cambiar cuánto dura el negro, está en `docs/data/historia.json`, en `"ajustes": {"explosionNegroMs": 3600}` (milisegundos).
