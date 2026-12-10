"""Voz: aprendizaje de escritura (M39), gestor de muestras y consentimiento (M40), feedback y versiones (M42).

Esto actualiza un PERFIL DE ESCRITURA y preferencias. No entrena ni clona ninguna voz.
"""
from __future__ import annotations

import json
import re
import shutil
from collections import Counter
from pathlib import Path

from .errors import ConsentRequired
from .util import SKILL_ROOT, load_json, normalize, now_iso, save_json, sha256

DIRS = ("profiles", "samples", "transcriptions", "feedback", "quality-reports", "versions", "consent")
SCOPES = ("escritura", "muestras")
STOP = set("de la que el en y a los se del las un por con no una su para es al lo como mas pero sus le ya o este si porque esta entre cuando muy sin sobre tambien me hasta hay donde quien desde todo nos durante todos uno les ni contra otros ese eso ante ellos e esto mi antes algunos que unos yo otro otras otra el tanto esa estos mucho quienes nada muchos cual poco ella estar estas algunas algo nosotros".split())


class VoiceStore:
    def __init__(self, private_dir):
        self.root = Path(private_dir)
        self.consent_file = self.root / "consent" / "consent.json"
        self.profile_file = self.root / "profiles" / "voice-profile.json"

    # Estructura y consentimiento (M40) ---------------------------------
    def init(self):
        for d in DIRS:
            (self.root / d).mkdir(parents=True, exist_ok=True)
        ignore = self.root/".gitignore"
        if not ignore.exists():
            ignore.write_text("".join("/"+name+"/\n" for name in DIRS),encoding="utf8")
        if not self.consent_file.exists():
            save_json(self.consent_file, {"opt_in": False, "scope": [], "learning_enabled": False, "history": []})
        return self.root

    def consent_data(self):
        return load_json(self.consent_file, default={"opt_in": False, "scope": [], "learning_enabled": False, "history": []})

    def consent(self, scope: list[str], yes: bool):
        if not yes:
            raise ConsentRequired("El consentimiento requiere la aceptación explícita del usuario (--yes).")
        bad = [s for s in scope if s not in SCOPES]
        if bad:
            raise ValueError(f"Alcances inválidos: {bad}. Opciones: {SCOPES}")
        data = self.consent_data()
        data.update(opt_in=True, scope=sorted(set(scope)), learning_enabled=True, date=now_iso(), revoked=None)
        data["history"].append({"date": now_iso(), "action": "consent", "scope": data["scope"]})
        save_json(self.consent_file, data)
        if "escritura" in scope and not self.profile_file.exists():
            base = load_json(SKILL_ROOT / "templates" / "voice-profile.example.json")
            base.update(version=1, created=now_iso(), status="provisional", examples=[])
            self._write_version(base, "perfil inicial provisional", approved=True)
        return data

    def revoke(self):
        data = self.consent_data()
        data.update(opt_in=False, learning_enabled=False, revoked=now_iso())
        data["history"].append({"date": now_iso(), "action": "revoke"})
        save_json(self.consent_file, data)
        return data

    def require(self, scope: str):
        data = self.consent_data()
        if not data.get("opt_in") or scope not in data.get("scope", []) or data.get("revoked"):
            raise ConsentRequired(f"No hay consentimiento con alcance «{scope}».",
                                  action="Pregunta al usuario; si acepta: scme.py voice consent --yes --scope " + scope)
        if not data.get("learning_enabled"):
            raise ConsentRequired("El aprendizaje está desactivado.", action="scme.py voice enable si el usuario lo pide.")

    def disable(self):
        data = self.consent_data()
        data["learning_enabled"] = False
        data["history"].append({"date": now_iso(), "action": "disable"})
        save_json(self.consent_file, data)

    def enable(self):
        data = self.consent_data()
        if not data.get("opt_in"):
            raise ConsentRequired("No hay consentimiento previo.")
        data["learning_enabled"] = True
        data["history"].append({"date": now_iso(), "action": "enable"})
        save_json(self.consent_file, data)

    def add_sample(self, file, note: str = "") -> dict:
        self.require("muestras")
        src = Path(file)
        dst = self.root / "samples" / (sha256(src) + src.suffix.lower())
        shutil.copy2(src, dst)  # copia: el original del usuario no se toca
        index_file = self.root / "samples" / "index.json"
        index = load_json(index_file, default={"samples": []})
        entry = {"file": dst.name, "sha256": sha256(dst), "added": now_iso(), "note": note, "allowed_use": "perfil de escritura y evaluación de calidad; sin envío externo"}
        index["samples"].append(entry)
        save_json(index_file, index)
        return entry

    def delete_samples(self, yes: bool) -> dict:
        if not yes:
            raise ConsentRequired("Borrar muestras requiere confirmación explícita (--yes).")
        removed = 0
        for sub in ("samples", "transcriptions"):
            for p in (self.root / sub).glob("*"):
                if p.is_file():
                    if p.name != "index.json":
                        removed += 1
                    p.unlink()
        data = self.consent_data()
        data["history"].append({"date": now_iso(), "action": "delete_samples", "files_removed": removed})
        save_json(self.consent_file, data)
        return {"removed": removed}

    # Análisis de escritura (M39) ---------------------------------------
    @staticmethod
    def analyze(text: str) -> dict:
        sentences = [s for s in re.split(r"[.!?¿¡/\n]+", text) if s.strip()]
        words = re.findall(r"[a-záéíóúñü]+", text.lower())
        content = [w for w in words if normalize(w) not in STOP and len(w) > 2]
        first = sum(1 for w in words if w in ("yo", "mi", "me", "lo", "hice", "centré", "puse", "reviso", "ajusté"))
        second = sum(1 for w in words if w in ("tú", "tu", "te", "mira", "fíjate", "guarda", "mándame", "escríbeme", "sígueme"))
        return {"sentences": len(sentences), "avg_sentence_words": round(len(words) / max(1, len(sentences)), 1),
                "top_words": [w for w, _ in Counter(content).most_common(12)], "first_person_markers": first,
                "second_person_markers": second, "questions": text.count("?")}

    # Perfil, feedback y versiones (M42) --------------------------------
    def profile(self) -> dict:
        return load_json(self.profile_file)

    def versions(self) -> list[int]:
        return sorted(int(p.stem.split("-v")[-1]) for p in (self.root / "versions").glob("voice-profile-v*.json"))

    def _write_version(self, prof: dict, reason: str, approved: bool):
        save_json(self.root / "versions" / f"voice-profile-v{prof['version']}.json", prof)
        save_json(self.profile_file, prof)
        with open(self.root / "feedback" / "feedback.jsonl", "a", encoding="utf-8") as fh:
            fh.write(json.dumps({"date": now_iso(), "change": reason, "approved": approved, "applied_version": prof["version"]}, ensure_ascii=False) + "\n")

    @staticmethod
    def apply_changes(prof: dict, spec: str) -> dict:
        """spec: 'campo+=valor; campo-=valor; campo=valor' (listas con += / -=)."""
        prof = json.loads(json.dumps(prof))
        for part in [p.strip() for p in spec.split(";") if p.strip()]:
            if part.startswith("pronuncia "):
                term, sep, spoken = part[10:].partition("=")
                if not sep or not term.strip() or not spoken.strip():
                    raise ValueError("Usa pronuncia palabra=lectura")
                prof.setdefault("pronunciations", {})[term.strip().casefold()] = spoken.strip()
                continue
            m = re.match(r"^([a-z_]+)\s*(\+=|-=|=)\s*(.+)$", part)
            if not m:
                raise ValueError(f"Cambio inválido: {part}")
            field, op, value = m.groups()
            value = value.strip()
            if field in ("version","created","updated","pronunciations","last_change","restored_from"):
                raise ValueError("Campo gestionado por el historial o el diccionario")
            if field in ("speed","pause_ms","voice_style") and op!="=":
                raise ValueError("Usa = para esta preferencia")
            if field=="speed" and not .7<=float(value)<=1.4:
                raise ValueError("Velocidad fuera de rango")
            if field=="pause_ms" and not 0<=int(value)<=2000:
                raise ValueError("Pausa fuera de rango")
            if op == "=":
                prof[field] = int(value) if value.isdigit() else value
            else:
                lst = list(prof.get(field) or [])
                if op == "+=" and value not in lst:
                    lst.append(value)
                if op == "-=" and value in lst:
                    lst.remove(value)
                prof[field] = lst
        return prof

    def feedback(self, change: str, reason: str, approved: bool) -> dict:
        self.require("escritura")
        if not approved:
            with open(self.root / "feedback" / "feedback.jsonl", "a", encoding="utf-8") as fh:
                fh.write(json.dumps({"date": now_iso(), "change": change, "reason": reason, "approved": False, "applied_version": None}, ensure_ascii=False) + "\n")
            return {"status": "propuesta", "message": "Corrección registrada como propuesta; el perfil no cambió."}
        prof = self.apply_changes(self.profile(), change)
        prof["version"] = max(self.versions() or [0]) + 1
        prof["updated"] = now_iso()
        prof["last_change"] = {"change": change, "reason": reason}
        prof.pop("restored_from", None)
        self._write_version(prof, f"{change} — {reason}", approved=True)
        return {"status": "aplicado", "version": prof["version"], "message": f"Perfil de escritura actualizado a v{prof['version']} (no es entrenamiento de voz)."}

    def erase_profile(self, yes: bool):
        if not yes:
            raise ConsentRequired("Confirma borrar perfil, versiones y feedback con --yes.")
        if not self.consent_file.is_file():
            raise ValueError("No es un almacén de voz inicializado")
        self.revoke()
        paths = [self.profile_file, self.root/"feedback"/"feedback.jsonl"]
        paths.extend((self.root/"versions").glob("voice-profile-v*.json"))
        removed = 0
        for p in paths:
            if p.is_file() and p.resolve().is_relative_to(self.root.resolve()):
                p.unlink()
                removed += 1
        return {"removed":removed,"samples_and_productions":"se conservan por separado"}

    def load_version(self, v: int) -> dict:
        return load_json(self.root / "versions" / f"voice-profile-v{v}.json")

    def diff(self, a: int, b: int) -> dict:
        pa, pb = self.load_version(a), self.load_version(b)
        skip = {"version", "updated", "created", "last_change", "restored_from"}
        return {k: {"v%d" % a: pa.get(k), "v%d" % b: pb.get(k)} for k in sorted(set(pa) | set(pb)) if k not in skip and pa.get(k) != pb.get(k)}

    def rollback(self, v: int) -> dict:
        self.require("escritura")
        prof = self.load_version(v)
        prof["version"] = max(self.versions()) + 1
        prof["restored_from"] = v
        prof["updated"] = now_iso()
        self._write_version(prof, f"rollback a v{v}", approved=True)
        return {"status": "restaurado", "version": prof["version"], "restored_from": v}
