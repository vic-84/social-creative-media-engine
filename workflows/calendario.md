# Flujo · Calendario

1. Sin Insights: `python scripts/scme.py calendar --start AAAA-MM-DD --days 30 --slots A=13:00,B=19:30 --tz <zona> --out calendario.csv`. Las franjas alternan para que cada día de la semana aparezca en ambas; `base_horario` = `Prueba sin Insights`.
2. Con Insights («Total de seguidores → Momentos de más actividad»): registra período y zona horaria, cambia la hora de cada día al bloque más activo, `base_horario` = `Insights de seguidores`.
3. Marca temporadas atípicas (p. ej. semana navideña) en `temporada` para no mezclar su resultado en la comparación.
4. `python scripts/scme.py calendar --validate calendario.csv`.
5. Las columnas de métricas se llenan solo con datos reales a 24 h y 7 d; `scme.py metrics calendario.csv` las lee directamente.
