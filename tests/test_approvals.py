"""M10, R13: nada se publica en v1.0.0."""
import unittest

from _helpers import workdir
from scme.approvals import Approvals
from scme.errors import PublicationBlocked


class ApprovalTests(unittest.TestCase):
    def test_publish_always_blocked(self):
        a = Approvals(workdir("approvals"))
        with self.assertRaises(PublicationBlocked) as ctx:
            a.publish("reel-01", "instagram")
        self.assertIn("Sin aprobación", ctx.exception.message)
        a.approve("reel-01", "instagram", "2026-12-01 13:00", "usuario")
        with self.assertRaises(PublicationBlocked) as ctx:
            a.publish("reel-01", "instagram")
        self.assertIn("no publica", ctx.exception.message)
        self.assertIn("manual", ctx.exception.action)

    def test_approval_bound_to_reviewed_version(self):
        d = workdir("approvals-version")
        final = d / "deliverables" / "reel.mp4"
        final.parent.mkdir(parents=True)
        final.write_bytes(b"version revisada")
        a = Approvals(d)
        entry = a.approve("reel-01", "instagram", "2026-12-01 13:00", "usuario", file=final)
        self.assertEqual(entry["file"], "deliverables/reel.mp4")
        with self.assertRaises(PublicationBlocked) as ctx:
            a.publish("reel-01", "instagram")
        self.assertIn("no publica", ctx.exception.message)  # misma versión: llega al bloqueo de diseño
        final.write_bytes(b"version editada despues")
        with self.assertRaises(PublicationBlocked) as ctx:
            a.publish("reel-01", "instagram")
        self.assertIn("cambió después de aprobarse", ctx.exception.message)
        with self.assertRaises(ValueError):
            a.approve("reel-02", "instagram", "mañana", "usuario", file=d / "no-existe.mp4")

    def test_approval_requires_fields(self):
        with self.assertRaises(ValueError):
            Approvals(workdir("approvals-bad")).approve("reel", "", "mañana", "usuario")


if __name__ == "__main__":
    unittest.main()
