"""Perfil base del usuario: se pregunta una sola vez y sirve en todos los proyectos.

Vive en ~/.scme/perfil.json (o SCME_HOME), fuera de la skill y de los proyectos, así que no entra en ningún ZIP. Orienta
las piezas del nicho del usuario; no limita los temas que puede pedir.
"""
from __future__ import annotations

import os
from pathlib import Path

from .errors import ValidationFailed
from .project import ensure_outside_skill
from .util import load_json, now_iso, save_json

QUESTIONS = (
    ("nicho", "¿A qué te dedicas o de qué trata tu cuenta?"),
    ("ofrece", "¿Qué productos o servicios ofreces y con qué técnicas?"),
    ("zona", "¿En qué ciudad, estado y país trabajas, y en qué idioma le hablas a tu público?"),
    ("cliente", "¿Quién te compra o te sigue?"),
    ("condiciones", "Si vendes: ¿pedido mínimo, tiempo de entrega y garantía?"),
    ("redes", "¿En qué redes publicas y qué buscas: ventas, seguidores, mensajes…?"),
    ("cuentas", "¿Qué cuentas quieres que revise? Pasa el enlace o @usuario de cada una, tuyas o de otros."),
    ("tono", "¿Cómo te gusta hablar, y qué palabras o temas evitas?"),
)
KEYS = tuple(k for k, _ in QUESTIONS)


def folder() -> Path:
    return ensure_outside_skill(os.environ.get("SCME_HOME") or Path.home() / ".scme")


def get() -> dict | None:
    """Perfil guardado, {"omitido": True} si el usuario no quiso darlo, o None si nunca se preguntó."""
    path = folder() / "perfil.json"
    return load_json(path) if path.exists() else None


def _write(data: dict, reason: str) -> dict:
    root = folder()
    done = [int(p.stem.split("-v")[-1]) for p in (root / "versiones").glob("perfil-v*.json")]
    version = max(done, default=0) + 1
    data = {**data, "version": version, "actualizado": now_iso(), "motivo": reason}
    save_json(root / "versiones" / f"perfil-v{version}.json", data)
    save_json(root / "perfil.json", data)
    return data


def save(values: dict, reason: str = "") -> dict:
    """Guarda o cambia solo las claves dadas. Un valor vacío borra esa clave. Lo único obligatorio es el nicho."""
    unknown = sorted(set(values) - set(KEYS))
    if unknown:
        raise ValidationFailed(f"Datos desconocidos: {', '.join(unknown)}.", action="Usa: " + ", ".join(KEYS) + ".")
    data = {k: v for k, v in (get() or {}).items() if k in KEYS}
    data.update({k: str(v).strip() for k, v in values.items()})
    data = {k: v for k, v in data.items() if v}
    if not data.get("nicho"):
        raise ValidationFailed("Falta el nicho.", action='Ejemplo: perfil guardar nicho="repostería casera"')
    return _write(data, reason or "datos dados por el usuario")


def skip() -> dict:
    current = get()
    return current if current else _write({"omitido": True}, "el usuario prefirió no darlo")


def forget() -> bool:
    """Borra el perfil y sus versiones; la próxima vez se vuelve a preguntar."""
    root = folder()
    files = [root / "perfil.json", *(root / "versiones").glob("perfil-v*.json")]
    found = [p for p in files if p.exists()]
    for p in found:
        p.unlink()
    return bool(found)


ACCESS = ("elige cómo verla: a) abro tu navegador con tu sesión y solo leo (si aquí hay navegador), b) mandas capturas o el archivo de estadísticas, "
          "c) reviso solo lo público, que suele ser poco. No me des tu contraseña")


def account() -> str:
    """Pedido de cuenta y acceso, cuando ya se conoce el negocio pero no qué cuenta revisar."""
    return "\n".join([
        "ALTO: falta saber qué cuenta revisar. Haz SOLO esta pregunta y espera la respuesta:",
        f"  ¿Qué cuentas quieres que revise o evalúe? Pasa el enlace o @usuario, tuyas o de otros. Para la tuya, {ACCESS}.",
        "Si el perfil ya menciona una cuenta, propónla para confirmar.",
        "Guardar: perfil guardar cuentas=\"instagram @…; …\" · Si no quiere: perfil guardar cuentas=\"ninguna\"",
    ])


def essential() -> str:
    """Lo mínimo para investigar o dar ideas: sin esto se acaba suponiendo el negocio o el país."""
    return "\n".join([
        "ALTO: faltan los datos de la cuenta. Haz SOLO estas preguntas, termina tu mensaje ahí y espera la respuesta. No busques ni des ideas todavía:",
        "  1. ¿De qué trata tu cuenta y qué ofreces?",
        "  2. ¿En qué ciudad, estado y país trabajas, y en qué idioma publicas?",
        "  3. ¿Quién te compra o te sigue, y qué buscas ahora: seguidores, mensajes o ventas?",
        f"  4. ¿Qué cuentas quieres que revise? Pasa el enlace o @usuario, tuyas o de otros. Para la tuya, {ACCESS}.",
        "Lo que sepas por la memoria del chat proponlo para confirmar; no lo des por respondido ni deduzcas el país por el idioma.",
        "Guardar: perfil guardar nicho=\"…\" ofrece=\"…\" zona=\"…\" cliente=\"…\" redes=\"…\" cuentas=\"…\" · Si no quiere responder: perfil omitir",
    ])


def card() -> str:
    """Una línea para pegar donde la skill no puede recordar (chat normal, otro equipo)."""
    data = get() or {}
    if not data.get("nicho"):
        raise ValidationFailed("Aún no hay perfil.", action="Guárdalo con: perfil guardar nicho=\"…\"")
    return "Mi perfil para SCME: " + " | ".join(f"{k}: {data[k]}" for k in KEYS if data.get(k))


def questions() -> str:
    return "\n".join([
        "PRIMERA VEZ · datos base (se preguntan una sola vez; responde todo en un mensaje y salta lo que quieras):",
        *(f"  {i}. {text}" for i, (_, text) in enumerate(QUESTIONS, 1)),
        "Guardar: perfil guardar nicho=\"…\" ofrece=\"…\" · No quiere darlos: perfil omitir",
    ])


def summary(data: dict) -> str:
    missing = [k for k in KEYS if k not in data]
    lines = ["PERFIL BASE del usuario (no volver a preguntarlo):", *(f"  {k}: {data[k]}" for k in KEYS if k in data)]
    if missing:
        lines.append("  sin dato: " + ", ".join(missing) + " (no inventar; preguntar solo si la pieza lo necesita)")
    if "zona" not in data:
        lines.append("  Sin zona: no supongas el país por el idioma; pregúntala antes de investigar precios, fechas o competencia.")
    lines.append("Úsalo si la pieza es de su nicho. Si pide otro tema, trabájalo normal y no metas su negocio.")
    return "\n".join(lines)


def notice() -> str:
    data = get()
    if data is None:
        return questions()
    return "" if data.get("omitido") else summary(data)
