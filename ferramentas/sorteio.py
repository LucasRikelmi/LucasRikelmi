#!/usr/bin/env python3
"""Compara partidas sorteadas e mostra as sementes mais variadas. Uso: python3 ferramentas/sorteio.py ../lucasrikelmi.dev [quantas]"""
import os
import sys
from multiprocessing import Pool

import artes
import tetris


def nota(s):
    j = tetris.partida([n[2] for n in artes.FERRAMENTAS], artes.cabe, artes.COLS, artes.FILAS, 2, s)
    if not j:
        return None
    cheio = soma = 0
    for *_, somem in j:
        soma += cheio
        cheio += 4 - artes.COLS * len(somem)
    media = soma / len(j) / artes.COLS
    return round(tetris.variedade(j, artes.COLS) + 3 * media, 1), s, round(media, 1), [(round(sum(x for x, _ in cs) / 4), len(q)) for *_, cs, q in j if q]


if __name__ == "__main__":
    with Pool(os.cpu_count()) as p:
        for r in sorted(filter(None, p.imap_unordered(nota, range(int((sys.argv + [80])[2])))), reverse=True)[:8]:
            print(*r)
