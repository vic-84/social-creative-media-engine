# Adaptador · FFmpeg / FFprobe

Funciones (`scripts/scme/adapters/ffmpeg.py`):

| Función | Uso | Tipo de movimiento |
|---|---|---|
| `camera_move_clip(img, out, seg, motion)` | zoom_in, zoom_out, pan_left, pan_right, still sobre imagen fija, 1080×1920, 30 fps, H.264 + AAC (silencio si no hay narración) | camera_move / none |
| `video_clip(src, out, seg, audio, keep_source_audio)` | ajusta un clip real (cámara, Blender) a la escena; repite si es más corto | según el clip |
| `image_sequence(pattern, out, fps)` | stop motion o fotogramas de render | real_animation si la secuencia la produce |
| `concat(clips, out)` | une escenas y normaliza audio (loudnorm I=−14, TP=−1,5) | — |
| `burn_subtitles(video, srt, out)` | subtítulos dentro del margen inferior | — |
| `media_info`, `probe` | dimensiones, duración, fps, códecs, audio | validación T10 |
| `volumedetect`, `silencedetect` | niveles y silencios para M41 | — |

Sin FFmpeg: `render-reel` marca el proyecto `paquete_parcial`, registra la degradación y no inventa el MP4.
