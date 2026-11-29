# Publicación y programación

v1.0.0 **no publica ni programa**. Es una decisión de diseño (R13), no una carencia temporal sin control.

- `scme.py approve <p> --piece … --platform … --when … --by usuario --file <entregable>` registra una aprobación explícita que el usuario dio en la conversación **después de ver esa versión**; guarda el hash del archivo y deja de valer si el archivo cambia.
- `scme.py publish` siempre termina en `publication_blocked`: sin aprobación → «falta aprobación»; con aprobación → «publicación manual por el usuario».
- Un adaptador futuro debe: exigir la aprobación de esa pieza, plataforma y fecha; usar la API oficial de la plataforma con credenciales del usuario fuera del repositorio; registrar la publicación real para M11; y nunca reintentar una publicación sin confirmación.
