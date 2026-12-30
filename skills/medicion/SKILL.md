---
name: medicion
description: Deja medido el marketing de una marca y dice si algo funcionó o fue azar - origen de cada cliente, enlaces UTM, píxel y API de conversiones, embudo por canal, e impacto antes y después de un cambio. Úsala al montar la medición, cuando los números de Meta y los propios no cuadren, al preguntar «¿de dónde vienen los clientes?», «¿sirvió el cambio?» o «¿cuánta gente hace falta para esta prueba?».
---

# Medición

> **Raíz del kit:** `${CLAUDE_PLUGIN_ROOT}`. Si no está definida, son dos carpetas arriba de este archivo. `docs/`, `plantillas/` y `scripts/` están ahí; `marca/` está en el proyecto de la marca.

## Lo primero, antes de gastar

1. **Guardar el origen con cada cliente, en la base**, el día que llega: `utm_source`, `utm_medium`, `utm_campaign`, `utm_content`, si traía `fbclid` o `gclid`, la página de entrada y quién lo invitó. Lo que no se guarda no se recupera.
2. **Que sobreviva al registro:** al inicio de sesión, al salto del navegador de Instagram al del teléfono y a la pasarela de pago.
3. **Probarlo** con un cliente de mentira por cada canal, y verlo en la base.
4. **Marcar las cuentas del equipo** para dejarlas fuera.

¿No hay base ni desarrollo? Una tienda con su informe de pedidos por UTM, o la pregunta «¿cómo nos conociste?» en el formulario o el primer mensaje, y una hoja con
una fila por cliente. Es menos exacto, y se dice.

## Los enlaces

Una sola convención, siempre con `python3 <raíz>/scripts/utm.py`:

| | `utm_source` | `utm_medium` | `utm_campaign` | `utm_content` |
|---|---|---|---|---|
| Publicación | la red | `social` | la pieza | el formato |
| Biografía | la red | `social` | `bio` | — |
| Anuncio | `meta` | `paid_social` | la campaña | la pieza |
| Correo | `correo` | `email` | el envío | — |

La pieza lleva el mismo nombre como publicación y como anuncio: así se sigue de una a otro. En Meta los UTM van en `url_tags`, con el enlace limpio.

## Píxel y conversiones

- Pocos eventos y con nombre claro: registro, primera acción de valor, compra.
- La **compra se manda cuando entra el dinero**, con su valor real.
- API de conversiones desde el servidor, comprobando el hecho y con el mismo `event_id` (`docs/meta-por-dentro.md`).
- Privacidad: la política lo dice y se pide consentimiento donde la ley lo exige. Nunca se mandan datos de salud ni otros sensibles.

## Cuando no cuadran los números

Manda la base. Meta se atribuye según sus ventanas; la analítica web pierde a quien bloquea. Compara la **tendencia**, no el total, y explica la diferencia una vez en «Cómo se mide».

- Mismas ventanas cerradas arriba y abajo de una tasa. No se divide el gasto de siete días entre los clientes de cinco.
- Quien llegó ayer aún no ha podido volver: compara personas **con la misma edad**.
- Un navegador automático suele quedar filtrado por la analítica: que no aparezca no prueba que esté rota.

## El embudo por canal

Una vez por semana: personas en cada paso, por canal, y lo que han dejado. Se mira qué canal trae a **quien se queda**, no solo a más gente. Los canales chicos orientan, no ordenan.

## ¿Funcionó o fue azar?

1. Al publicar un cambio se anota en «Impacto» **qué paso debe mover** y cómo estaba. Antes de mirar nada.
2. Se comparan 7 días antes con 7 después, sin contar el día del cambio.
3. `python3 <raíz>/scripts/impacto.py leer datos.csv --cambio AAAA-MM-DD` calcula el margen con lo que varía de un día a otro y da el veredicto.
4. «No se nota» no es «no sirve»: puede ser pequeño para la gente que hay.
5. Si salieron dos cambios juntos, se leen juntos. No se le da el mérito a uno.
6. Fiestas, un vídeo viral o una campaña nueva cambian quién llega: se compara dentro del mismo canal.

Para saber cuánta gente hace falta antes de empezar: `python3 <raíz>/scripts/impacto.py planear --base 10 --minimo 2 --por-dia 80`.

Toda lectura pendiente es una fila en «Mediciones», con su fecha y **qué se decide según lo que salga**.
