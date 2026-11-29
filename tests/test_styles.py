"""Catálogos M33, M34 y estilos vocales."""
import unittest

import _helpers  # noqa: F401  (agrega scripts/ al path)

from scme import styles


class StylesTests(unittest.TestCase):
    def test_catalogs_valid(self):
        self.assertEqual(styles.validate_catalogs(), [])

    def test_aliases_and_dedup(self):
        self.assertEqual(styles.find_style("render 3d realista")["id"], "3d_realista")
        self.assertEqual(styles.find_style("3D realista")["id"], "3d_realista")
        self.assertEqual(styles.find_style("minecraft")["id"], "voxel_clasico")
        self.assertNotEqual(styles.find_style("voxel isométrico")["id"], styles.find_style("3d isométrico")["id"])

    def test_selection_modes(self):
        self.assertEqual(styles.select_style("acuarela", None, "ciencia")["selection_mode"], "manual")
        self.assertEqual(styles.select_style("inteligente", None, "ciencia")["id"], "3d_tecnico")
        hib = styles.select_style("voxel", None, "tutorial")
        self.assertEqual(hib["selection_mode"], "hibrida")
        self.assertEqual(hib["family"], "voxel")
        mix = styles.select_style("documental+acuarela", None, "historia")
        self.assertEqual(mix["selection_mode"], "hibrida")
        exp = styles.select_style("inteligente", "experimental", "ciencia")
        self.assertTrue(exp["experimental"])
        self.assertNotEqual(exp["family"], styles.suggest_styles("ciencia")[0]["family"])
        self.assertEqual(styles.select_style("personalizado:collage de recortes de revista", None, "otro")["id"], "personalizado")

    def test_original_assets_restriction(self):
        for sid in ("voxel_clasico", "urbano_videojuego_tropical"):
            self.assertTrue(any("assets oficiales" in r for r in styles.find_style(sid)["restrictions"]))

    def test_animation_kinds(self):
        self.assertEqual(styles.animation_kind("ken_burns"), "camera_move")
        self.assertEqual(styles.animation_kind("character_animation"), "real_animation")
        self.assertEqual(styles.find_animation("lip_sync")["status_v1"], "bloqueado")
        pick = styles.select_animation("inteligente", "ciencia")
        self.assertEqual(pick["status_v1"], "implementado")

    def test_voice_styles(self):
        self.assertEqual(len(styles.catalog("voice-styles")["styles"]), 16)
        self.assertEqual(set(styles.catalog("voice-styles")["modes"]), {"manual", "inteligente", "hibrida", "adaptativa", "personalizada"})


if __name__ == "__main__":
    unittest.main()
