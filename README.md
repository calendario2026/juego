# Mi RPG — entrega 2 (Baeza)

## Jugar
- Para jugar directamente, descomprime el paquete Baeza-GitHub y abre `JUGAR.html` junto a la carpeta `docs`. Con el paquete de fuentes se genera al ejecutar `npm run build` después de instalar las dependencias.
- **Desarrollo** (necesita Node.js): `npm install` la primera vez y después `npm start`.
  La terminal muestra una dirección "Network" para abrirlo desde el móvil en la misma wifi.
- **Publicar en la web:** sube el contenido de `dist/` a cualquier alojamiento estático.

Controles: AWSD o flechitas mover · Shift correr · Intro hablar, leer, abrir y pasar diálogos (E y Espacio también valen) · Escape menú.
En móvil: cruceta de 4 direcciones, A, B, zapatilla (correr, se activa y desactiva) y MENÚ.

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

## Mapa de Baeza (imagen)
Baeza es ahora una imagen (`tools/imagenes_originales/baeza_mapa.png`) ampliada x2 en el juego. Por dónde se puede andar se calcula
por color (calles y plazas sí; tejados, paredes, árboles y jardines no).
- `python3 tools/mapa_baeza.py` copia la imagen al juego y recalcula por dónde se puede andar. Tus cambios en `baeza.json` se conservan.
- `python3 tools/mapa_baeza.py --definir` además vuelve a colocar puertas, personajes y zonas (borra tus cambios en `baeza.json`).
- En `public/data/maps/baeza.json` puedes editar las puertas (`puertas`), los puntos de interés (`puntos`), los personajes (`npcs`) y los
  rótulos (`zonas`). Las cajas `x, y, w, h` están en píxeles del juego (el doble que en la imagen); personajes y zonas, en casillas de 16 px.
- La casa de ella, sus vecinos y los nombres de las plazas son PROVISIONALES: cámbialos cuando decidas qué edificio es cada uno.

## Historia: «Marta Cruz: El misterio de la puerta» (beta, capítulo 1)

Seis misiones jugables de principio a fin: Baeza Gatuna, El hombre que no puede olvidar, Mirar más de cerca, Rogelio Chicharro, La llave de la Catedral y La puerta de Villa Kunterbunt.
Teclas: **J** misiones, **I** inventario, **M** mapa, **N** sonido sí/no (en móvil, todo está en el botón MENÚ).

### Dónde está cada cosa (todo editable, sin tocar código)
- `public/data/historia.json`: misiones, pasos, objetos del inventario y qué personajes/objetos/puntos aparecen en cada mapa según el progreso.
- `public/data/historia_dialogos.json`: todas las conversaciones del guion (se generan con `tools/dialogos_historia.py`, pero puedes editar el JSON a mano).
- `public/data/characters.json`: nombre, color y sprite de cada personaje.

### Cómo sustituir los recursos provisionales por los definitivos
Basta con poner un PNG **con el mismo nombre** (y el mismo tamaño) en la carpeta indicada, y volver a hacer `npm run build`. No hay que tocar diálogos ni misiones.
| Qué | Carpeta / nombre | Tamaño |
|---|---|---|
| Sprite de un personaje (Rogelio, alcalde, portero, loco, cura, manifestantes, vecinos…) | `src/assets/personajes/<id>.png` (ej. `rogelio.png`) | 192x256: 4x4 fotogramas de 48x64 (filas abajo, izquierda, derecha, arriba) |
| Retrato del diálogo | `src/assets/retratos/retrato_<id>.png` | cuadrado (ahora 96x96) |
| Objetos e iconos (sacos, caldero, llave, polvo) | `src/assets/objetos/obj_*.png` | libre |
| Tren turístico | `src/assets/tren_turistico.png` (y su sitio en `historia.json`, `colocacion.baeza.decor`) | 150 px de ancho |
| Interiores (Albacara, laboratorio, Villa Kunterbunt abierta) | `src/assets/albacara_interior.png`, `laboratorio_interior.png`, `casa_parque_abierta.png` | libre (si cambias el dibujo, rehaz la máscara con `tools/laboratorio.py` / `tools/albacara.py`) |
| Fotogramas a pantalla oscura (manifestación, marcha, patio con polvo, puerta abierta) | `src/assets/fotos/*.png` y la lista `fotogramas` de `historia.json` (cada uno puede llevar imagen y texto) | libre |
| Sonidos | `src/systems/Sonidos.js` (tabla `ARCHIVOS`: nombre → archivo .mp3/.ogg) | – |
Los sprites, retratos, sacos, tren y fotogramas salen de TUS modelos con `python3 tools/sprites_modelos.py` (necesita tus imágenes originales en `tools/imagenes_originales/modelos/`; si ya los has sustituido a mano, no lo ejecutes: los pisaría).
Los fotogramas con la pantalla oscura (`foto:NOMBRE`) se hacen con sprites del juego (`tools/sprites_modelos.py`). Para editar sonidos y diálogos lee `COMO_EDITAR.md`.
Marta usa su propio sprite (`protagonista.png`) y su retrato `retrato_marta*.png`.

Nota v14: las 4 chicas del Albacara salen de `tools/chicas_albacara.py` (a partir de `tools/imagenes_originales/chicas_albacara.png`). No lo ejecutes si reemplazas sus imágenes a mano.

Nota v15: `tools/caldero.py` recorta el caldero de tu modelo; el edificio derrumbado es `src/assets/baeza_ruinas_parche.png` (el trozo de tu mapa con ruinas, pegado sobre el mapa normal).
