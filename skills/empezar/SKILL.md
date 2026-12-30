---
name: empezar
description: Monta el marketing de una marca nueva desde cero, o retoma el de una que ya usa el kit. Úsala cuando digan «empecemos con esta marca», «monta el marketing de…», «tengo un cliente nuevo», «¿por dónde empiezo?», o cuando no exista la carpeta marca/. Crea la ficha, pide lo que solo sabe el dueño y ordena el trabajo.
---

# Empezar con una marca

> **Raíz del kit:** `${CLAUDE_PLUGIN_ROOT}`. Si no está definida, son dos carpetas arriba de este archivo. `docs/`, `plantillas/` y `scripts/` están ahí; `marca/` está en el proyecto de la marca.

Lee primero `docs/metodo.md` entero: es el contrato del resto.

## Si la marca ya existe

Si hay `marca/marca.json`, no se empieza de nuevo. Lee la ficha, `marca/estrategia.md` y la hoja de control («Tablero», «Plan», «Qué funciona»),
y di en cinco líneas dónde estamos y qué toca según `docs/primeros-90-dias.md`.

## Si es nueva

1. **Averigua antes de preguntar.** Lee la web, las redes, el repositorio y lo que haya en la carpeta. Lo que se puede ver no se pregunta.
2. **Crea la carpeta:**

   ```text
   marca/
     marca.json          la ficha que leen los programas (plantillas/marca.json)
     marca.md            la ficha que leen las personas (plantillas/marca.md)
     estrategia.md       sale de la skill estrategia
     anuncios.md         cambios en campañas, con hora y números de antes
     investigacion/      charlas y competencia
     briefs/
   ```

   Si el repositorio es público, `marca/` no se sube.
3. **Pregunta solo lo que falta**, en una tanda corta y con tu recomendación. Lo que casi siempre falta:
   - ¿Qué producto deja la plata de verdad, y cuánto queda por venta?
   - ¿Cuánto se puede gastar al día, sumando todo?
   - ¿Qué no se puede decir o hacer?
   - ¿Qué se probó ya y qué pasó?
   - ¿Qué quiere aprobar el dueño y qué delega?
4. **Llena la ficha.** Lo que nadie sabe queda como **[falta]**. Adapta en `marca.json` las métricas, el embudo y las líneas al negocio: una clínica
   cuenta citas; una tienda, pedidos; una app, personas activas. No dejes nombres de ejemplo.
5. **Revisa las normas del sector** en Meta y en el país antes de prometer anuncios (`docs/meta-por-dentro.md`, «Normas que tumban anuncios»).
6. **Haz inventario de lo que ya corre.** `python3 scripts/meta_estado.py` solo lee. **No se apaga nada**: puede ser lo único que funciona.

## El orden después

`medicion` → `investigacion` → `estrategia` → `hoja` → `contenido`, `creativas` y `anuncios` → `rutina`.

Si el dueño quiere publicar ya, se puede publicar sin pagar mientras se hace lo demás. Lo que no se adelanta es gastar sin saber de dónde llega cada cliente.

## Lo que entregas

Un resumen de una pantalla: qué es la marca, qué ya corre, qué falta y lo que necesitas del dueño, con para qué sirve cada cosa.
