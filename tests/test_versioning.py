"""M31, T08."""
import json
import shutil
import unittest

from _helpers import SKILL, workdir
from scme import versioning
from scme.util import sha256


class VersioningTests(unittest.TestCase):
    def test_snapshot_and_rollback(self):
        d = workdir("versions")
        f = d / "plan.json"
        f.write_text('{"v": 1}', encoding="utf-8")
        v1 = versioning.snapshot(d, "plan.json", "inicial")
        h1 = sha256(f)
        f.write_text('{"v": 2}', encoding="utf-8")
        versioning.snapshot(d, "plan.json", "cambio")
        r = versioning.rollback(d, "plan.json", v1["version"])
        self.assertEqual(sha256(f), h1)
        self.assertEqual(len(versioning.versions(d, "plan.json")), 3)  # v1, v2 y respaldo previo al rollback
        self.assertEqual(r["backup_of_current"], 3)

    def test_migration(self):
        data, steps = versioning.migrate_project({"schema_version": "0.9", "parametros": {"formato": "reel"}})
        self.assertEqual((data["schema_version"], data["params"]["formato"]), ("1.0", "reel"))
        self.assertEqual(steps, ["0.9 → 1.0"])
        with self.assertRaises(ValueError):
            versioning.migrate_project({"schema_version": "0.1"})

    def test_update_is_planned_then_applied_with_backup(self):
        work = workdir("update")
        cur, new = work / "actual", work / "nueva"
        for d in (cur, new):
            shutil.copytree(SKILL, d, ignore=shutil.ignore_patterns("__pycache__", "tests", "references", ".git"))
        # Regresión: una instalación por `git clone` trae .git con objetos de solo lectura; el gestor no debe tocarlos.
        git_obj = cur / ".git" / "objects" / "ab" / "objeto"
        git_obj.parent.mkdir(parents=True)
        git_obj.write_text("x", encoding="utf-8")
        import os, stat
        os.chmod(git_obj, stat.S_IREAD)
        (new / "VERSION").write_text("1.0.1\n", encoding="utf-8")
        (new / "CHANGELOG-extra.md").write_text("nuevo", encoding="utf-8")
        plan = versioning.plan_update(new, cur)
        self.assertEqual(plan["new"], "1.0.1")
        self.assertIn("CHANGELOG-extra.md", plan["added"])
        self.assertIn("VERSION", plan["changed"])
        self.assertEqual((cur / "VERSION").read_text(encoding="utf-8").strip(), plan["current"])  # nada aplicado aún
        res = versioning.apply_update(new, cur, work / "backups")
        self.assertEqual((cur / "VERSION").read_text(encoding="utf-8").strip(), "1.0.1")
        self.assertFalse(any(".git" in f for f in plan["added"] + plan["changed"] + plan["removed"]))
        back = versioning.rollback_update(res["backup"], cur)
        self.assertEqual(back["version"], plan["current"])
        self.assertTrue(git_obj.exists(), "el rollback no debe borrar .git")
        os.chmod(git_obj, stat.S_IWRITE | stat.S_IREAD)

    def test_skill_versions(self):
        v = versioning.skill_versions()
        self.assertEqual(len(v["modules"]), 42)


if __name__ == "__main__":
    unittest.main()
