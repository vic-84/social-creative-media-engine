"""M23: marcas separadas y versionadas."""
import unittest

from _helpers import load, workdir
from scme.brand import BrandStore


class BrandTests(unittest.TestCase):
    def test_create_update_rollback_isolation(self):
        st = BrandStore(workdir("brand"))
        base = load("brand.example.json")
        st.create("taller-a", base)
        st.create("marca-b", {**base, "name": "Marca B", "palette": ["#000000", "#FFFFFF", "#FF0000"]})
        st.update("taller-a", {"tone": "directo"}, "ajuste de tono aprobado", "usuario")
        self.assertEqual(st.get("taller-a")["version"], 2)
        self.assertEqual(st.get("taller-a")["tone"], "directo")
        self.assertEqual(st.get("marca-b")["tone"], base["tone"])
        st.rollback("taller-a", 1)
        cur = st.get("taller-a")
        self.assertEqual((cur["version"], cur["tone"], cur["restored_from"]), (3, base["tone"], 1))
        self.assertEqual(st.list(), ["marca-b", "taller-a"])

    def test_validation(self):
        st = BrandStore(workdir("brand-bad"))
        with self.assertRaises(ValueError):
            st.create("x", {"name": "X", "tone": "t", "palette": ["rojo"]})
        with self.assertRaises(ValueError):
            st.create("Bad Id", load("brand.example.json"))


if __name__ == "__main__":
    unittest.main()
