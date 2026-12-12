# Mi RPG — entrega 2 (Baeza)

## Jugar
- **La forma fácil:** doble clic en `JUGAR.html`.
- **Desarrollo** (necesita Node.js): `npm install` la primera vez y después `npm start`.
  La terminal muestra una dirección "Network" para abrirlo desde el móvil en la misma wifi.
- **Publicar en la web:** sube el contenido de `dist/` a cualquier alojamiento estático.

Controles: AWSD o flechitas mover · Shift correr · Intro hablar, leer, abrir y pasar diálogos (E y Espacio también valen) · Escape menú.
En móvil: joystick, A, B, zapatilla (correr, se activa y desactiva) y MENÚ.

## Personalizar
Edita con el Bloc de notas los archivos de `public/data/` (en una web publicada: `dist/data/`).
| Quiero cambiar... | Archivo |
|---|---|
| Nombres y velocidad | `characters.json` |
| Conversaciones y preguntas con opciones | `dialogues.json` |
| Punto de inicio y lista de mapas | `locations.json` |
| Casas, puertas, objetos y personajes de cada mapa | `maps/*.json` |

Ejemplo (no borres comillas ni comas):

    "vecina": [ { "nombre": "Carmen", "texto": "¡Hola, {protagonista}!" } ]

Para añadir un NPC, copia una línea de "npcs" en un mapa y cambia `x`, `y`, `dialogo` y `movimiento`
(`quieto`, `girar` o `pasear` con `radio`).

`JUGAR.html` lleva una copia de los datos: tras editar, ejecuta `npm run build` para regenerarlo.
Con `npm start` basta con recargar la página.

## Sustituir gráficos
Los PNG están en `src/assets/`. Personajes: 96×128, fotogramas de 24×32; columnas: quieto, paso A,
quieto, paso B; filas: abajo, izquierda, derecha, arriba; fondo transparente.
La protagonista usa el doble de detalle: 192×256, fotogramas de 48×64 (`fotograma` y `escala` en `characters.json`).
`python3 tools/generar_graficos.py` regenera los provisionales y **sobrescribe** esos archivos.

## Estructura
`src/scenes` escenas · `src/systems` entrada, colisiones, guardado · `src/entities` personajes ·
`src/ui` diálogos, menú, controles · `public/data` contenido · `tests` pruebas (`npm test` tras `npm run build`).

Diferencias con la estructura propuesta: mapas en JSON de texto (sin Tiled) y diálogos y menús en HTML
para que el texto se lea nítido en móvil.

## Estado
**Baeza:** Plaza del Pópulo (Casa del Pópulo, Fuente de los Leones, Puerta de Jaén y Arco de Villalar), Plaza de la
Constitución (soportales, Torre de los Aliatares), Ayuntamiento, Antigua Universidad, Seminario, Palacio de
Jabalquinto, Plaza de Santa María con fuente y catedral (con interior), estatua de Machado, Paseo de las Murallas,
olivar y parada del autobús azul. Son interpretaciones originales y la distribución está comprimida, no es un plano real.

**Probado en Chromium:** movimiento, correr con Shift y con el botón móvil, Intro, puertas, catedral, diálogos,
guardado, alcance a pie de todas las puertas, monumentos y personajes, y controles táctiles en móvil emulado.

**Sin comprobar:** teléfonos físicos, Safari/iOS y Firefox.

**Pendiente:** más interiores, Linares, Granada, mundo literario y portal, inventario, misiones, guardianes, viaje
en autobús, examen, final, créditos, audio y personajes basados en fotos. La aventura aún no se puede completar.

Las partidas guardadas en la entrega 1 no sirven en esta (el mapa ha cambiado).
