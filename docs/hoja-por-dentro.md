# La hoja de control por dentro

Una sola hoja de Google. El dueño la abre y en diez segundos sabe cómo vamos y qué se espera de él. Se crea con
`scripts/crear_hoja.py` a partir de `marca/marca.json`.

## Las doce pestañas, de lo general al detalle

| Pestaña | Qué responde | Quién escribe | Cuándo |
|---|---|---|---|
| **Tablero** | ¿Vamos a llegar? ¿Ganamos plata? | Se calcula sola | — |
| **Embudo** | ¿De dónde vienen y dónde se caen? | Quien opera | Cada lunes |
| **Impacto** | ¿Lo que cambiamos movió algo o fue azar? | Quien opera | Al publicar un cambio y en su fecha de lectura |
| **Mediciones** | ¿Qué hay que volver a mirar y qué día? | Quien opera | Al publicar algo que se mide; se revisa cada mañana |
| **Por línea** | ¿Cómo va cada producto contra sí mismo? | Quien opera | Cada lunes |
| **Día a día** | ¿Qué pasó ayer? | Quien opera | Cada mañana |
| **Semanas** | La historia, semana por semana | Quien opera | Cada lunes |
| **Plan** | Qué espera decisión, qué se hace, qué se prueba, qué se decidió | Los dos | Cuando cambia |
| **Contenido** | ¿Sale esta pieza? | El dueño marca «¿Sale?» | Antes de agendar |
| **Qué funciona** | Qué repetir, qué no y qué ya sabemos | Los dos | Con cada lectura y cada comentario |
| **Piezas** | Cada anuncio y cada publicación: dónde se cae la gente | Quien opera; el dueño comenta | Cada mañana |
| **Cómo se mide** | ¿Qué significa cada número? | Sale de la ficha | Cuando cambia una definición |

No se agregan pestañas sin que el dueño las pida: las hipótesis y las decisiones son secciones de «Plan», y lo aprendido, de
«Qué funciona».

## Cómo se calcula el Tablero

- **Hoy** son los últimos 7 días completos: la última fila llena de «Día a día». Así se compara con una meta semanal cualquier día.
- **Hace 7 días** es la misma cuenta, siete días antes.
- **Al paso de hoy** supone que todo sigue como en las dos últimas semanas: es el promedio de las dos columnas anteriores. No es una predicción.
- **¿Llegamos?** «Sí» si pasa la meta por 5 % o más; «Justo» si la alcanza sin margen; «Casi» si queda a menos de 10 %; «No» si queda más lejos. En un
  coste va al revés: menos es mejor.

**Personas distintas no se suman.** Quien compró el lunes y el jueves es una persona, no dos. Por eso «Día a día» tiene dos bloques:
«Los últimos 7 días», contado en la base sobre los siete días juntos, y «Ese día».

## Las metas

Cada meta lleva **quién la puso** y **de dónde sale**, en palabras: «de cada 100 que se registran, 22 prueban; para 450 hacen falta
2.000». Se trabajan hacia atrás desde el número que manda:

1. ¿Cuántos clientes que repiten hacen falta?
2. ¿Qué parte repite hoy? Con eso salen los activos.
3. ¿Cuántos nuevos reponen a los que se van?
4. ¿Cuántas altas hacen falta para esos nuevos?
5. ¿Cuánto se puede pagar por cada uno sin perder?

Una meta sin dato detrás se marca como «propuesta» y no se pinta de verde.

## Cómo escribir sin pisar al dueño

El dueño comenta y reordena mientras se trabaja. Escribir una columna entera por posición ya dejó enlaces en la fila equivocada.

1. Leer la pestaña justo antes de escribir.
2. Buscar la fila por su contenido (día, hora y texto), nunca por su número.
3. Escribir solo las celdas que cambian.
4. Volver a leer y comparar.

Además:

- Lo que calcula una fórmula no se pega como número. Los conteos se escriben; los porcentajes salen solos.
- Un texto como «6 feb» se guarda como texto: la hoja lo convierte en fecha.
- Cuando se aplica un comentario del dueño, se borra. Lo pendiente se queda.
- Su comentario puede estar en otra columna de la esperada: se leen todas.
- «Contenido» va en orden de día y hora. Al mover una pieza, se reordena.
- **Azul** es un dato traído; **negro**, uno calculado.
- **Ningún dato personal**: ni nombres de clientes, ni correos, ni claves. Solo conteos.

## Mejoras que se ponen ya en Google Sheets

El archivo se crea para que funcione igual en Excel y en Google, así que no trae funciones propias de Google. Una vez subido:

| Dónde | Fórmula (en una hoja en español, con `;`) |
|---|---|
| «Tablero», columna «Cómo viene» | `=SPARKLINE('Día a día'!B6:B400)` |
| «Embudo», columna «Cuántos quedan» | `=SPARKLINE(B6;{"charttype"\"bar";"max"\$B$6})` |
| «Piezas», columna «Curva» | `=SPARKLINE({56;22;13;7})` con los porcentajes de esa pieza |

En una hoja configurada en inglés, los separadores son `,` entre argumentos y entre columnas de la matriz.

## Subirla a Google

1. `uv run --with openpyxl python scripts/crear_hoja.py marca/marca.json control.xlsx`
2. En Google Drive: Nuevo → Subir archivo → abrir con Hojas de cálculo → Archivo → Guardar como hoja de Google. Con el conector de
   Google Drive, `create_file` la convierte sola.
3. Guardar el enlace en `marca/marca.json`, campo `hoja`.

Desde ahí **manda la hoja de Google**: no se vuelve a generar, porque borraría lo que escribió el dueño.
