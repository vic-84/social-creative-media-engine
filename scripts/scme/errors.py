"""Errores claros y reintentos limitados (T03)."""
from __future__ import annotations

import time


class SCMEError(Exception):
    """Error con código, causa y acción sugerida."""

    code = "scme_error"

    def __init__(self, message: str, action: str = "", code: str | None = None, details=None):
        super().__init__(message)
        self.message = message
        self.action = action
        self.details = details or {}
        if code:
            self.code = code

    def as_dict(self):
        return {"code": self.code, "message": self.message, "action": self.action, "details": self.details}

    def __str__(self):
        return f"[{self.code}] {self.message}" + (f" → {self.action}" if self.action else "")


class ValidationFailed(SCMEError):
    code = "validation_failed"


class ToolUnavailable(SCMEError):
    code = "tool_unavailable"


class BudgetBlocked(SCMEError):
    code = "budget_blocked"


class PublicationBlocked(SCMEError):
    code = "publication_blocked"


class ConsentRequired(SCMEError):
    code = "consent_required"


class PrivacyViolation(SCMEError):
    code = "privacy_violation"


def retry(fn, attempts: int = 3, base_delay: float = 1.0, retry_on=(OSError, TimeoutError), log=None):
    """Ejecuta fn con como máximo `attempts` intentos (1 + 2 reintentos por defecto).

    Solo reintenta errores transitorios; un SCMEError de validación, presupuesto o
    consentimiento no se reintenta porque repetirlo no cambia el resultado.
    """
    last = None
    for attempt in range(1, attempts + 1):
        try:
            return fn()
        except (BudgetBlocked, PublicationBlocked, ConsentRequired, ValidationFailed, PrivacyViolation):
            raise
        except retry_on as exc:  # transitorio
            last = exc
            if log:
                log("retry", attempt=attempt, error=str(exc))
            if attempt < attempts:
                time.sleep(base_delay * attempt)
    raise SCMEError(f"Falló tras {attempts} intentos: {last}", action="Revisa el registro y reanuda con --resume.", code="retries_exhausted")
