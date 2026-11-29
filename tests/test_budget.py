"""M28, T06, R12."""
import unittest

from _helpers import workdir
from scme.budget import Budget
from scme.errors import BudgetBlocked


class BudgetTests(unittest.TestCase):
    def test_zero_by_default_blocks(self):
        b = Budget(workdir("budget-zero"))
        with self.assertRaises(BudgetBlocked):
            b.charge("servicio_remoto", 5.0, "video IA")
        with self.assertRaises(BudgetBlocked):
            b.charge("servicio_remoto", None, "tarifa desconocida")
        self.assertEqual(b.charge("blender", 0, "render")["status"], "local_sin_costo")

    def test_authorized(self):
        b = Budget(workdir("budget-auth"))
        b.estimate("servicio_remoto", 2, 2.5, "2 clips")
        b.authorize(10, "2 clips de prueba", "usuario")
        b.charge("servicio_remoto", 5, "clips")
        self.assertEqual(b.remaining, 5)
        with self.assertRaises(BudgetBlocked):
            b.charge("servicio_remoto", 6, "excede")
        with self.assertRaises(ValueError):
            b.authorize(5, "", "")


if __name__ == "__main__":
    unittest.main()
