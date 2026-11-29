# Contrato · Video IA (Text-to-Video / Image-to-Video)

Estado v1.0.0: **contrato sin motor implementado**. `detect` busca modelos de video en ComfyUI (nombres con wan, ltx, hunyuan, cogvideo, mochi, svd, animatediff) y lo reporta.

Interfaz que debe cumplir un adaptador futuro:

```
generate_clip(prompt: str, out: Path, seconds: float, image: Path | None = None, seed: int | None = None) -> {
  "path", "engine", "model", "seed", "seconds", "fps", "width", "height", "cost"
}
```

Requisitos: estimación y autorización de costo antes de ejecutar (M28); verificación del clip (duración, fps, artefactos, continuidad con la biblia visual); registro en manifest; nunca sustituir un clip por una imagen sin declararlo.

Fallback actual: `camera_move_on_still` (FFmpeg) o animación real con Blender si la escena lo permite; ambos quedan en `project.json → degradations`.
