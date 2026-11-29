# Casos de comportamiento

Formato de `claude plugin eval` (skill-creator). Son ejecuciones reales de modelo: correrlas consume uso de la cuenta, por eso no se ejecutan automáticamente.

```
claude plugin eval . --allow-tools Write,Edit,Bash
```

Las pruebas deterministas de scripts y motores están en `tests/`.
