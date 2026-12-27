# Tech Fix Desk

Sitio estático publicado con GitHub Pages en https://techfixdesk.github.io

## Editar

Los archivos HTML se generan. No los edites a mano: se sobrescriben.

- Guías: `_src/guides-*.txt` (el formato se explica al principio de `_src/build.py`)
- Plantilla y páginas fijas: `_src/build.py`
- Estilos y scripts: `assets/`. Al cambiarlos, sube el número `?v=` en `_src/build.py`.

Para generar el sitio, con Python 3.12 o posterior y sin instalar nada más:

    python _src/build.py

El comando falla si hay enlaces internos rotos o guías incompletas. Al cambiar contenido, actualiza la fecha `UPDATED`.

## Pendiente

- AdSense: cuando aprueben el sitio, pon en `ads.txt` la línea que da Google, añade el código de anuncios a la plantilla y activa el mensaje de consentimiento para Europa. Revisa después `privacy.html`.
