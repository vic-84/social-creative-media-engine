# Ejemplos

Los archivos de entrada ya están en la skill; estos recorridos muestran cómo usarlos. Crea los proyectos **fuera** de la carpeta de la skill.

## 1. Reel educativo con voz sintética (Reel 9:16, ~30 s)

```
python scripts/scme.py config tema="Por qué el cielo es azul" objetivo=guardados --project ../demo-cielo
copy tests\fixtures\plan_educativo.json ..\demo-cielo\plan.json
python scripts/scme.py validate-plan ../demo-cielo/plan.json --project ../demo-cielo
python scripts/scme.py generate-images ../demo-cielo --engine pillow     # o sin --engine si ComfyUI está encendido
python scripts/scme.py tts --plan ../demo-cielo/plan.json --project ../demo-cielo --adaptive
python scripts/scme.py fit-audio ../demo-cielo
python scripts/scme.py render-reel ../demo-cielo
python scripts/scme.py validate-deliverables ../demo-cielo
python scripts/scme.py inkwave ../demo-cielo --verify-import            # opcional
python scripts/scme.py status ../demo-cielo
```

Fuente usada en el guion: NASA Space Place, «Why Is the Sky Blue?», consultada el 28/11/2026.

## 2. Video científico hipotético con animación 3D real

`tests/fixtures/plan_hipotetico.json` + `research_hipotetico.json` (fuentes NASA Science consultadas el 28/11/2026). Escenas 1–2 con `python scripts/scme.py blender --scene planet_system --frames 48 --engine eevee --out ../demo-europa/renders/blender`, registradas con `asset add … --role render`. Las recreaciones llevan etiqueta «Recreación, no a escala».

## 3. Carrusel de 7 láminas

`templates/carousel.example.json` (derivado del Carrusel 03 del caso de referencia): `python scripts/scme.py carousel ../demo-carrusel` → `deliverables/slide-01.png … slide-07.png` 1080×1350.

## 4. Guion del caso de referencia (taller)

`templates/plan.example.json` es el Reel «De archivo a playera» con tres ganchos; requiere los clips reales del taller (`asset add`) para montarse. No se simulan pedidos.

## 5. Calendario y métricas

```
python scripts/scme.py calendar --start 2026-12-01 --days 30 --tz America/Mexico_City --out ../calendario.csv
python scripts/scme.py metrics tests/fixtures/metrics_fixture.csv --corte 24h
```

El CSV de métricas de ejemplo está marcado `fuente=fixture`: el informe lo dice y el aprendizaje lo rechaza.
