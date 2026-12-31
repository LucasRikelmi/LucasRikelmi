#!/usr/bin/env python3
"""Compara partidas sorteadas e mostra as sementes mais variadas. Uso: python3 ferramentas/sorteio.py ../lucasrikelmi.dev [quantas] [a partir de]"""
import os
import sys
from multiprocessing import Pool

import artes
import tetris


def nota(s):
    j = tetris.partida([n[2] for n in artes.FERRAMENTAS], artes.cabe, artes.COLS, artes.FILAS, 2, s)
    if not j:
        return None
    cheio = soma = ondas = 0
    alta = False
    for *_, etapas in j:
        soma += cheio
        if cheio >= 5.5 * artes.COLS:
            alta = True
        elif alta and cheio <= 3 * artes.COLS:
            alta, ondas = False, ondas + 1
        cheio += 4 - artes.COLS * sum(len(e[0]) for e in etapas)
    media = soma / len(j) / artes.COLS
    altura, solta = {}, 0  # solta: quedas em que um pedaço desceu mais do que as fileiras que sumiram embaixo dele
    for i, (*_, cs, etapas) in enumerate(j):
        altura.update({(i, y): y for _, y in cs})
        for somem, desce in etapas:
            altura = {k: y for k, y in altura.items() if y not in somem}
            solta += any(n > sum(b < altura[k] for b in somem) for k, n in desce.items())
            altura = {k: y - desce.get(k, 0) for k, y in altura.items()}
    return round(tetris.variedade(j, artes.COLS) + 6 * min(ondas, 3) + 4 * min(solta, 4), 1), s, round(media, 1), ondas, solta, "".join("ED"[sum(x for x, _ in cs) / 4 + .5 >= artes.COLS / 2] for *_, cs, _ in j), [(round(sum(x for x, _ in cs) / 4), *(len(e[0]) for e in q)) for *_, cs, q in j if q]


if __name__ == "__main__":
    n, de = (int(v) for v in (sys.argv[2:] + [80, 0][len(sys.argv[2:]):]))
    with Pool(os.cpu_count()) as p:
        for r in sorted(filter(None, p.imap_unordered(nota, range(de, de + n))), reverse=True)[:8]:
            print(*r)
