---
name: contenido
description: Planifica y opera el contenido sin pagar de una marca - calendario del mes, series, textos de publicación, aprobación en la hoja, publicación, comentarios, y guías y blog para buscadores. Úsala para armar el calendario, escribir el texto de un post, decidir qué publicar y a qué hora, agendar, o planear artículos y SEO.
---

# Contenido

> **Raíz del kit:** `${CLAUDE_PLUGIN_ROOT}`. Si no está definida, son dos carpetas arriba de este archivo. `docs/`, `plantillas/` y `scripts/` están ahí; `marca/` está en el proyecto de la marca.

## El calendario

- **Una pieza al día, tres como máximo.** Más cansa a quien sigue la cuenta y baja la calidad.
- Horas fijas, según cuándo está el público en el teléfono, en su zona horaria.
- **Cuatro a siete series con nombre**, una por día de la semana. Así no se empieza de cero y se comparan entre sí. Van en `marca.json`, campo `series`.
- Reparte según el negocio: la línea que deja la plata lleva más; las otras no desaparecen.
- Reparte también según lo que sabe la persona: quien no lo tiene presente, quien busca, quien compara, quien ya compra.
- Deja dos o tres huecos para seguir algo que despegó.
- Sin material terminado, una pieza no entra con fecha.

Formatos que suelen llenar una semana: enseñar lo que se busca, lo que se discute, elige tú, quitar una duda, el producto en acción, para mandárselo a alguien.

## El texto

1. La primera línea dice de qué va, **con la frase que la gente busca**. Una por publicación.
2. Una o dos líneas más. Una idea por línea.
3. Una sola invitación, con el sitio.

Palabras de todos los días. Las horas, de cuál a cuál y con su zona. Sin fórmulas ni condiciones encadenadas: se dice el resultado. Lee `marca/marca.md` para lo que no se puede decir.

## La aprobación

1. La pieza pasa la puerta 2 de `creativas`.
2. Entra en «Contenido», en su orden de fecha, con el enlace para verla, el texto y la nota.
3. El dueño marca «Sí», «No» o «Cambiar».
4. **Se relee la hoja justo antes de agendar.** Sin «Sí», no sale.
5. Un cambio después del «Sí» se le vuelve a enseñar.

Si el dueño delegó la aprobación, se anota en `marca/marca.md` con fecha y alcance, y él conserva el veto.

## Publicar

- Por Meta Business Suite, por la herramienta de la marca o por la API (`docs/meta-por-dentro.md`).
- Los enlaces van marcados: `python3 <raíz>/scripts/utm.py organico instagram <pieza> <destino>`.
- Instagram no abre enlaces en el texto: usa la biografía, una historia con enlace o un código corto que redirija.
- Después de la hora se comprueba que salió, en las dos redes, y se anota «Publicada».
- **Los comentarios se responden el mismo día.** De ahí salen las próximas piezas.

## Cuando algo despega

Señales: se guarda más de 13 veces por cada mil personas, o llega a diez veces lo normal de la cuenta. Ese mismo día:

1. Contestar comentarios y anotar qué piden.
2. Proponerlo como anuncio **desde la publicación original** (`anuncios`).
3. Preparar la continuación mientras dura: la respuesta, más lento, la otra línea.
4. Comprobar que la biografía y la página de destino siguen el mismo mensaje.

## Guías y blog

- Una guía existe porque **responde una pregunta real** mejor que el primer resultado. Si no, no se escribe.
- La respuesta, en el primer párrafo. La tabla, arriba y también como imagen.
- La firma o la revisa alguien que sabe del tema. Un borrador de IA no se publica sin eso.
- Primero se arregla lo que ya aparece en Google y nadie toca: título y arranque.
- Una por quincena. Dos páginas para la misma búsqueda compiten: una manda y la otra la enlaza.
- Cada cambio importante del producto lleva su nota: qué cambia, para quién y, si fue un error, la disculpa.

## Leerlo

A las 24 horas, a los 3 y a los 7 días: personas, guardados, compartidos y comentarios **por cada mil personas**. Se compara con la mediana de la misma línea y la misma
red. Las series se juzgan al mes: se queda lo que se guarda o se comparte.
