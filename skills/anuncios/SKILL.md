---
name: anuncios
description: Planea, crea, lee y ajusta campañas de anuncios de Meta (Facebook e Instagram) para una marca - estructura, presupuesto, qué evento pedir, pruebas de creativas, cuándo juzgar, cuándo apagar y cómo escalar. Úsala al hablar de campañas, presupuesto, costo por cliente, ROAS, un anuncio que no funciona o que Meta rechazó, o para convertir un reel en anuncio.
---

# Anuncios

> **Raíz del kit:** `${CLAUDE_PLUGIN_ROOT}`. Si no está definida, son dos carpetas arriba de este archivo. `docs/`, `plantillas/` y `scripts/` están ahí; `marca/` está en el proyecto de la marca.

**Esto gasta dinero.** Analizar es libre. Crear, encender, apagar o mover presupuesto necesita el sí del dueño, o una delegación escrita en `marca/marca.md` con su
tope. Si piden «analiza las campañas», se entrega el análisis y se espera.

Lo técnico y los errores de la API: `docs/meta-por-dentro.md`.

## Antes de gastar

- [ ] Se guarda de qué anuncio llega cada cliente (`medicion`).
- [ ] La conversión se probó con un caso real.
- [ ] Se leyeron las normas de Meta para ese sector.
- [ ] Hay un tope diario que suma **todas** las campañas. `python3 <raíz>/scripts/meta_estado.py` dice cuánto suma lo encendido.
- [ ] Se sabe cuánto deja un cliente y cuánto se puede pagar por él.
- [ ] La página de destino dice lo mismo que el anuncio.

## La estructura de partida

- **Una campaña por línea de negocio**, con presupuesto de campaña. Con poco dinero, una sola.
- **Público amplio:** país y edad. La creativa elige a la gente.
- **Diez a doce anuncios por conjunto como mucho**, distintos entre sí.
- Excluir a quien ya es cliente, si se busca gente nueva.
- **No repartir de más:** cada conjunto necesita unas 50 conversiones por semana para aprender.

## Qué evento pedir

El **más cercano al dinero que ocurra unas 50 veces por semana** en ese conjunto. Si la compra no llega, uno anterior que la anticipe (registro, prueba, carrito) y se sube cuando haya
volumen. Pedir clics o visitas trae gente que hace clics.

## Probar creativas

- **Lo nuevo no se prueba dentro del conjunto del ganador:** no recibe gasto. Va a un laboratorio permanente con presupuesto por conjunto, o a un conjunto propio con mínimo y máximo.
- Una sola variable por prueba. Para el gancho, el mismo cuerpo con otra apertura.
- Todo conjunto nuevo **copia** público, conversión y reglas de valor del que funciona.
- Antes de crear se anota en `plantillas/prueba.md` qué se espera y cuándo se lee.

## Un reel que despegó

Entra enseguida como anuncio desde la publicación original, en su propio conjunto y con una parte fija del presupuesto. El total no sube.

```sh
python3 <raíz>/scripts/reel_a_anuncio.py --modelo <conjunto que funciona> --post <id del post> --nombre "…" --destino <url> --campana <slug> --pieza <id> --maximo <monto>
```

Sin `--crear` solo enseña lo que haría. Con `--crear`, todo nace en pausa. Se enciende aparte, tras revisarlo.

## Cuándo juzgar

1. **Nada se juzga antes de 7 días o 50 conversiones.** A las 24 horas y a los 3 días solo se mira si entrega.
2. **Se corta antes solo un desastre:** al día 3, más de tres veces el costo esperado.
3. El presupuesto se mueve **20 % como mucho cada 3 o 4 días**.
4. No se edita lo que está aprendiendo: se duplica.
5. **Nunca se apaga todo a la vez** para empezar otra estrategia.
6. Se compara cada línea consigo misma.

## Leer un anuncio

`python3 <raíz>/scripts/piezas_meta.py --desde AAAA-MM-DD --altas altas.csv` da la curva y el costo de cada pieza. Se lee por puertas:

| Falla en | Se ve en | Se arregla |
|---|---|---|
| Que se queden | Pocos siguen al segundo 3 | Solo la apertura |
| Que toquen | Se quedan y no hacen clic | Decir antes qué es y dónde |
| Que se registren o compren | Hay clics y no clientes | La promesa no coincide con la página, o atrae a curiosos |
| Que vuelvan | Clientes que no repiten | No es el anuncio: es el público o el producto |

- **Manda el costo por cliente en la base.** Un clic barato puede ser el anuncio más caro.
- Di cuántos casos hay. Con 5 altas no hay costo por alta, hay suerte.
- Si sube en todos los países a la vez, sospecha de la creativa o de la medición, no del público.

## Subir el gasto

Se propone cuando el ganador aguanta 7 días por debajo del costo máximo y lo que deja un cliente lo cubre. El tope lo sube el dueño.

## Si Meta rechaza

Lee el motivo y mira texto, imagen y página de destino. Corrige la causa o pide revisión. Tras dos rechazos no se sube otra copia: arriesga la cuenta. Ten siempre
otra pieza lista.

## Al terminar un cambio

Se vuelve a leer de Meta para confirmar cómo quedó y se anota en `marca/anuncios.md`: hora, qué cambió, números de antes, quién lo aprobó y qué día se lee. La fecha
de lectura va a «Mediciones».
