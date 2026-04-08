import unittest

from core.rules_engine import RulesEngine


class DummyElement:
    def __init__(self):
        self.element_type = "muro"
        self.source_layer = "ARQ_MUROS"
        self.geometry_type = "line"
        self.length = 10.0
        self.area = 0.0
        self.width = None
        self.height = None
        self.thickness = None
        self.quantity = 1
        self.source_notes = []


class TestRules(unittest.TestCase):
    def test_muro_rule(self):
        engine = RulesEngine("data/rules.json")
        results, observations = engine.apply([DummyElement()])

        self.assertEqual(observations, [])
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["partida"], "MURO DE LADRILLO")
        self.assertAlmostEqual(results[0]["cantidad"], 24.0, places=4)


if __name__ == "__main__":
    unittest.main()
