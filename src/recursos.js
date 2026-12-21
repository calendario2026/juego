/** Punto único de acceso a los gráficos. Todos los PNG de src/assets (también en subcarpetas) se registran por su NOMBRE DE ARCHIVO.
 *  Para sustituir un recurso provisional basta con poner otro PNG con el mismo nombre (ver README, "Cómo sustituir los recursos"):
 *    src/assets/personajes/<id>.png        hoja de 4x4 fotogramas de 48x64 (filas: abajo, izquierda, derecha, arriba), la crea tools/sprites_modelos.py
 *    src/assets/retratos/retrato_<id>.png  retrato del diálogo (y retrato_<id>_<expresion>.png para neutral/feliz/sorpresa/serio/enfado)
 *    src/assets/objetos/obj_*.png          objetos, iconos y efectos
 *    src/assets/*_interior.png             escenarios.
 *    src/assets/fotos/*.png                fotogramas a pantalla oscura (se enlazan en historia.json, "fotogramas"). */
const todos = import.meta.glob('./assets/**/*.{png,webp}', { eager: true, query: '?url', import: 'default' });
export const PNG = Object.fromEntries(Object.entries(todos).map(([ruta, url]) => [ruta.split('/').pop().replace(/\.(png|webp)$/, ''), { url, carpeta: ruta.split('/').slice(-2, -1)[0] }]));
export const url = nombre => PNG[nombre]?.url;
/** Retrato de un personaje con una expresión (si no existe esa expresión, el neutral). */
export const retrato = (clave, expresion) => url(`retrato_${clave}_${expresion}`) ?? url(`retrato_${clave}`);
