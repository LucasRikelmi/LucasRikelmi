"""Sorteia uma partida de Tetris que começa e termina com o quadro vazio, para a animação da stack repetir sem emenda.

Casas são (coluna, fileira), com a fileira 0 no chão. Cada ferramenta cai mais de uma vez, sempre em outro formato.
"""
import random

FORMAS = {"I": ["####"], "O": ["##", "##"], "T": ["###", ".#."], "S": [".##", "##."], "Z": ["##.", ".##"], "L": ["#..", "###"], "J": ["..#", "###"]}


def giros():
    """[(formato, casas)] de todos os formatos em todas as rotações, encostados em (0, 0)."""
    vistos = {}
    for nome, f in FORMAS.items():
        c = [(x, y) for y, l in enumerate(f) for x, v in enumerate(l) if v == "#"]
        for _ in range(4):
            c = [(-y, x) for x, y in c]
            x0, y0 = min(x for x, _ in c), min(y for _, y in c)
            vistos.setdefault(tuple(sorted((x - x0, y - y0) for x, y in c)), nome)
    return [(n, c) for c, n in vistos.items()]


GIROS = giros()


def faixa(casas):
    """Maior sequência de casas lado a lado: onde vai o nome."""
    casas = set(casas)
    return max(([(x + k, y) for k in range(n)] for x, y in casas for n in (4, 3, 2, 1) if all((x + k, y) in casas for k in range(n))), key=lambda f: (len(f), -f[0][1], -f[0][0]))


def cobre(livre, tipos, sorte, limite=4000):
    """Divide as casas livres em peças, sem sobra. None se não achar logo."""
    livre, pecas, passos = set(livre), [], 0

    def tenta():
        nonlocal passos
        if not livre:
            return True
        passos += 1
        if passos > limite:
            return False
        x, y = min(livre, key=lambda c: (c[1], c[0]))
        ops = []
        for n, c in tipos:
            a = min(k for k, j in c if j == 0)
            ops.append((n, [(x + k - a, y + j) for k, j in c]))
        sorte.shuffle(ops)
        for n, c in ops:
            if livre.issuperset(c):
                livre.difference_update(c)
                pecas.append((n, c))
                if tenta():
                    return True
                pecas.pop()
                livre.update(c)
        return False
    return pecas if tenta() else None


def ordem_de_queda(pecas, sorte):
    """Em cada coluna, a peça de baixo cai antes da de cima. None se duas se prendem."""
    dono = {c: i for i, (_, cs) in enumerate(pecas) for c in cs}
    antes = {i: {dono[x, y - 1] for x, y in cs if (x, y - 1) in dono} - {i} for i, (_, cs) in enumerate(pecas)}
    ordem = []
    while len(ordem) < len(pecas):
        prontas = [i for i in antes if i not in ordem and antes[i] <= set(ordem)]
        if not prontas:
            return None
        ordem.append(sorte.choice(prontas))
    return ordem


def distribui(pecas, nomes, cabe, evita, sorte):
    """Dá uma ferramenta a cada peça: o nome precisa caber e o formato não pode repetir. {peça: nome} ou None."""
    ops = {n: [i for i, (f, c) in enumerate(pecas) if cabe(n, f, c) and f not in evita.get(n, ())] for n in nomes}
    par = {}

    def acha(n, vistos):
        for i in sorte.sample(ops[n], len(ops[n])):
            if i not in vistos:
                vistos.add(i)
                if i not in par or acha(par[i], vistos):
                    par[i] = n
                    return True
        return False
    return par if all(acha(n, set()) for n in sorted(nomes, key=lambda n: len(ops[n]))) else None


def partida(nomes, cabe, colunas, fileiras, rodadas, semente):
    """[(nome, formato, casas, fileiras que somem)] ou None se o sorteio não fechou."""
    sorte = random.Random(semente)
    total = len(nomes) * rodadas
    alvo = total * 4 // colunas
    assert total * 4 % colunas == 0
    fila = [n for _ in range(rodadas) for n in sorte.sample(nomes, len(nomes))]
    cheio, usados, jogo, limpas, vao, folga = set(), {}, [], 0, sorte.randrange(colunas), 7

    def pousa(cs):
        nonlocal cheio
        cheio |= set(cs)
        somem = [y for y in {y for _, y in cs} if all((x, y) in cheio for x in range(colunas))]
        cheio = {(x, y - sum(s < y for s in somem)) for x, y in cheio if y not in somem}
        return sorted(somem)

    while fila:
        alt = [max([y + 1 for a, y in cheio if a == x], default=0) for x in range(colunas)]
        falta = alvo - limpas
        # fim: o que falta para completar as fileiras é dividido nas peças que restam
        if max(alt) <= falta <= fileiras and sum(alt) == len(cheio):
            resto = [(x, y) for x in range(colunas) for y in range(alt[x], falta)]
            for _ in range(60):
                ps = cobre(resto, GIROS, sorte, 1500)
                ordem = ps and ordem_de_queda(ps, sorte)
                par = ordem and distribui(ps, fila, cabe, usados, sorte) if len(set(fila)) == len(fila) else None
                if par:
                    baixa = 0
                    for i in ordem:
                        cs = [(x, y - baixa) for x, y in ps[i][1]]
                        somem = pousa(cs)
                        baixa += len(somem)
                        jogo.append((par[i], ps[i][0], cs, somem))
                    assert not cheio
                    return jogo
        if falta < fileiras - 1:
            return None
        melhor = None
        for k, nome in enumerate(fila[:7]):
            for forma, c in GIROS:
                if forma in usados.get(nome, ()) or not cabe(nome, forma, c):
                    continue
                for x in range(colunas - max(a for a, _ in c)):
                    base = max(alt[x + a] - b for a, b in c)
                    cs = [(x + a, base + b) for a, b in c]
                    topo = max(y for _, y in cs)
                    if topo >= fileiras:
                        continue
                    novo = cheio | set(cs)
                    somem = [y for y in {y for _, y in cs} if all((v, y) in novo for v in range(colunas))]
                    tampa = sum((a, y) not in novo for a, b in cs for y in range(b))
                    h = [max([y + 1 for a, y in novo if a == v], default=0) for v in range(colunas)]
                    ondas = sum(abs(p - q) for p, q in zip(h, h[1:]))
                    cheias = len(novo) / colunas
                    nota = (-folga * tampa - 1.1 * h[vao] - .55 * ondas - .25 * topo - .15 * k + sorte.gauss(0, 1.6)
                            + ((0, 4, 5, 1, -5) if cheias > 4.6 else (0, -4, -8, -12, -16))[len(somem)])
                    if melhor is None or nota > melhor[0]:
                        melhor = nota, nome, forma, cs
        if melhor is None:
            return None
        _, nome, forma, cs = melhor
        fila.remove(nome)
        usados.setdefault(nome, set()).add(forma)
        somem = pousa(cs)
        if somem:  # o próximo vão a deixar aberto muda de lugar, e às vezes vale tampar um buraco
            vao, folga = sorte.randrange(colunas), sorte.choice((3, 7, 7))
        limpas += len(somem)
        jogo.append((nome, forma, cs, somem))
    return None


def variedade(jogo, colunas):
    """Quanto maior, menos a partida parece ensaiada: fileiras somem em pontos, alturas e quantidades diferentes."""
    fim = [(sum(x for x, _ in cs) / 4, min(s), len(s)) for _, _, cs, s in jogo if s]
    lados = [sum(int(x * 4 / colunas) == q for x, _, _ in fim) for q in range(4)]
    saltos = sum(abs(a[0] - b[0]) for a, b in zip(fim, fim[1:])) / max(1, len(fim) - 1)
    return min(lados) * 3 - max(lados) + saltos + len(fim) * .6 + sum(y > 0 for _, y, _ in fim) + len({n for *_, n in fim}) * 1.5


def sorteia(nomes, cabe, colunas, fileiras, rodadas, sementes):
    jogos = [j for s in sementes if (j := partida(nomes, cabe, colunas, fileiras, rodadas, s))]
    return max(jogos, key=lambda j: variedade(j, colunas))
