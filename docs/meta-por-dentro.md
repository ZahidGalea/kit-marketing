# Meta por dentro

Lo técnico de Facebook, Instagram y los anuncios. Lo aprendido a golpes entre octubre y diciembre de 2026: **Meta cambia seguido, así que
antes de construir algo se confirma en [developers.facebook.com](https://developers.facebook.com/docs/).**

## Lo que hace el dueño a mano

1. Página de Facebook (no un perfil personal).
2. Instagram en cuenta profesional, vinculada a la Página.
3. Portfolio comercial en business.facebook.com con la Página, el Instagram y la cuenta publicitaria dentro.
4. Verificar el dominio y poner el medio de pago.
5. Una app en developers.facebook.com, de tipo Business, con los casos de uso de Página, Instagram y Marketing API. Para crear anuncios tiene
   que estar **publicada (Live)**, con su política de privacidad; en desarrollo Meta rechaza la creatividad (error `1885183`).
6. Un **usuario del sistema** en el portfolio, con la Página, el Instagram, la cuenta publicitaria y el conjunto de datos asignados. Su token no
   depende de la contraseña de nadie.

Permisos habituales: `pages_show_list`, `pages_read_engagement`, `pages_manage_posts`, `publish_video`, `instagram_basic`,
`instagram_content_publish`, `instagram_manage_insights`, `read_insights`, `business_management`, `ads_management`, `ads_read`.

## Las claves

Los programas las leen del entorno. Van en un gestor de secretos, nunca en un archivo del repo, en la hoja ni en el chat.

| Variable | Qué es |
|---|---|
| `META_TOKEN_SISTEMA` | Token del usuario del sistema |
| `META_CUENTA_PUBLICITARIA` | Número de la cuenta de anuncios, con o sin `act_` |
| `META_PAGINA_ID` | La Página |
| `META_INSTAGRAM_ID` | La cuenta profesional de Instagram |
| `META_PIXEL_ID` | El conjunto de datos (píxel) |

Para comprobarlas sin cambiar nada: `python3 scripts/meta_estado.py`.

- **El token va en la cabecera `Authorization`, no en la dirección.** Las respuestas traen `paging.next` con el token dentro: nunca se imprime una respuesta cruda.
- **Las cuentas se manejan por la API, no controlando el navegador.** La automatización en una sesión de Facebook o Instagram parece un bot y pone en riesgo la cuenta.

## Publicar

| Formato | Instagram | Facebook |
|---|---|---|
| Imagen | `POST /{ig}/media` con `image_url` y `caption`, y después `media_publish` | `POST /{pagina}/photos` |
| Carrusel | Un `media` por archivo con `is_carousel_item`, otro con `media_type=CAROUSEL`, y `media_publish` | Fotos con `published=false` y `POST /feed` con `attached_media` |
| Reel | `media_type=REELS`, `video_url`; esperar `status_code=FINISHED`; `media_publish` | `video_reels` en tres fases: `start`, subida y `finish` |
| Historia | `media_type=STORIES`, sin texto | `photo_stories` o `video_stories` |

- Instagram necesita que el archivo esté en una dirección pública. Imágenes solo en JPEG.
- El contenedor caduca a las 24 horas.
- **No publicar dos veces:** antes de repetir una llamada que publica, se mira si la publicación ya salió.
- Un error `190` (token), `10` o `200` (permiso) y `368` (normas) no se reintenta: se avisa. Los `4`, `17`, `32` y `613` son exceso de llamadas: esperar 15 minutos.
- La biografía, fijar y archivar en Instagram no se pueden por la API: se hacen a mano.
- Un **reel de prueba** (`trial_params`) se enseña primero a quien no sigue la cuenta. No todas las cuentas lo tienen.

Si no se va a construir una agenda propia, **Meta Business Suite** programa publicaciones gratis.

## Anuncios

| Qué | Detalle |
|---|---|
| Moneda | El presupuesto va en la unidad mínima de la cuenta: centavos en dólares, pesos enteros en pesos chilenos |
| Presupuesto diario | Un día suelto puede gastar hasta 75 % más; el promedio de la semana sí se respeta |
| Cobros | Son por umbral, no por día: un cobro puede juntar varios días |
| Hora de fin | Un conjunto que termina a mitad del día puede gastarse todo en su última hora |
| Horario | Solo entrega por franjas con `pacing_type: day_parting` y presupuesto total, no diario |
| CBO | Todos los conjuntos de la campaña optimizan lo mismo (error `1885760`). Otro objetivo, otra campaña |
| Parte fija para una pieza | Un conjunto por pieza, con `daily_min_spend_target` y `daily_spend_cap`. El mínimo no puede pasar del 90 % del máximo ni de lo que le queda por gastar hoy a la campaña: se pone de madrugada |
| Anuncio desde una publicación | `source_instagram_media_id` en la creatividad: conserva comentarios y compartidos |
| Retoques automáticos | Se revisan en `degrees_of_freedom_spec`: recortan y cambian el texto si no se apagan |
| Conjunto nuevo | Copia público, conversión y reglas de valor del que funciona. Olvidarlas obliga a rehacer la prueba |
| Demasiadas llamadas | Error `17`. Esperar y seguir; por eso los programas guardan lo ya creado |

## Medir

- **Curva de retención de un anuncio:** `video_play_curve_actions`. Un valor por segundo del 0 al 14 y después los tramos 15, 20, 25, 30, 40, 50 y 60 o más.
- **Instagram no da la curva** por la API: solo `ig_reels_avg_watch_time` y `reels_skip_rate`.
- **Facebook sí** (`post_video_retention_graph`), pero su 100 % empieza después de los primeros segundos: no se compara con la de los anuncios.
- **Las métricas de Instagram se piden de una en una** cuando una falla: una que no aplica al formato tumba la llamada entera.
- **Meta solo se atribuye una parte** de los clientes que trae. Al principio de la marca de origen, 2 de 46. Manda la base.

## Conversiones desde el servidor (CAPI)

El navegador pierde eventos: bloqueadores, y el navegador interno de Facebook. Desde el servidor se recuperan.

1. El servidor **comprueba en la base que el hecho ocurrió** antes de mandarlo. Nunca confía en lo que dice el navegador.
2. Manda el mismo `event_name` y el mismo `event_id` que el píxel. Meta descarta el repetido dentro de 48 horas.
3. Incluye `external_id` y correo con SHA-256, `fbc`, `fbp`, IP y navegador. La política de privacidad tiene que decirlo, y donde la ley lo pida, con consentimiento.
4. Guarda el `fbclid` al aterrizar y lo conserva si la persona pasa por el inicio de sesión o salta a otro navegador.
5. La dirección de esa ruta lleva un nombre neutro: las listas de bloqueo filtran `pixel`, `meta` y `conversion`.

## Normas que tumban anuncios

- Apuestas y dinero real, salud, finanzas, empleo, vivienda, alcohol y suplementos tienen reglas propias. **Se leen antes de producir**, no después del rechazo.
- Meta juzga también la imagen y la página de destino, no solo el texto.
- Tras dos rechazos de la misma pieza no se sube otra copia: arriesga la cuenta. Se cambia lo que la causa o se pide revisión.
