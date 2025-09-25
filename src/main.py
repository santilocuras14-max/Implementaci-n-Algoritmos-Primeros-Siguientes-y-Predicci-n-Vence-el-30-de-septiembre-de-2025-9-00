from __future__ import annotations
import argparse, json, sys
from pathlib import Path
from .grammar import Grammar
from .algorithms import compute_first, compute_follow, compute_predict, build_ll1_table

def load_grammar(path: Path) -> Grammar:
    text = path.read_text(encoding="utf-8")
    return Grammar.parse_g_file(text)

def serialize_sets(d):
    return {k: sorted(list(v)) for k, v in d.items()}

def run_one(path: Path, only_ll1=False, as_json=False):
    g = load_grammar(path)
    FIRST = compute_first(g)
    FOLLOW = compute_follow(g, FIRST)
    PREDICT = compute_predict(g, FIRST, FOLLOW)
    table, conflicts = build_ll1_table(g, PREDICT)

    if as_json:
        out = {
            "file": str(path),
            "start": g.start_symbol,
            "nonterminals": g.nonterminals,
            "terminals": g.terminals,
            "FIRST": serialize_sets(FIRST),
            "FOLLOW": serialize_sets(FOLLOW),
            "PREDICT": {
                f"{p.left} -> {' '.join(p.right)}": sorted(list(la))
                for p, la in PREDICT.items()
            },
            "LL1": {
                "conflicts": [
                    {
                        "A": A, "a": a,
                        "existing": f"{p1.left} -> {' '.join(p1.right)}",
                        "conflict": f"{p2.left} -> {' '.join(p2.right)}",
                    } for (A,a,p1,p2) in conflicts
                ],
                "table_size": len(table)
            }
        }
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return

    # Human-readable
    print("="*80)
    print(f"[{path.name}]  Start: {g.start_symbol}")
    print("NoTerminales:", ", ".join(g.nonterminals))
    print("Terminales  :", ", ".join(g.terminals))
    print("-"*80)

    if not only_ll1:
        print("FIRST:")
        for A in g.nonterminals:
            print(f"  FIRST({A}) = {{ {', '.join(sorted(FIRST[A]))} }}")
        print()
        print("FOLLOW:")
        for A in g.nonterminals:
            print(f"  FOLLOW({A}) = {{ {', '.join(sorted(FOLLOW[A]))} }}")
        print()
        print("PREDICT (por producción):")
        for p, la in PREDICT.items():
            print(f"  PREDICT({p.left} -> {' '.join(p.right)}) = {{ {', '.join(sorted(la))} }}")

    print("\nTabla LL(1):")
    if conflicts:
        print("  *Conflictos* encontrados (no es LL(1)):\n")
        for A,a,p1,p2 in conflicts:
            print(f"  ({A},{a}): {p1.left} -> {' '.join(p1.right)}   **vs**   {p2.left} -> {' '.join(p2.right)}")
    else:
        print("  Sin conflictos. La gramática es LL(1) con respecto a estas producciones.")
    print("="*80)

def main(argv=None):
    parser = argparse.ArgumentParser(description="FIRST, FOLLOW y PREDICT para gramáticas.")
    parser.add_argument("files", nargs="+", help="Archivos .g a analizar")
    parser.add_argument("--ll1", action="store_true", help="Mostrar solo estado de tabla LL(1)")
    parser.add_argument("--json", action="store_true", help="Salida JSON")
    args = parser.parse_args(argv)

    for fp in args.files:
        run_one(Path(fp), only_ll1=args.ll1, as_json=args.json)

if __name__ == "__main__":
    main()
