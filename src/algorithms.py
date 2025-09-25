from __future__ import annotations
from typing import Dict, List, Set, Tuple
from .grammar import Grammar, Production, is_nonterminal, is_epsilon, EPSILONS

def compute_first(grammar: Grammar) -> Dict[str, Set[str]]:
    """
    FIRST para:
      - cada NoTerminal A (clave: A)
      - cada secuencia (tupla) de símbolos α (clave: "α" como string-join con espacio)
    Estrategia iterativa hasta punto fijo.
    """
    FIRST: Dict[str, Set[str]] = {A: set() for A in grammar.nonterminals}
    # FIRST para terminales y ε se computa "on the fly"
    changed = True
    while changed:
        changed = False
        for p in grammar.productions:
            A = p.left
            before = len(FIRST[A])
            # Añadir FIRST de la derecha
            seq_first = first_of_sequence(p.right, FIRST, grammar)
            FIRST[A].update(seq_first - EPSILONS)  # terminales
            if any(sym in EPSILONS for sym in seq_first):
                FIRST[A].add("ε")
            changed = changed or (len(FIRST[A]) != before)
    return FIRST

def first_of_sequence(seq: Tuple[str, ...], FIRST: Dict[str, Set[str]], grammar: Grammar) -> Set[str]:
    """
    FIRST(α1 α2 ... αk)
    """
    result: Set[str] = set()
    if len(seq) == 0:
        return {"ε"}
    for i, X in enumerate(seq):
        if is_epsilon(X):
            result.add("ε")
            # continuar para permitir ε de prefijos
            break
        elif not is_nonterminal(X):
            # terminal
            result.add(X)
            break
        else:
            # NoTerminal
            Xfirst = FIRST.get(X, set())
            result.update(Xfirst - {"ε"})
            if "ε" in Xfirst:
                if i == len(seq) - 1:
                    result.add("ε")
                else:
                    continue
            else:
                break
    return result

def compute_follow(grammar: Grammar, FIRST: Dict[str, Set[str]] | None = None) -> Dict[str, Set[str]]:
    """
    FOLLOW(A) para todos los A.
    """
    if FIRST is None:
        FIRST = compute_first(grammar)

    FOLLOW: Dict[str, Set[str]] = {A: set() for A in grammar.nonterminals}
    FOLLOW[grammar.start_symbol].add("$")
    changed = True
    while changed:
        changed = False
        for p in grammar.productions:
            A, beta = p.left, p.right
            trailer = FOLLOW[A].copy()
            # recorrer beta de derecha a izquierda
            for X in reversed(beta):
                if is_nonterminal(X):
                    before = len(FOLLOW[X])
                    FOLLOW[X].update(trailer)
                    # actualizar trailer
                    Xfirst = FIRST.get(X, set())
                    if "ε" in Xfirst:
                        trailer = (trailer | (Xfirst - {"ε"}))
                    else:
                        trailer = (Xfirst - {"ε"})
                    changed = changed or (len(FOLLOW[X]) != before)
                else:
                    # X es terminal o ε
                    if is_epsilon(X):
                        # ε no modifica trailer
                        pass
                    else:
                        trailer = {X}
    return FOLLOW

def compute_predict(grammar: Grammar, FIRST: Dict[str, Set[str]] | None = None, FOLLOW: Dict[str, Set[str]] | None = None) -> Dict[Production, Set[str]]:
    """
    PREDICT(A→α) = FIRST(α) ∪ (si ε∈FIRST(α) ⇒ FOLLOW(A))
    """
    if FIRST is None:
        FIRST = compute_first(grammar)
    if FOLLOW is None:
        FOLLOW = compute_follow(grammar, FIRST)

    predict: Dict[Production, Set[str]] = {}
    for p in grammar.productions:
        alpha_first = first_of_sequence(p.right, FIRST, grammar)
        s = set(alpha_first - {"ε"})
        if "ε" in alpha_first:
            s.update(FOLLOW[p.left])
        predict[p] = s
    return predict

def build_ll1_table(grammar: Grammar, predict: Dict[Production, Set[str]] | None = None) -> Tuple[Dict[Tuple[str, str], Production], List[Tuple[str, str, Production, Production]]]:
    """
    Construye tabla LL(1) si no hay conflictos.
    Devuelve:
      - table[(A, a)] = producción
      - conflicts: lista de (A, a, prod_existente, prod_conflictiva)
    """
    if predict is None:
        predict = compute_predict(grammar)

    table: Dict[Tuple[str, str], Production] = {}
    conflicts: List[Tuple[str, str, Production, Production]] = []
    for p, lookaheads in predict.items():
        A = p.left
        for a in lookaheads:
            key = (A, a)
            if key in table:
                conflicts.append((A, a, table[key], p))
            else:
                table[key] = p
    return table, conflicts
