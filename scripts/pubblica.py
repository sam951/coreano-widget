#!/usr/bin/env python3
"""Concatena una o più liste in widget.txt.

Uso: python scripts/pubblica.py a1-base [altra-lista ...]
Le liste vengono lette da liste/<nome>.txt nell'ordine indicato; le righe con
un campo coreano già visto vengono scartate. Le liste di input devono essere
valide (vedi valida.py), altrimenti widget.txt non viene toccato.
"""
import sys
from pathlib import Path

from valida import RADICE, utf8_stdout, valida_file


def main(argv):
    utf8_stdout()
    if not argv:
        print(__doc__.strip(), file=sys.stderr)
        return 2

    percorsi = []
    for nome in argv:
        nome = nome.removesuffix(".txt")
        p = RADICE / "liste" / f"{nome}.txt"
        if not p.is_file():
            print(f"Lista non trovata: liste/{nome}.txt", file=sys.stderr)
            return 1
        percorsi.append(p)

    errori = [e for p in percorsi for e in valida_file(p)]
    if errori:
        print("\n".join(errori))
        print("\nListe non valide: widget.txt non aggiornato.", file=sys.stderr)
        return 1

    visti = set()
    righe = []
    scartate = 0
    for p in percorsi:
        for riga in p.read_text(encoding="utf-8").splitlines():
            coreano = riga.split(";", 1)[0]
            if coreano in visti:
                scartate += 1
                continue
            visti.add(coreano)
            righe.append(riga)

    destinazione = RADICE / "widget.txt"
    with open(destinazione, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(righe) + "\n")

    print(f"widget.txt: {len(righe)} parole da {len(percorsi)} liste"
          f" ({scartate} duplicati scartati).")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
