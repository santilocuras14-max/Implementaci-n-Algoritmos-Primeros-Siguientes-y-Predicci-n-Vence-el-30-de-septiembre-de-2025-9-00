import unittest
from src.grammar import Grammar
from src.algorithms import compute_first, compute_follow, compute_predict, build_ll1_table

class AlgoTests(unittest.TestCase):
    def test_simple_ll1(self):
        g = Grammar.parse_g_file("""
        S -> A a | b
        A -> c | ε
        """)
        FIRST = compute_first(g)
        FOLLOW = compute_follow(g, FIRST)
        PREDICT = compute_predict(g, FIRST, FOLLOW)
        table, conflicts = build_ll1_table(g, PREDICT)

        self.assertIn("S", FIRST)
        self.assertIn("A", FIRST)
        self.assertIn("ε", FIRST["A"])
        self.assertIn("$", FOLLOW["S"])
        self.assertFalse(conflicts)  # debería ser LL(1)

    def test_presentacion6_like(self):
        g = Grammar.parse_g_file("""
        A -> a B C
        B -> b bas | big C boss
        C -> ε | c
        """)
        FIRST = compute_first(g)
        FOLLOW = compute_follow(g, FIRST)
        PREDICT = compute_predict(g, FIRST, FOLLOW)
        table, conflicts = build_ll1_table(g, PREDICT)

        # Comprobaciones básicas de cálculo
        self.assertIn("a", FIRST["A"])
        self.assertIn("$", FOLLOW["A"])
        # Puede no ser LL(1) dependiendo de combinaciones; no afirmamos sobre conflictos.

if __name__ == "__main__":
    unittest.main()
