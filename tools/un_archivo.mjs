// Mete los datos JSON dentro de dist-single/index.html y crea JUGAR.html (se abre con doble clic).
import fs from 'node:fs';
const leer = r => JSON.parse(fs.readFileSync(`public/data/${r}.json`, 'utf8'));
const datos = {};
for (const r of ['characters', 'dialogues', 'locations', 'objetivos', 'historia', 'historia_dialogos', 'sonidos']) datos[r] = leer(r);
for (const m of datos.locations.mapas) datos[`maps/${m}`] = leer(`maps/${m}`);
const html = fs.readFileSync('dist-single/index.html', 'utf8');
const s = `<script>window.__DATOS__=${JSON.stringify(datos).replaceAll('<', '\\u003c')}</script>`;
fs.writeFileSync('JUGAR.html', html.replace('<head>', () => '<head>' + s));
console.log('Creado JUGAR.html');
