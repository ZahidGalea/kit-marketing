# Kit de marketing

Todo lo necesario para montar y operar el marketing de una marca con Claude: el método, nueve skills, las plantillas, los
programas y lo aprendido operando una marca real.

## Qué trae

| Carpeta | Qué hay |
|---|---|
| `skills/` | Nueve skills, una por zona del trabajo |
| `docs/` | El método, los aprendizajes con su evidencia, la hoja por dentro, Meta por dentro, el vídeo y los primeros 90 días |
| `plantillas/` | La ficha de la marca, la estrategia de una página, el brief, la entrevista y la ficha de una prueba |
| `scripts/` | Crea la hoja de control, revisa y puntúa vídeos, lee Meta y dice si un cambio se nota o es azar |

## Las skills

| Skill | Cuándo se usa |
|---|---|
| `empezar` | Llega una marca nueva: la ficha, el orden y lo que hay que pedirle al dueño |
| `investigacion` | Antes de la estrategia: clientes, competencia, qué contenido funciona y qué se busca |
| `estrategia` | El número que manda, el embudo, las metas y las reglas para no ir adelante y atrás |
| `hoja` | Crear y mantener la hoja de control, donde el dueño decide |
| `creativas` | Vídeos e imágenes: brief, receta por segundos, dos puertas y nota de viralidad |
| `contenido` | Calendario, textos, aprobación, publicación, guías y blog |
| `anuncios` | Campañas de Meta: estructura, presupuesto, pruebas y cuándo juzgar |
| `medicion` | Píxel, conversiones, enlaces marcados, embudo por canal e impacto |
| `rutina` | Lo que se hace cada mañana, cada lunes y cada mes |

## Instalar

**En Claude Code, como plugin** (el repo es privado: hace falta tener acceso con `gh` o SSH):

```sh
claude plugin marketplace add ZahidGalea/kit-marketing
claude plugin install kit-marketing@kit-marketing
```

**Desde el zip:** descárgalo de [Releases](https://github.com/ZahidGalea/kit-marketing/releases), descomprímelo y:

```sh
claude plugin marketplace add ./kit-marketing
claude plugin install kit-marketing@kit-marketing
```

Las skills se apoyan en `docs/`, `plantillas/` y `scripts/`: hay que llevar la carpeta completa, no una skill suelta.

Hace falta `python3` y `ffmpeg`. La hoja y la medida de la voz usan además [`uv`](https://docs.astral.sh/uv/). Las skills de
terceros que complementan el kit no vienen copiadas: están en [`docs/skills-externas.md`](docs/skills-externas.md) y se
instalan con `scripts/instalar-skills-externas.sh`.

## Empezar con una marca

Abre Claude Code en la carpeta de la marca y escribe:

> /kit-marketing:empezar

Crea la carpeta `marca/`, te pregunta lo que solo tú sabes y te lleva por este orden:

1. **Ficha** de la marca (`marca/marca.json` y `marca/marca.md`).
2. **Medición**: que se pueda contar de dónde llega cada cliente.
3. **Investigación**: hablar con clientes, mirar a la competencia.
4. **Estrategia** de una página, con un solo número.
5. **Hoja de control**.
6. **Contenido y anuncios**: recién aquí se produce y se gasta.

El calendario completo está en [`docs/primeros-90-dias.md`](docs/primeros-90-dias.md).

## Qué no trae

- **No publica solo.** Explica cómo publicar por la API de Meta y qué falla, pero la agenda automática depende de cada marca.
- **No trae el taller 3D** ni material de ninguna marca. Sí la receta para producir vídeos.
- **No promete resultados.** Los aprendizajes salen de una sola marca. Los que dependen de ella están marcados como
  «por comprobar», y el kit obliga a comprobarlos.

## Mantenerlo

Cuando algo se compruebe en otra marca, se suma a [`docs/aprendizajes.md`](docs/aprendizajes.md) con su dato, y se dice si
confirma o contradice lo anterior. Antes de subir un cambio:

```sh
python3 -m unittest discover tests
python3 scripts/empaquetar.py
```
