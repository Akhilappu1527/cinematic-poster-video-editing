# Edición cinematográfica de vídeos de carteles

[![CI](https://github.com/Akhilappu1527/cinematic-poster-video-editing/actions/workflows/ci.yml/badge.svg)](https://github.com/Akhilappu1527/cinematic-poster-video-editing/actions/workflows/ci.yml)
[![Licencia: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![PR bienvenidos](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

**Convierte un cartel estático en un vídeo corto vertical de estilo cinematográfico, con un flujo de trabajo repetible, controles de calidad y una hoja de eventos de efectos de sonido sincronizada con el ritmo.**

Este repositorio es una *skill* para agentes de IA y una caja de herramientas de línea de comandos para editores. Codifica un método de producción completo —desde la recepción del cartel hasta la entrega— para que un agente (Claude, Codex, Gemini u otro) o una persona pueda producir ediciones de carteles animados coherentes y de alta calidad sin reinventar el proceso cada vez.

## Qué hace

- **Planifica la edición** con un mapa de ritmo (*beat map*): la estructura de la canción, los golpes de graves y los puntos de corte, antes de tocar cualquier fotograma.
- **Diseña el movimiento**: un acercamiento lento al principio, un golpe sincronizado con el *drop*, la aparición del título y un cierre limpio.
- **Sincroniza los efectos de sonido** con una hoja de eventos (barrido, impacto y destello) alineada con los fotogramas clave.
- **Aplica controles de calidad**: comprobaciones automatizadas de resolución, velocidad de fotogramas, niveles de audio, zonas seguras y artefactos de compresión antes de la entrega.
- **Incluye ejemplos resueltos** para que puedas ver exactamente cómo es un buen resultado.

## Inicio rápido

```bash
# Clona el repositorio
git clone https://github.com/Akhilappu1527/cinematic-poster-video-editing.git
cd cinematic-poster-video-editing

# Instala la caja de herramientas (Python 3.10+)
pip install -e .

# Ejecuta los controles de calidad sobre un renderizado de ejemplo
poster-edit check examples/sample-render.mp4
```

Consulta la [guía de inicio](docs/getting-started.md) para ver un recorrido completo.

## Estructura del repositorio

| Ruta | Descripción |
| --- | --- |
| [`skill/`](skill/) | La *skill* del agente: instrucciones, referencias y plantillas |
| [`src/`](src/) | La caja de herramientas de línea de comandos en Python (controles de calidad, mapas de ritmo y hojas de eventos de efectos de sonido) |
| [`examples/`](examples/) | Ejemplos resueltos de principio a fin |
| [`docs/`](docs/) | Guías y documentación de referencia |
| [`tests/`](tests/) | Pruebas automatizadas |

## Cómo usarlo con un agente de IA

1. Indica a tu agente que consulte [`skill/SKILL.md`](skill/SKILL.md).
2. Dale un cartel y una canción.
3. El agente sigue el flujo de trabajo: recepción → mapa de ritmo → plan de movimiento → hoja de eventos de efectos de sonido → renderizado → controles de calidad → entrega.

## Contribuir

Las contribuciones son bienvenidas: nuevos ejemplos, mejores controles de calidad, traducciones y correcciones de documentación. Lee primero la [guía de contribución](CONTRIBUTING.md) y nuestro [código de conducta](CODE_OF_CONDUCT.md).

¿No sabes por dónde empezar? Busca los *issues* etiquetados como [`good first issue`](https://github.com/Akhilappu1527/cinematic-poster-video-editing/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22).

## Hoja de ruta

Consulta [ROADMAP.md](ROADMAP.md) para ver qué está previsto.

## Licencia

[MIT](LICENSE) © Akhilappu1527
