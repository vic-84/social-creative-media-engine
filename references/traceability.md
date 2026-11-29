# Matriz de trazabilidad

Generada con `python scripts/scme.py traceability` desde `modules/registry.json` y las tablas de `scripts/scme/traceability.py`. El estado de cada capacidad (documentado, implementado, probado con fixture, probado realmente, bloqueado) se informa en el informe de pruebas, no aquí.

| ID | Capacidad | Instrucciones | Ejecución | Prueba |
|---|---|---|---|---|
| M01 | Investigación y análisis | `modules/M01-investigacion.md` | `scripts/scme/research.py` | `tests/test_research.py` |
| M02 | Estrategia de contenido | `modules/M02-estrategia.md` | `scripts/scme/content_calendar.py` | `tests/test_calendar.py` |
| M03 | Guiones y storytelling | `modules/M03-guiones.md` | `scripts/scme/plan_validate.py` | `tests/test_plan_validate.py` |
| M04 | Voz y narración | `modules/M04-voz-narracion.md` | `scripts/scme/adapters/sapi_tts.py` | `tests/test_tts.py` |
| M05 | Dirección creativa | `modules/M05-direccion-creativa.md` | `scripts/scme/consistency.py` | `tests/test_consistency.py` |
| M06 | Generación de imágenes | `modules/M06-generacion-imagenes.md` | `scripts/scme/adapters/comfyui.py` | `tests/test_comfyui.py` |
| M07 | Producción audiovisual | `modules/M07-produccion-audiovisual.md` | `scripts/scme/render.py` | `tests/test_render.py` |
| M08 | Integración de herramientas | `modules/M08-integracion-herramientas.md` | `scripts/scme/detect.py` | `tests/test_detect.py` |
| M09 | Control de calidad | `modules/M09-control-calidad.md` | `scripts/scme/validate.py` | `tests/test_validate.py` |
| M10 | Redes sociales y distribución | `modules/M10-distribucion.md` | `scripts/scme/approvals.py` | `tests/test_approvals.py` |
| M11 | Métricas y optimización | `modules/M11-metricas.md` | `scripts/scme/metrics.py` | `tests/test_metrics.py` |
| M12 | Topic Engine | `modules/M12-topic-engine.md` | `scripts/scme/invocation.py` | `tests/test_invocation.py` |
| M13 | Hook Engine | `modules/M13-hook-engine.md` | `scripts/scme/plan_validate.py` | `tests/test_plan_validate.py` |
| M14 | Narrative Engine | `modules/M14-narrative-engine.md` | `scripts/scme/plan_validate.py` | `tests/test_plan_validate.py` |
| M15 | Problem-Solution Engine | `modules/M15-problem-solution.md` | `scripts/scme/plan_validate.py` | `tests/test_plan_validate.py` |
| M16 | Retention Engine | `modules/M16-retention-engine.md` | `scripts/scme/plan_validate.py` | `tests/test_plan_validate.py` |
| M17 | Visual Storytelling Engine | `modules/M17-visual-storytelling.md` | `scripts/scme/plan_validate.py` | `tests/test_plan_validate.py` |
| M18 | CTA Engine | `modules/M18-cta-engine.md` | `scripts/scme/plan_validate.py` | `tests/test_plan_validate.py` |
| M19 | Narrative Validator | `modules/M19-narrative-validator.md` | `scripts/scme/plan_validate.py` | `tests/test_plan_validate.py` |
| M20 | Trend Intelligence | `modules/M20-trend-intelligence.md` | `scripts/scme/research.py` | `tests/test_research.py` |
| M21 | AI Video Engine | `modules/M21-ai-video-engine.md` | `scripts/scme/router.py` | `tests/test_router.py` |
| M22 | Prompt Engine | `modules/M22-prompt-engine.md` | `scripts/scme/prompts.py` | `tests/test_prompts.py` |
| M23 | Brand Memory | `modules/M23-brand-memory.md` | `scripts/scme/brand.py` | `tests/test_brand.py` |
| M24 | Content Repurposing | `modules/M24-repurposing.md` | `scripts/scme/platforms.py` | `tests/test_platforms.py` |
| M25 | Social SEO | `modules/M25-social-seo.md` | `scripts/scme/social_text.py` | `tests/test_social_text.py` |
| M26 | Asset Manager | `modules/M26-asset-manager.md` | `scripts/scme/assets.py` | `tests/test_assets.py` |
| M27 | Model Router | `modules/M27-model-router.md` | `scripts/scme/router.py` | `tests/test_router.py` |
| M28 | Cost Manager | `modules/M28-cost-manager.md` | `scripts/scme/budget.py` | `tests/test_budget.py` |
| M29 | Copyright Checker | `modules/M29-copyright-checker.md` | `scripts/scme/assets.py` | `tests/test_assets.py` |
| M30 | Content Learning | `modules/M30-content-learning.md` | `scripts/scme/metrics.py` | `tests/test_metrics.py` |
| M31 | Version Control | `modules/M31-version-control.md` | `scripts/scme/versioning.py` | `tests/test_versioning.py` |
| M32 | Multi-Platform Engine | `modules/M32-multi-platform.md` | `scripts/scme/platforms.py` | `tests/test_platforms.py` |
| M33 | Visual Style Engine | `modules/M33-visual-style-engine.md` | `scripts/scme/styles.py` | `tests/test_styles.py` |
| M34 | Animation Engine | `modules/M34-animation-engine.md` | `scripts/scme/styles.py` | `tests/test_styles.py` |
| M35 | Cinematography Engine | `modules/M35-cinematography.md` | `scripts/scme/prompts.py` | `tests/test_prompts.py` |
| M36 | Visual Consistency Engine | `modules/M36-visual-consistency.md` | `scripts/scme/consistency.py` | `tests/test_consistency.py` |
| M37 | Art Direction Engine | `modules/M37-art-direction.md` | `scripts/scme/consistency.py` | `tests/test_consistency.py` |
| M38 | VFX Engine | `modules/M38-vfx-engine.md` | `scripts/scme/plan_validate.py` | `tests/test_plan_validate.py` |
| M39 | Voice Learning Engine | `modules/M39-voice-learning.md` | `scripts/scme/voice_profile.py` | `tests/test_voice_profile.py` |
| M40 | Voice Training Manager | `modules/M40-voice-training-manager.md` | `scripts/scme/voice_profile.py` | `tests/test_voice_profile.py` |
| M41 | Voice Quality Engine | `modules/M41-voice-quality.md` | `scripts/scme/voice_quality.py` | `tests/test_voice_quality.py` |
| M42 | Voice Feedback Engine | `modules/M42-voice-feedback.md` | `scripts/scme/voice_profile.py` | `tests/test_voice_profile.py` |
| T01 | Tool Detection | `core/technical.md` | `scripts/scme/detect.py` | `tests/test_detect.py` |
| T02 | Fallback System | `core/technical.md` | `scripts/scme/router.py` | `tests/test_router.py` |
| T03 | Error Recovery | `core/technical.md` | `scripts/scme/errors.py` | `tests/test_errors.py` |
| T04 | Progress Checkpoint | `core/technical.md` | `scripts/scme/checkpoint.py` | `tests/test_acceptance.py` |
| T05 | Token Optimization | `SKILL.md` | `scripts/scme/modules.py` | `tests/test_structure.py` |
| T06 | Budget Control | `core/technical.md` | `scripts/scme/budget.py` | `tests/test_budget.py` |
| T07 | Cross-Agent Compatibility | `adapters/agents.md` | `agents/openai.yaml` | `tests/test_structure.py` |
| T08 | Update Manager | `core/technical.md` | `scripts/scme/versioning.py` | `tests/test_versioning.py` |
| T09 | Production Logger | `core/technical.md` | `scripts/scme/logger.py` | `tests/test_logger.py` |
| T10 | Deliverable Validator | `core/deliverables.md` | `scripts/scme/validate.py` | `tests/test_validate.py` |
| R01 | Verificar hechos con fuentes | `core/rules.md` | `scripts/scme/plan_validate.py` | `tests/test_plan_validate.py` |
| R02 | No inventar datos ni resultados | `core/rules.md` | `scripts/scme/research.py` | `tests/test_research.py` |
| R03 | Ganchos específicos | `core/rules.md` | `scripts/scme/plan_validate.py` | `tests/test_plan_validate.py` |
| R04 | Resolver pregunta o problema | `core/rules.md` | `scripts/scme/plan_validate.py` | `tests/test_plan_validate.py` |
| R05 | Retención honesta | `core/rules.md` | `scripts/scme/plan_validate.py` | `tests/test_plan_validate.py` |
| R06 | Continuidad visual y sonora | `core/rules.md` | `scripts/scme/consistency.py` | `tests/test_consistency.py` |
| R07 | Archivos reales o limitaciones explícitas | `core/rules.md` | `scripts/scme/validate.py` | `tests/test_validate.py` |
| R08 | Movimiento con función | `core/rules.md` | `scripts/scme/plan_validate.py` | `tests/test_plan_validate.py` |
| R09 | Conservar originales y versiones | `core/rules.md` | `scripts/scme/versioning.py` | `tests/test_versioning.py` |
| R10 | Procedencia, derechos y permisos | `core/rules.md` | `scripts/scme/assets.py` | `tests/test_assets.py` |
| R11 | Privacidad y credenciales | `core/rules.md` | `scripts/scme/packager.py` | `tests/test_packager.py` |
| R12 | No gastar sin autorización | `core/rules.md` | `scripts/scme/budget.py` | `tests/test_budget.py` |
| R13 | No publicar sin aprobación | `core/rules.md` | `scripts/scme/approvals.py` | `tests/test_approvals.py` |
| R14 | Independencia de aplicaciones | `core/rules.md` | `scripts/scme/adapters/__init__.py` | `tests/test_structure.py` |
| R15 | Eficiencia | `core/rules.md` | `scripts/scme/modules.py` | `tests/test_structure.py` |
| R16 | Reportar ejecutado/verificado/pendiente | `core/rules.md` | `scripts/scme/status.py` | `tests/test_acceptance.py` |
| R17 | Aprender de evidencia documentada | `core/rules.md` | `scripts/scme/metrics.py` | `tests/test_metrics.py` |
| R18 | Recuperación desde último estado válido | `core/rules.md` | `scripts/scme/checkpoint.py` | `tests/test_acceptance.py` |
