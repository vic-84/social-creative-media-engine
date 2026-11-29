"""M25."""
import unittest

import _helpers  # noqa: F401  (agrega scripts/ al path)

from scme.social_text import check_caption


class SocialTextTests(unittest.TestCase):
    def test_ok(self):
        self.assertTrue(check_caption("Por qué el cielo es azul: el aire dispersa más la luz azul. #ciencia #luz")["ok"])

    def test_promises_and_hashtags(self):
        rep = check_caption("Este video se hará viral " + " ".join(f"#t{i}" for i in range(8)))
        self.assertFalse(rep["ok"])
        self.assertTrue(rep["warnings"])


if __name__ == "__main__":
    unittest.main()
