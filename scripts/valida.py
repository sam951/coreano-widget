#!/usr/bin/env python3
"""Valida liste/*.txt e widget.txt secondo il formato del widget.

Uso: python scripts/valida.py [file ...]
Senza argomenti controlla liste/*.txt e widget.txt.
Exit code 0 se tutto ok, 1 se ci sono errori (stampati come file:riga: motivo).
"""
import sys
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
NUM_CAMPI = 5
NOMI_CAMPI = ("coreano", "lettura", "significato", "frase", "traduzione")
VIETATI = "|$#[]"


def ha_hangul(testo):
    return any("가" <= c <= "힣" for c in testo)


def valida_file(percorso):
    """Restituisce la lista di errori (stringhe 'file:riga: motivo')."""
    try:
        nome = percorso.relative_to(RADICE).as_posix()
    except ValueError:
        nome = str(percorso)
    errori = []

    def err(riga, motivo):
        errori.append(f"{nome}:{riga}: {motivo}")

    try:
        dati = percorso.read_bytes()
    except OSError as e:
        err(0, f"impossibile leggere il file ({e})")
        return errori

    if dati.startswith(b"\xef\xbb\xbf"):
        err(1, "BOM UTF-8 presente")
        dati = dati[3:]
    try:
        testo = dati.decode("utf-8")
    except UnicodeDecodeError as e:
        err(0, f"non è UTF-8 valido (byte {e.start})")
        return errori

    if not testo:
        err(0, "file vuoto")
        return errori

    righe = testo.split("\n")
    if righe[-1] == "":
        righe.pop()  # newline finale: ammesso

    visti = {}
    for n, riga in enumerate(righe, start=1):
        if "\r" in riga:
            err(n, "fine riga CR/CRLF (usare solo LF)")
            riga = riga.replace("\r", "")
        if riga.strip() == "":
            err(n, "riga vuota")
            continue
        for c in VIETATI:
            if c in riga:
                err(n, f"carattere vietato '{c}'")
        campi = riga.split(";")
        if len(campi) != NUM_CAMPI:
            err(n, f"{len(campi)} campi invece di {NUM_CAMPI} (un ';' nei campi è vietato)")
            continue
        for nome_campo, campo in zip(NOMI_CAMPI, campi):
            if campo.strip() == "":
                err(n, f"campo '{nome_campo}' vuoto")
        coreano = campi[0]
        if coreano.strip() and not ha_hangul(coreano):
            err(n, "il campo coreano non contiene caratteri Hangul")
        if coreano in visti:
            err(n, f"duplicato di '{coreano}' (già alla riga {visti[coreano]})")
        else:
            visti[coreano] = n
    return errori


def file_predefiniti():
    return sorted((RADICE / "liste").glob("*.txt")) + [RADICE / "widget.txt"]


def utf8_stdout():
    """Evita UnicodeEncodeError su console non UTF-8 (es. Windows cp1252)."""
    for flusso in (sys.stdout, sys.stderr):
        if hasattr(flusso, "reconfigure"):
            flusso.reconfigure(encoding="utf-8", errors="replace")


def main(argv):
    utf8_stdout()
    percorsi = [Path(a).resolve() for a in argv] if argv else file_predefiniti()
    errori = []
    for p in percorsi:
        errori.extend(valida_file(p))
    if errori:
        for e in errori:
            print(e)
        print(f"\n{len(errori)} errori in {len(percorsi)} file.", file=sys.stderr)
        return 1
    print(f"OK: {len(percorsi)} file validi.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
