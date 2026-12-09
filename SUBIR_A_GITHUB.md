# Cómo publicar el juego en GitHub (sin comandos)

1. Crea cuenta en github.com e inicia sesión.
2. Arriba a la derecha: **+ → New repository**. Nombre, por ejemplo, `mi-rpg`. Déjalo en **Public** (Pages gratis lo exige) y pulsa **Create repository**.
3. En la página del repositorio vacío pulsa **uploading an existing file**.
4. Descomprime el zip y **arrastra TODO el contenido de dentro de la carpeta** (no la carpeta en sí) a la ventana. Debe verse `docs`, `src`, `public`, `index.html`... Espera a que termine y pulsa **Commit changes**.
5. Ve a **Settings → Pages**. En *Source* elige **Deploy from a branch**, rama **main**, carpeta **/docs**, y **Save**.
6. A los 1-2 minutos, la dirección aparece arriba: `https://TU-USUARIO.github.io/mi-rpg/`

Para cambiar textos: edita `public/data/*.json` en GitHub (lápiz) y copia el mismo cambio en `docs/data/*.json`.
(La carpeta `.github` es opcional: publica automáticamente, pero entonces en el paso 5 elige *GitHub Actions*.)
