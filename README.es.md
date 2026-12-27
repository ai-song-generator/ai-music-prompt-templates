[English](README.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [Español](README.es.md)

# Plantillas de prompts para crear música con IA

Songbounce reúne **40 propuestas originales en inglés**, 22 con voz y 18 instrumentales. Cada ficha incluye un objetivo musical, dos versiones del prompt, una estructura sugerida y consejos para ajustar el arreglo. Puedes copiarlas directamente o buscar y exportar los datos sin conexión.

[Ver las 40 fichas](examples/try.md) · [Entrada de un pódcast](examples/try.md#template-jazz-podcast) · [Dúo de folk](examples/try.md#template-folk-duet) · [Bucle para un videojuego](examples/try.md#template-cozy-game)

[Seis comparaciones de escucha (en inglés)](guides/six-comparisons.md) · Prepara sin conexión 12 entradas y una hoja en blanco con códigos aleatorios. No se genera audio.

## ¿En qué estrofa entra el shaker?

Prueba el [folk acústico a 92 BPM](examples/try.md#template-acoustic-folk). Las dos versiones conservan el punteo de guitarra, el contrabajo y las armonías vocales del último estribillo. Solo cambia cuándo entra el shaker.

- En la **versión A** entra en la segunda estrofa. Escucha si esa entrada ayuda a señalar un giro en la historia.
- En la **versión B** acompaña a la voz desde la primera estrofa. Fíjate en el ritmo de la primera frase. Si cuesta distinguir el shaker, prueba con `dry shaker on the offbeats` para oírlo a contratiempo entre las notas de la guitarra.

Selecciona el título en el índice para comparar las dos versiones. Elige **A** o **B** en la columna **Open draft** para abrir la propuesta correspondiente como borrador editable en Songbounce. Abrir el enlace no genera audio. Antes de generar, inicia sesión y comprueba el coste en créditos. Evita incluir letras privadas en los enlaces que compartas.

## Busca sin conexión

[Descarga el archivo ZIP](https://github.com/ai-song-generator/ai-music-prompt-templates/archive/refs/heads/main.zip), descomprímelo y ejecuta estos comandos desde la carpeta que contiene `catalog.py`. Solo necesitas Python 3.9 o posterior. La búsqueda y la exportación funcionan sin cuenta, clave de API ni paquetes adicionales.

```sh
python3 catalog.py find --query "dúo de folk"
python3 catalog.py find --query "piano emotivo" --voice instrumental
python3 catalog.py find --query "pódcast" --id jazz-podcast
python3 catalog.py find --bpm 84 --voice instrumental
python3 catalog.py find --similar-to jazz-podcast
```

- `--query` admite términos en español, chino, japonés e inglés. Prueba `pódcast` o `podcast`. Los alias disponibles varían según la ficha y los prompts están en inglés. Para ver solo piezas instrumentales, añade `--voice instrumental`. Para buscar canciones con voz, usa `--voice vocal`.
- `--bpm 84` selecciona los intervalos de tempo que incluyen 84. El jazz para pódcast aparece porque su intervalo es de 80 a 100 BPM. El prompt conserva los 88 BPM originales.
- `--similar-to` busca entre las demás fichas de la misma categoría (con voz o instrumentales). Compara los intervalos de tempo, los instrumentos y el ambiente para proponer hasta tres coincidencias.
- Puedes combinar `--query` con `--id` para comprobar si una ficha concreta coincide con la búsqueda. Ninguna de estas dos opciones se puede combinar con `--similar-to`. Si no hay resultados, quita el filtro de tempo o cambia `--use` por `--query` para buscar en más campos.

## Copia los campos del editor o prepara una letra

```sh
python3 catalog.py find --id pop --format editor
python3 catalog.py find --id acoustic-folk --format editor --variation b
python3 catalog.py find --id acoustic-folk --variation b --format url
python3 catalog.py find --id acoustic-folk --format outline
```

`editor` muestra por separado **Idea**, **Styles**, **Title** y el estado de **Instrumental**. En la [ficha de pop](examples/try.md#template-pop), pegar el estilo en su propio campo permite respetar el límite de 200 caracteres de Idea. Usa `--format copy` para obtener el prompt completo o `--format url` para copiar el enlace al borrador. Los tres formatos usan A por defecto. Añade `--variation b` para obtener B.

Para `outline`, elige una sola ficha con voz. Escribe tus versos debajo de etiquetas como `[Verse 1]` y `[Chorus]`, con una línea en blanco entre secciones. Marca la introducción sin voz como `[Instrumental Intro]`. Las secciones vocales vacías generan avisos al revisar la letra. Para letras en español, usa `--structure-only` en [Lyric Structure Tools](https://github.com/ai-song-generator/lyric-structure-tools). Las fichas instrumentales muestran la estructura al principio.

## Datos y alcance

[Catálogo en JSON](dist/catalog.json) · [JSON Schema](dist/catalog.schema.json) · [JSONL](dist/prompts.jsonl) · [CSV](dist/prompts.csv) · [Ejemplos de lectura](guides/data.md)

Para integrar el catálogo en tu aplicación, busca cada ficha por su `id`. El texto de A está en `editor.prompt` y el de B en `variation`. Usa el catálogo completo si necesitas ambas propuestas y los motivos del cambio. La salida de `find --format json` conserva el formato de búsqueda anterior.

El repositorio incluye propuestas escritas y [pruebas de escucha para realizar por tu cuenta](guides/listening.md). No contiene audio generado ni puntuaciones de escucha. El tempo, la instrumentación y la estructura pueden variar según el generador y la configuración.

[Guía de redacción](guides/prompt-writing-guide.md) · [Cómo contribuir](CONTRIBUTING.md) · [Licencia MIT](LICENSE)
