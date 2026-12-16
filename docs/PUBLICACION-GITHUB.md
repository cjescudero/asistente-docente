# Preparación de GitHub

Destino elegido por el propietario:
[https://github.com/cjescudero/asistente-docente](https://github.com/cjescudero/asistente-docente).
Contenido propio bajo [MIT](../LICENSE); terceros en [NOTICE](../NOTICE.md).
No se publica nada al instalar, validar ni construir este proyecto.

La distribución acordada utiliza los marketplaces de este repositorio.
**No se publicará en los directorios públicos de ChatGPT ni de Claude.**
Una release de GitHub es una entrega de código y paquetes; no incorpora el
plugin a las cuentas del profesorado. La [guía de instalación](INSTALACION.md)
explica la importación del marketplace y la instalación posterior.

## Fuente que se debe subir

La raíz del repositorio debe ser la carpeta `asistente-docente`, con `README.md`,
`plugin.json`, `skills/`, `scripts/`, `.github/`, `.agents/`, `.claude-plugin/` y
`.codex-plugin/` directamente dentro. No subir el workspace de plugins completo.
El ZIP `*-source.zip` preparado por el proyecto reúne esa fuente con una única
carpeta envolvente. Incluye archivos ocultos necesarios para los catálogos y CI.

En un clon local del repositorio de destino, copiar esa fuente, revisar los
cambios y crear el commit. Si el remoto ya tiene contenido, integrarlo sin
sobrescribirlo ni forzar la historia. La creación del repositorio, el push y su
visibilidad son acciones posteriores que debe autorizar el propietario.

## Validación y paquetes

Preparar dependencias con `python scripts/setup_environment.py --dev`. Usando
el Python de ese entorno:

```sh
python scripts/sync_manifests.py --check
python scripts/validate_plugin.py --public
python -m unittest discover -s tests -v
python scripts/build_release.py --source
```

La opción `--public` comprueba licencia y URL para distribuir el código
públicamente en GitHub. No solicita una publicación en directorios de plugins
ni certifica que el remoto se pueda instalar desde una cuenta concreta.
La carpeta `release/` incluye dos ZIP de plugin, uno de fuente, la guía
independiente `ayuda-visual.html` y sus huellas. Los paquetes de plugin no llevan catálogos. Se excluyen entornos, cachés, archivos
`.env`, claves privadas habituales y ZIP anteriores. Esa exclusión no sustituye
revisar los archivos antes de un commit. No incluir materiales o datos de cursos.

La automatización de GitHub comprueba Linux, Windows y macOS y construye los
paquetes como artefactos; no publica releases. Para una release, etiquetar la
versión que coincide con `plugin.json`, adjuntar los tres ZIP, `ayuda-visual.html` y los ficheros
`SHA256SUMS` y `SOURCE-SHA256SUMS`, y usar el historial como notas. Publicar cuando
se hayan revisado los artefactos y las pruebas del anfitrión de destino.

El enlace de descarga de ambos README depende del nombre estable de la guía.
Si se modifica, probar `python tests/check_help_browser.py` con Chromium local y
verificar que el HTML publicado coincide con el de ambos paquetes.

## Mantenimiento y verificación real

`plugin.json` es la fuente única de identidad, versión, licencia y presentación.
Tras editarlo, ejecutar `python scripts/sync_manifests.py`, revisar los cuatro
archivos generados y guardarlos junto a la fuente. Los catálogos usan rutas
relativas, por lo que también sirven desde un clon o fork.

Comprobar los pasos de [instalación](INSTALACION.md) desde una copia limpia del
repositorio ya público y una cuenta de cada anfitrión. Registrar esos resultados
por separado de las pruebas locales. Si cambia el formato de un anfitrión,
actualizar su adaptador y la documentación, manteniendo las skills compartidas.

Configurar en GitHub la descripción, los temas docentes y los canales de issues.
Activar los avisos privados de seguridad si se ofrece ese canal. No se afirma
ninguna de estas configuraciones remotas hasta verificarla.

## Presentación en Zenodo

En las citas, insignias, notas de publicación y comunicaciones, enlazar únicamente
el [DOI permanente del proyecto](https://doi.org/10.5281/zenodo.23454378).

`.zenodo.json` mantiene título, descripción, autoría, licencia y enlaces para las
releases archivadas por la integración de GitHub. No fija DOI, fecha ni versión:
se dejan a la integración. No crear depósitos independientes para estas releases.
Editar este archivo no actualiza retroactivamente registros publicados; comprobar
el nuevo registro tras publicar la release y distinguir publicación en GitHub de
archivado confirmado en Zenodo. Si se añade CITATION.cff, Zenodo da prioridad a
.zenodo.json; mantener coherentes ambas fuentes.
