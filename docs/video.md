# Producir vídeo

Lo que se aprendió produciendo reels y anuncios verticales. Vale para cualquier herramienta: Remotion, Blender, CapCut o un teléfono.

## Segundo a segundo

| Momento | Qué pasa |
|---|---|
| **0** | Algo se mueve y golpea, o una persona de verdad mira a la cámara. Nunca un título quieto ni un fundido |
| **Antes del 2** | Se lee o se oye **qué es**: el producto y el tema |
| **2 a 6** | Nada se para. Algo cambia al menos cada segundo. El producto, grande |
| **Antes del 6** | Lo que quita la duda: «gratis», «sin instalar», «envío hoy». Y dónde |
| **Desarrollo** | Un solo tema, por pasos. Si había una persona, sigue en pantalla |
| **Final** | Una pregunta y una sola invitación, con el nombre del producto de esa pieza |

La duración que mejor funcionó para guardar fue de 30 a 60 segundos. Para un anuncio directo, de 12 a 20.

## Letreros

- Seis palabras como mucho. En un lienzo de 1080 × 1920, 72 px o más.
- Lo que se lee va entre los 270 y los 1536 px de alto: Meta tapa arriba y abajo.
- **Nunca encima de una cara ni del producto.** Nada de bloques negros gigantes.
- En pantalla, lo que tarda en leerse: 1 segundo más 0,4 por palabra, y 2,5 como mínimo.

## Voz

- **Siempre alguien hablando.** El guion dice algo distinto de lo que está escrito.
- Con energía, como sonriendo. Para una voz sintética, un modelo que acepte indicaciones de tono (en ElevenLabs, `eleven_v3` o posterior) y una nota
  corta como `[warm, smiling]`; exagerada, grita.
- La medida: las tomas que gustaron variaban de 10 a 15 semitonos; las que sonaban tristes, de 3 a 5. `scripts/tono_voz.py` lo dice.
- Antes de producir en serie, el dueño oye dos o tres voces y elige una. **Esa es la voz de la marca**: no se cambia por ahorrar.
- Revisar que el plan de la herramienta permita uso comercial.

## Música y sonido

- Seguida de principio a fin. Bajarla a cero para dar suspenso se oye como un fallo.
- Del gusto del público, no del de quien edita.
- Con licencia para anuncios. La música de moda de Instagram no sirve en un anuncio.
- Entre -16 y -13 LUFS, con picos por debajo de -1 dB.

## Imagen

- **El producto real.** Capturas y grabaciones de verdad antes que dibujos de él.
- Nada de gente hecha con IA ni recortes de estudio pegados. Se nota y quita confianza.
- Cada detalle del producto, correcto: el público que lo conoce ve el error en el primer segundo.
- Nada se congela a la mitad ni queda vacío entre dos escenas.
- Si el cuerpo de una pieza ganadora funciona, se conserva y se cambia **solo la apertura**.

## Ideas que rinden

1. **El tema completo en un minuto**, para guardar: una tabla, un orden, todos los precios, todos los pasos.
2. **Un dato propio que nadie ha visto**, mostrado: empieza de cerca, se aleja y cierra con una pregunta.
3. **Lo que se discute** entre quienes usan el producto.
4. **Elige el tuyo:** se entiende en el primer segundo y cada quien toma partido.
5. **La respuesta a un comentario** de una pieza que despegó.
6. **El problema de verdad**, dicho como lo dice el cliente.

## Antes de enseñarlo

1. `python3 scripts/revisar_video.py pieza.mp4`: duración, formato, planos quietos, cortes de sonido, volumen. Deja la hoja de contacto.
2. **Mirar la hoja de contacto entera.** El programa no ve caras tapadas ni textos mal escritos.
3. Mirar los primeros seis segundos a dos imágenes por segundo.
4. `python3 scripts/viralidad.py pieza.mp4`: la nota y qué le falta.
5. Verlo en un teléfono, sin sonido, tres segundos: ¿se sabe qué es y qué promete?

Quien no puede oír el vídeo (un agente, por ejemplo) lo dice, y pide que una persona lo escuche.
