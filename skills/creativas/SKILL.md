---
name: creativas
description: Dirige la creación de vídeos, reels, imágenes, carruseles y anuncios de una marca - la idea, el gancho, el brief, el guion, la revisión y la nota de viralidad. Úsala al pedir una pieza o ideas de contenido, al escribir un guion o un gancho, al revisar un vídeo antes de publicarlo, o cuando digan «esto está aburrido» o «no engancha».
---

# Creativas

> **Raíz del kit:** `${CLAUDE_PLUGIN_ROOT}`. Si no está definida, son dos carpetas arriba de este archivo. `docs/`, `plantillas/` y `scripts/` están ahí; `marca/` está en el proyecto de la marca.

## Antes de crear, siempre

1. En la hoja, «Qué funciona» entera: **«Lo que te gustó»** y **«Lo que corregiste»** mandan sobre todo lo demás.
2. En la hoja, «Piezas»: dónde se cae la gente hoy.
3. `docs/video.md`: la receta por segundos, letreros, voz y sonido.
4. `marca/marca.md`: cómo habla y qué no se puede decir.

Saltarse esto ya costó rehacer piezas agendadas que repetían un error corregido.

## La idea

Parte de una de estas fuentes, en este orden:

1. **Lo que ya ganó:** el mismo cuerpo con otra apertura.
2. **Lo que dijo un cliente**, con sus palabras.
3. **Un comentario** en una pieza que despegó.
4. **Un dato propio** que nadie más tiene.
5. Una referencia de otra marca.
6. Una corazonada, dicha como tal.

Que las ideas de una tanda **se vean distintas en miniatura**: cambia la escena, el formato o la persona, no solo la frase. Si dos primeros fotogramas se parecen,
sale una.

| Para | Funciona mejor |
|---|---|
| Que nos vea gente nueva sin pagar | Un tema completo para guardar, de 30 a 60 s |
| Que se registren o compren desde un anuncio | El producto real y qué es, dicho desde el principio |
| Que comenten | Algo que se discute entre quienes lo usan |
| Que se lo manden a alguien | Una persona reconocible: «al que siempre…» |

## El brief y la puerta 1

Copia `plantillas/brief.md` a `marca/briefs/<id>.md` y llénalo **antes** de producir. Escribe tres aperturas y elige una. El guion de voz se prueba
leyéndolo en voz alta: si nadie habla así, se reescribe.

**Señales de texto de IA que se quitan:** palabras infladas, «no es solo X, es Y», grupos de tres, rayas largas, emojis de adorno.

## Producir

Con lo que tenga la marca. Primero un borrador barato (guion gráfico o baja calidad) y la hoja de contacto; la versión final, después. Lo que cuesta dinero o
créditos se dice antes. No bajes la calidad por ahorrar sin decírselo al dueño: la mejor producción fue la que más lejos llegó.

## Revisar: la puerta 2

```sh
python3 <raíz>/scripts/revisar_video.py pieza.mp4        # sonido, planos quietos, formato; deja pieza.mp4.hoja.jpg
python3 <raíz>/scripts/viralidad.py pieza.mp4            # mide y pide contestar ocho preguntas
uv run --with numpy python <raíz>/scripts/tono_voz.py voz.mp3
```

- **Mira la hoja de contacto entera**, imagen por imagen. El programa no ve una cara tapada, un dato equivocado ni un texto cortado.
- Contesta las ocho preguntas de la nota mirando el vídeo, no de memoria. Si el vídeo cambia, se contestan otra vez.
- **Menos de 70 se arregla o se cambia antes de proponerlo**, si es un vídeo para llegar a gente sin pagar. En un anuncio la nota no decide: lo decide cuánto cuesta un cliente.
- La nota orienta. Sus pesos salen de 19 piezas de otra marca: con 15 propias publicadas se compara con `--prueba` y se ajusta.
- Di qué no pudiste comprobar. Si no puedes oír, dilo.

## Entregar

El vídeo, su hoja de contacto, el texto, la nota con lo que le falta y qué hipótesis prueba. Entra en «Contenido» sin marcar «¿Sale?»: eso lo hace el dueño.
Su comentario se guarda en «Qué funciona» el mismo día.
