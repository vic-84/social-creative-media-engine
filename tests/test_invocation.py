"""Invocación vacía/directa/inteligente/híbrida y Topic Engine (M12)."""
import unittest

import _helpers  # noqa: F401  (agrega scripts/ al path)

from scme.invocation import classify_topic, dialog, resolve


class InvocationTests(unittest.TestCase):
    def test_empty(self):
        cfg = resolve([])
        self.assertEqual(cfg["invocation"], "vacia")
        self.assertEqual(cfg["missing"], ["tema"])
        self.assertEqual(cfg["params"]["modo"], "completo")
        self.assertIn("COMPLETO", dialog())
        self.assertIn("¿de qué tema", dialog())

    def test_direct_respected(self):
        cfg = resolve(['tema=Cómo se forma un arcoíris', "formato=carrusel", "estilo=acuarela", "voz=propia", "objetivo=compartidos"])
        p = cfg["params"]
        self.assertEqual(cfg["invocation"], "directa")
        self.assertEqual((p["formato"], p["estilo"], p["voz"], p["objetivo"]), ("carrusel", "acuarela", "propia", "compartidos"))
        self.assertEqual(sorted(cfg["explicit"]), ["estilo", "formato", "objetivo", "tema", "voz"])
        explicit = [d for d in cfg["decisions"] if d["origen"] == "explicito"]
        self.assertEqual(len(explicit), 4)
        self.assertNotIn("M16", cfg["modules"])  # carrusel no carga retención de video
        self.assertLess(len(cfg["modules"]), 42)

    def test_intelligent_declares_decisions(self):
        cfg = resolve(["haz un video sobre si podría haber vida en Europa, la luna de Júpiter"])
        self.assertEqual(cfg["invocation"], "inteligente")
        self.assertEqual(cfg["topic"]["category"], "ciencia_hipotetica")
        self.assertTrue(cfg["topic"]["requires_research"])
        self.assertTrue(all(d["motivo"] for d in cfg["decisions"]))
        self.assertIn("M01", cfg["modules"])
        self.assertTrue(cfg["topic"]["central_question"].startswith("¿Podría"))

    def test_hybrid(self):
        cfg = resolve(["duracion=45", "reel con mi voz sobre el origen de la serigrafía"])
        self.assertEqual(cfg["invocation"], "hibrida")
        self.assertEqual(cfg["params"]["duracion"], 45)
        self.assertEqual(cfg["params"]["voz"], "propia")

    def test_bad_value(self):
        with self.assertRaises(ValueError):
            resolve(["tema=x", "formato=pelicula"])

    def test_topic_classification(self):
        self.assertEqual(classify_topic("El pedido de playeras de mi taller")[0], "negocio_propio")
        self.assertEqual(classify_topic("Cómo hacer pan paso a paso")[0], "tutorial")
        self.assertEqual(classify_topic("La historia de los mayas")[0], "historia")
        # Regresión hallada en evals: una pregunta «por qué» sobre un fenómeno físico es ciencia, no curiosidad.
        self.assertEqual(classify_topic("Por qué se forma la escarcha en las ventanas")[0], "ciencia")


if __name__ == "__main__":
    unittest.main()
