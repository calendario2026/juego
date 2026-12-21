// Genera el acceso local. El audio sigue separado para mantener cada archivo por debajo de 25 MB.
import fs from 'node:fs';
const leer = r => JSON.parse(fs.readFileSync(`public/data/${r}.json`, 'utf8'));
const datos = {};
for (const r of ['characters','dialogues','locations','objetivos','historia','historia_dialogos','sonidos']) datos[r]=leer(r);
for (const m of datos.locations.mapas) datos[`maps/${m}`]=leer(`maps/${m}`);
const html=fs.readFileSync('dist-single/index.html','utf8');
const s=`<script>window.__AUDIO__="./docs/sonidos/";window.__DATOS__=${JSON.stringify(datos).replaceAll('<','\\u003c')}</script>`;
const salida=html.replace('<head>',()=>'<head>'+s);
if (Buffer.byteLength(salida)>=25000000) throw Error('JUGAR.html supera 25 MB');
fs.writeFileSync('JUGAR.html',salida);
if (fs.existsSync('dist/index.html')) fs.cpSync('dist','docs',{recursive:true});
