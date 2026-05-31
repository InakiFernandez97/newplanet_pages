## Estructura del proyecto y partials

Este repositorio contiene un sitio estático. Añadí una utilidad pequeña
para extraer y unificar el `header` y el `footer` en `partials/` y para
generar una carpeta `dist/` con la salida unificada para pruebas locales.

Archivos añadidos:

- `partials/header.html` — header (banner) extraído de `index.html`.
- `partials/footer.html` — footer extraído de `index.html`.
- `scripts/unify_layout.py` — script que crea un backup, extrae los partials y genera `dist/`.
- `.gitignore` — ignora `dist/` y posibles carpetas `backup_*`.

Flujo recomendado:

1. Crear una rama para los cambios (por ejemplo `restructure/layout`).
2. Ejecutar `python scripts/unify_layout.py` para generar `dist/` localmente y revisar cambios.
3. Ajustar los archivos en `partials/` si es necesario.
4. Hacer commit y abrir un Pull Request desde la rama.

Nota: he limpiado el repositorio de duplicados y organizado los assets.
Si prefieres mantener `dist/` en el repositorio para despliegues estáticos, lo
podemos añadir explícitamente, pero por convención lo dejamos fuera y se
genera en CI o localmente.
