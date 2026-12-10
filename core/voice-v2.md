# Voice Engine V2 · experimental sobre 1.0.0-rc.3

## Uso desde Codex o Claude Code

Para narración en español usa M04 y M39–42. Lee este documento antes de elegir motor. Ejecuta detect y voice-v2 --detect. Elige una voz genérica local, escucha una muestra y registra las limitaciones. Si se pide voz propia, exige permiso específico y conserva la toma. No sustituyas una voz propia por síntesis sin consultar. No entrenes ni clones identidades. El comando tts anterior sigue disponible para compatibilidad. En Windows puede fallar la selección de idioma en SAPI. V2 lo excluye si falta Sabina es-MX.

El núcleo continúa con Python estándar y FFmpeg/FFprobe. Define SCME_VOICE_HOME en la sesión o usa la carpeta personal .scme-voice. El directorio de motores es privado y debe proceder de una instalación de confianza. No guardes pesos, grabaciones ni perfiles en la skill. Para reproducir este entorno usa Python 3.13 x64, un entorno virtual llamado cpu, las versiones de adapters/voice-requirements.txt y la carpeta modelos. No se necesita CUDA. No descargues ni instales en segundo plano.

- [Piper](https://huggingface.co/rhasspy/piper-voices/tree/main/es/es_MX/ald/medium) usa es_MX-ald-medium.onnx y su .onnx.json.
- [Kokoro ONNX](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0) usa kokoro-v1.0.onnx y voices-v1.0.bin. Se probó ef_dora en español general. em_alex y em_santa requieren escucha propia.
- [DeepFilterNet](https://github.com/Rikorose/DeepFilterNet/releases) es opcional. Coloca deep-filter.exe en la raíz del entorno. Revisa licencias por separado antes de distribuir.
- Whisper small debe estar en caché en el Python principal si activas transcripción. Nunca se envía audio a proveedores.

Desde la raíz de la skill, con un proyecto que ya contenga plan.json, usa estos comandos.

~~~powershell
python scripts/scme.py voice-v2 --detect
python scripts/scme.py voice-v2 PROYECTO --config OPCIONES.json
~~~

Configuración mínima para síntesis exclusivamente neuronal.

~~~json
{"engine":"neural","allow":["piper","kokoro"],"style":"educativo","memory":false,"transcribe":false}
~~~

auto prioriza tomas suministradas con permiso y después el orden permitido, por defecto Piper mexicano, Kokoro y SAPI compatible. neural excluye SAPI. Un motor explícito que falla detiene la ejecución. Para elegir voz de Kokoro indica engine kokoro y voice ef_dora. Los motores ONNX se cargan por escena en un proceso aislado. La selección es por reglas y disponibilidad, sin predicción de calidad.

|Perfil|Velocidad|Pausa / en ms|
|---|---:|---:|
|natural|1.00|350|
|documental|0.94|500|
|educativo|0.98|420|
|cinematografico|0.90|620|
|comercial|1.06|260|
|conversacional|1.02|300|
|reflexivo|0.91|600|

El catálogo M04 aporta indicaciones de lectura. La configuración explícita prevalece sobre el perfil, luego voice_style de escena y estilo_voz del proyecto. speed admite 0.7–1.4 y pause_ms 0–2000. Una indicación entre corchetes añade 300 ms y se omite al hablar. La energía y emoción son guías humanas. SAPI solicita tono y volumen SSML cuando está disponible. El diccionario modifica la lectura y conserva el texto de los subtítulos.

## Qwen3-TTS en GPU · voces aprobadas

Motor opcional en GPU con cinco voces que el usuario aprobó a oído el 6 dic 2026. Nunca entra solo en auto ni en neural: pídelo con engine qwen o inclúyelo en allow. Elige la voz con voice. Si no se indica, se usa qwen-serena.

|voice|Modelo|Narración|Revisar a oído|
|---|---|---|---|
|qwen-serena|CustomVoice|femenina, recuerdo contado a un amigo|—|
|qwen-aiden|CustomVoice|masculina; timbre de hablante inglés, evita anglicismos|panel|
|qwen-vd-cdmx|VoiceDesign|cálida y cercana, 30 años, Ciudad de México|panel|
|qwen-vd-guadalajara|VoiceDesign|joven y con energía, 25 años, Guadalajara|—|
|qwen-vd-narrador|VoiceDesign|grave y serena, narrador documental, 40 años|—|

~~~json
{"engine":"qwen","voice":"qwen-vd-narrador","transcribe":true}
~~~

- Instrucción, semilla 42, idioma Spanish y velocidad 1.00 son fijos: así se aprobaron. speed se rechaza. Las pausas «/» se leen de corrido y los corchetes no se pronuncian. «24/7» se conserva. El diccionario de pronunciación sí se aplica.
- Si la narración contiene una palabra de la columna «Revisar a oído», el manifest añade «revisar a oído: …» en review.
- Entorno: SCME_VOICE_HOME/qwen con el entorno virtual gpu (qwen-tts, PyTorch CUDA), los pesos de [CustomVoice 1.7B](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice) en verified con meta.json, y los de [VoiceDesign 1.7B](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign) en voicedesign con voicedesign-meta.json. Licencia Apache 2.0. Se exige que los pesos tengan el tamaño registrado. El SHA-256 de origen entra en la firma de la producción.
- Necesita unos 5,9 GB de VRAM libres. Sin ellos se detiene: no cae a CPU, porque ahí no termina. Si ComfyUI, Ollama u otra generación de InkWave usan la GPU, espera a que terminen. Tarda unos 4 s de cálculo por segundo de audio, más 5 s de carga por escena.
- VoiceDesign recrea la voz desde la descripción en cada escena. Con la misma semilla sale parecida, pero no está comprobado que sea idéntica entre guiones. Escucha la serie completa.
- No es clonación: ninguna voz imita a una persona real.

## Voz propia y mezcla

Ejemplo para dos escenas. recording_consent solo se marca después del permiso para estas tomas. Rutas relativas al proyecto o archivos locales absolutos. Guarda la configuración privada dentro de .scme-private.

~~~json
{"engine":"propia","recording_consent":true,"takes":{"1":"tomas/uno.wav","2":"tomas/dos.wav"},"noise":"off","lufs":-16,"tp":-2,"highpass":70,"presence":1,"ratio":2,"deess":0.15,"music":"musica.wav","music_db":-18,"duck":6,"attack":15,"release":350,"effects":[{"file":"golpe.wav","at":7.2,"gain_db":-15}]}
~~~

Escucha el fondo. Usa off si está limpio, light para ruido estacionario y deep solo si la comparación mejora la toma. DeepFilterNet convierte a mono 48 kHz, compensa retardo y limita atenuación a 12 dB. Los efectos usan segundos absolutos y deben caber en la línea temporal. La música se repite y baja con la voz. Se conservan originales, intermedios y mezcla. FFmpeg aplica paso alto, presencia a 3.2 kHz, compresión, de-esser opcional y loudnorm en dos pasadas. Se verifica WAV y MP3 con tolerancia de 1 LU y 0.05 dB de pico. Ajusta tp si la codificación excede el límite. Los objetivos son configurables, sin asumir normas de plataforma.

## Aprendizaje con consentimiento

Usa voice init y voice consent --scope escritura --yes únicamente tras consentimiento. Para conservar muestras con voice add-sample se necesita alcance muestras. Usa siempre el mismo --private-dir fuera del repositorio o SCME_PRIVATE_DIR si se autorizó continuidad entre proyectos. El valor predeterminado es privado por proyecto. Con memory true se comprueba consentimiento vigente, se leen preferencias y se prepara suggestions.json con propuestas, vocabulario y observaciones. La transcripción local es opcional. Antes de redactar el siguiente guion consulta voice show solo con permiso vigente y aplica expresiones aprobadas, estructura y palabras que se deben evitar. Contrasta sugerencias con el usuario. No aprendas de errores de reconocimiento ni de narraciones sintéticas como si fueran su voz.

~~~powershell
python scripts/scme.py voice feedback --project PROYECTO --change "pronuncia SCME=ese ce eme e; voice_style=documental; pause_ms=450" --reason "Preferencia revisada"
python scripts/scme.py voice diff 1 2 --project PROYECTO
python scripts/scme.py voice rollback 1 --project PROYECTO
~~~

Sin --approved la corrección es propuesta. Añádelo solo con aprobación específica. Cada cambio aprobado crea versión. disable y revoke detienen el uso. delete-samples --yes elimina las copias del almacén de muestras y transcripciones. delete-profile --yes revoca y elimina perfil, versiones y feedback. Estas órdenes requieren confirmación. Las producciones, respaldos, exportaciones y originales se gestionan por separado. La memoria modifica preferencias de escritura e interpretación. No ajusta pesos acústicos.

## Entrega y recuperación

Cada ejecución crea .scme-private/productions/ID. latest-attempt.json identifica el último intento. Añade resume con ese ID a la misma configuración para comprobar firma y hashes. Si cambian entradas, crea otra versión. Una toma demasiado larga detiene la producción sin recorte. Ajusta segundos y duración total. El SRT sigue el inicio de escena y duración de voz, sin alineación por palabra. La salida 1 indica revisión técnica pendiente. Una salida 0 aún requiere escucha, permisos y revisión editorial.

Para InkWave genera primero el paquete habitual y comprueba su importación. Tras aprobación local de la versión concreta, exporta a una carpeta nueva fuera del proyecto.

~~~powershell
python scripts/scme.py inkwave PROYECTO --verify-import
python scripts/scme.py voice-v2 PROYECTO --export ID --out ENTREGA --approved
~~~

Se copia inkwave-1 sin campos nuevos junto a sus visuales. WAV por escena, mezcla WAV/MP3, SRT y manifest con hashes se entregan aparte. InkWave no importa automáticamente esa mezcla. Con --video VIDEO.mp4 se sustituye la pista de un montaje de igual duración y se conserva la imagen. Usa un video limpio para evitar narración o subtítulos duplicados. Comprueba el AAC final por oído. No se modifica la aplicación.

Para volver a otra producción conserva su carpeta, restaura el plan correspondiente y exporta a otro destino. Para volver al flujo anterior usa tts y render-reel. El render ahora invalida escenas si cambia la entrada. package-project omite audio independiente y logs por defecto. --include-audio requiere revisar permisos. Un video puede contener voz, y texto o imágenes pueden revelar datos personales. Revisa siempre los archivos antes de compartir. No hay cifrado ni borrado seguro implícito.
