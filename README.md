# Tech Fixes - despliegue en GitHub Pages

## 1. Crear el repositorio
1. Entra a github.com y crea una cuenta si no tienes.
2. Crea un repositorio público llamado exactamente `tunombre.github.io` (sustituye `tunombre` por tu usuario de GitHub).
3. Sube todos los archivos de esta carpeta a la raíz del repositorio (no dentro de una subcarpeta).

## 2. Activar GitHub Pages
1. En el repositorio: Settings > Pages.
2. Source: "Deploy from a branch". Branch: `main`, carpeta `/ (root)`. Guarda.
3. En uno o dos minutos el sitio estará en `https://tunombre.github.io`.

## 3. Ajustar los archivos
- Reemplaza `tunombre` en `robots.txt` por tu usuario.
- Reemplaza `[TU NOMBRE]`, `[tu-email]`, `[DATE]` y `[ROLE OR EXPERIENCE...]` en las páginas.
- Revisa `privacidad.html`, `cookies.html` y `terminos.html` con un profesional.

## 4. Google Search Console
1. Entra a search.google.com/search-console y añade la propiedad `https://tunombre.github.io`.
2. Verifica con el método de etiqueta HTML o archivo.
3. Envía `https://tunombre.github.io/sitemap.xml`. Hay que crear ese archivo cuando tengas artículos (puedo generarlo).

## 5. AdSense
- Solicita AdSense con tu URL. Necesitas contenido original y las páginas legales.
- Cuando te aprueben, pega la línea de `ads.txt` que te da Google en ese archivo.
- Pega el bloque de código de anuncio donde está el comentario `ad-slot`.
- Para visitantes de UE y UK, configura un consentimiento de cookies (CMP) en AdSense antes de activar anuncios.

## Notas
- Los artículos marcados como "Draft" o "pending test" deben probarse antes de publicarse.
- Para añadir un artículo: copia `windows/printer-offline-windows-11.html`, cambia el contenido y enlázalo en la página de categoría y en `index.html`.
