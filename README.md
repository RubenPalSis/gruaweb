# PL Grúas — web

Web estática (HTML + CSS, sin dependencias) para el servicio de grúa 24h en Barcelona.
Publicada con GitHub Pages desde la rama `main`.

## Editar y regenerar
1. Cambia la CONFIGURACIÓN en `build.py` (dominio, teléfono, servicios, zonas…).
2. Ejecuta `python3 build.py` y `python3 tests/check_site.py` con Python 3.12 o posterior, y sube los cambios (`git add -A && git commit && git push`).

No edites los `.html` a mano: `build.py` los sobrescribe.

## Idiomas
La web se genera en español (raíz, por defecto), catalán (`/ca/`) e inglés (`/en/`). Se cambia con la bandera de arriba a la derecha.
Los textos traducibles de `build.py` se escriben como `L("español", "català", "english")`: al añadir o cambiar un texto, rellena los tres.

## Dominio propio
1. En `build.py`, pon tu dominio en `SITE` y ejecuta `python3 build.py`.
2. GitHub → Settings → Pages → Custom domain: escribe tu dominio y activa "Enforce HTTPS".
3. En tu proveedor de DNS: registro `CNAME` de `www` → `rubenpalsis.github.io`, y registros `A` del dominio raíz →
   185.199.108.153, 185.199.109.153, 185.199.110.153, 185.199.111.153.

## Comprobar antes de publicar

- `python3 -m http.server 8000`: abre http://localhost:8000/ y prueba tamaños de móvil y escritorio.
- `python3 tests/check_site.py`: valida las rutas locales, enlaces y anclas, los teléfonos, las alternativas entre idiomas y la coincidencia entre preguntas visibles y datos estructurados.
- GitHub Actions regenera y valida la web en cada PR y push a `main`. El flujo de publicación de Pages sigue siendo desde `main`.
- El mapa no se carga hasta que se pulsa su enlace. No añadas un marcador que sugiera atención presencial ni publiques fotos de terceros o copias de reseñas sin permiso.
