---
name: hoja
description: Crea y mantiene la hoja de control de marketing en Google Sheets, donde se ven las metas, el plan y el contenido, y donde el dueño aprueba. Úsala para crear la hoja de una marca, actualizar números, agregar piezas, leer o aplicar los comentarios del dueño, registrar una decisión, o cuando pregunten «¿cómo vamos?» o «¿qué espera por mí?».
---

# La hoja de control

> **Raíz del kit:** `${CLAUDE_PLUGIN_ROOT}`. Si no está definida, son dos carpetas arriba de este archivo. `docs/`, `plantillas/` y `scripts/` están ahí; `marca/` está en el proyecto de la marca.

Cómo es por dentro y por qué: `docs/hoja-por-dentro.md`. Léelo antes de crearla o de cambiar su estructura.

## Crearla

1. Revisa en `marca/marca.json` las métricas, las líneas, el embudo y la fecha de la meta. `primera_semana` es un lunes.
2. `uv run --with openpyxl python <raíz>/scripts/crear_hoja.py marca/marca.json control.xlsx`
3. Súbela a Google Drive **con el permiso del dueño** y guarda el enlace en `marca.json`, campo `hoja`.
4. Llena las semanas pasadas que se puedan reconstruir desde la base. Lo que no se sabe queda vacío, nunca en cero.
5. Enséñasela al dueño: qué mirar («Tablero») y dónde decide («Contenido», «Plan»).

Si `hoja` ya tiene un enlace, **esa es la hoja**. No se crea otra ni se vuelve a generar.

## Antes de escribir

1. Lee la pestaña **justo antes**: el dueño comenta y reordena mientras trabajas.
2. Busca la fila por su contenido, no por su número.
3. Escribe solo las celdas que cambian. Nunca una columna entera por posición.
4. Vuelve a leer y compara.

Las fórmulas no se pisan: se escriben los conteos. Sin conector de Google Sheets, dale al dueño los valores listos para pegar y di que no los escribiste.

## Lo que decide el dueño

- **«Contenido», columna «¿Sale?»:** Sí, No o Cambiar. Solo se agenda lo que diga «Sí», leído en ese momento. Un «No» en algo agendado se cancela.
- **«Plan», «Espera tu decisión»:** una pregunta por fila, para cuándo y lo que hay que saber en dos líneas. Al contestar, pasa a «Lo que ya se decidió».
- **«Tu comentario»**, en cualquier pestaña: se lee, se aplica, se guarda en «Qué funciona» si sirve para el futuro, y se borra.

## Cómo se escribe ahí

- Corto y con palabras de todos los días. «De cada 100 que entran, 33 se registran», no «CVR 33 %».
- La fecha del dato y qué le falta, siempre.
- Una cifra de dinero lleva qué incluye y qué no.
- Las piezas se llaman por lo que muestran, no por su código.
- Ningún dato personal ni clave.
