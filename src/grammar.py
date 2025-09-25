from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, List, Set, Tuple, Iterable

EPSILONS = {"ε", "EPS", "epsilon", "EPSILON"}

def is_nonterminal(symbol: str) -> bool:
    # Convención: un NoTerminal inicia con mayúscula
    return len(symbol) > 0 and symbol[0].isupper()

def is_epsilon(symbol: str) -> bool:
    return symbol in EPSILONS

@dataclass(frozen=True)
class Production:
    left: str
    right: Tuple[str, ...]  # secuencia de símbolos (terminales o NoTerminales)

@dataclass
class Grammar:
    start_symbol: str
    productions: List[Production] = field(default_factory=list)

    @property
    def nonterminals(self) -> List[str]:
        return sorted({p.left for p in self.productions})

    @property
    def terminals(self) -> List[str]:
        syms = set()
        for p in self.productions:
            for s in p.right:
                if not is_nonterminal(s) and not is_epsilon(s):
                    syms.add(s)
        return sorted(syms)

    @staticmethod
    def from_rules(rules: List[Tuple[str, Iterable[Iterable[str]]]]) -> "Grammar":
        """
        Construye desde una lista de pares (A, [α1, α2, ...]), donde cada αi es un iterable de símbolos.
        El primer A encontrado se toma como símbolo inicial.
        """
        prods: List[Production] = []
        start = rules[0][0] if rules else None
        for A, alts in rules:
            for alt in alts:
                right = tuple(sym for sym in alt) or tuple(["ε"])  # vacío -> ε
                prods.append(Production(A, right))
        return Grammar(start_symbol=start, productions=prods)

    @staticmethod
    def parse_g_file(text: str) -> "Grammar":
        """
        Formato:
            A -> x y z | B c | ε
        - símbolos separados por espacios
        - alternativas con |
        - ε, EPS o epsilon para épsilon
        - primer NoTerminal que aparezca a la izquierda es el inicial
        """
        prods: List[Production] = []
        start: str | None = None
        for raw_line in text.splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            if "->" not in line:
                raise ValueError(f"Línea inválida (falta '->'): {raw_line!r}")
            left, rside = [part.strip() for part in line.split("->", 1)]
            if start is None:
                start = left
            for alt in rside.split("|"):
                symbols = alt.strip().split()
                if len(symbols) == 0:
                    symbols = ["ε"]
                prods.append(Production(left, tuple(symbols)))
        if start is None:
            raise ValueError("No se encontraron producciones.")
        return Grammar(start_symbol=start, productions=prods)
