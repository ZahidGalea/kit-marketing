---
name: rutina
description: Opera el marketing de una marca en el día a día - la revisión de cada mañana, el cierre de cada lunes y la lectura del mes. Úsala cuando digan «actualiza las métricas», «¿cómo vamos hoy?», «el informe de la semana», «cierra el mes», o al programar una tarea diaria o semanal de marketing.
---

# Rutina

> **Raíz del kit:** `${CLAUDE_PLUGIN_ROOT}`. Si no está definida, son dos carpetas arriba de este archivo. `docs/`, `plantillas/` y `scripts/` están ahí; `marca/` está en el proyecto de la marca.

Todo se escribe en la hoja (`hoja` dice cómo). Al dueño se le cuenta en corto.

## Cada mañana

1. **¿Todo sigue vivo?** Lo que tenía que salir ayer salió. Los anuncios entregan y ninguno fue rechazado. El gasto está dentro del tope (`scripts/meta_estado.py`).
2. **«Día a día»:** la fila de ayer, ya completo.
3. **«Piezas»:** números de anuncios y publicaciones (`scripts/piezas_meta.py`).
4. **«Mediciones»:** ¿alguna toca hoy? Se lee, se escribe qué salió y pasa a «Ya leídas».
5. **«Contenido» y comentarios:** nuevas respuestas del dueño. Se aplican o se agenda lo aprobado.
6. **Lo raro:** algo que se sale de lo normal **dentro de su línea**. Un reel que despega se propone hoy, no el lunes.
7. Comentarios y mensajes del público, respondidos.

**El mensaje al dueño**, solo si hay algo: qué pasó, por qué creemos que pasó, qué necesitas de él. Un día normal no lleva mensaje.

## Cada lunes

1. Cerrar la semana en «Semanas» y pasarla a «Cerrada».
2. «Embudo» y «Por línea».
3. «Tablero»: ¿qué cambió en «¿Llegamos?»? ¿Por qué?
4. «Qué funciona»: qué se repite y qué se corta, con el dato.
5. «Plan»: lo hecho, lo atrasado y lo que espera decisión.
6. Las piezas de los próximos siete días, listas y aprobadas.

**El informe**, una pantalla: el número que manda, la ganancia, el gasto, una cosa que aprendimos, una que se decide. Sin repetir la hoja.

## Cada mes

1. Qué se queda, qué cambia y qué se corta. Las series, por lo que se guardan o comparten.
2. Las hipótesis vencidas: la cierta pasa a meta; la falsa, a «Qué funciona». Ninguna se queda «en prueba» para siempre.
3. La lista de ideas: se eligen una o dos.
4. Cuánto han dejado los clientes que llegaron hace 30 y 60 días.
5. Con 15 piezas propias o más, comparar la nota de viralidad con lo que pasó (`scripts/viralidad.py --prueba`).
6. Lo que valga para otras marcas se suma a `docs/aprendizajes.md` del kit, sin datos del cliente.

## Cada 90 días

La estrategia se confirma o se cambia (`estrategia`).

## Programarla

Si la herramienta permite tareas programadas, la de la mañana va después de que cierre el día en la zona de la marca. Las que viven en una sesión mueren con ella: al abrir otra se comprueba
que existan. Una tarea programada **lee y escribe en la hoja; no gasta, no publica ni escribe a clientes** sin una aprobación ya dada.
