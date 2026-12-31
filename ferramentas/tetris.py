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


class Quadro:
    """O que já caiu, em pedaços: {(peça, fileira original): [colunas, altura atual]} e a lista de pedaços, cada um com suas fileiras."""

    def __init__(self, colunas):
        self.colunas, self.fatias, self.pedacos = colunas, {}, []

    def casas(self):
        return {(x, y): k for k, (xs, y) in self.fatias.items() for x in xs}

    def pousa(self, i, casas):
        """Coloca a peça e devolve as etapas: (alturas que somem, {(peça, fileira original): quanto desce})."""
        ys = sorted({y for _, y in casas})
        for y in ys:
            self.fatias[i, y] = [[x for x, b in casas if b == y], y]
        self.pedacos.append([(i, y) for y in ys])
        etapas = []
        while True:
            ocupa = self.casas()
            somem = [y for y in sorted({y for _, y in ocupa}) if all((x, y) in ocupa for x in range(self.colunas))]
            if not somem:
                return etapas
            for k in [k for k, (_, y) in self.fatias.items() if y in somem]:
                del self.fatias[k]
            # a peça cortada no meio vira dois pedaços, e cada um passa a cair por conta própria
            novos = []
            for p in self.pedacos:
                atual = []
                for k in p:
                    if k in self.fatias:
                        atual.append(k)
                    elif atual:
                        novos.append(atual)
                        atual = []
                if atual:
                    novos.append(atual)
            self.pedacos = novos
            etapas.append((somem, self.gravidade()))

    def ensaia(self, casas):
        """Quantos pedaços soltos cairiam além das fileiras que somem, se a peça pousasse aqui. Não altera o quadro."""
        q = Quadro(self.colunas)
        q.fatias, q.pedacos = {k: v[:] for k, v in self.fatias.items()}, self.pedacos[:]
        y0 = {k: v[1] for k, v in q.fatias.items()}
        somem, desce = q.pousa(-1, casas)[0]
        return sum(n > sum(b < y0[k] for b in somem) for k, n in desce.items() if k in y0)

    def gravidade(self):
        """Tudo que não está apoiado, direto ou por outro pedaço, até o chão desce uma casa por vez."""
        desceu = {}
        while True:
            ocupa = self.casas()
            dono = {k: n for n, p in enumerate(self.pedacos) for k in p}
            firme, novo = set(), True
            while novo:
                novo = False
                for n, p in enumerate(self.pedacos):
                    if n not in firme and any(y == 0 or dono.get(ocupa.get((x, y - 1))) in firme for k in p for xs, y in [self.fatias[k]] for x in xs):
                        firme.add(n)
                        novo = True
            soltos = [k for n, p in enumerate(self.pedacos) if n not in firme for k in p]
            if not soltos:
                return desceu
            for k in soltos:
                self.fatias[k][1] -= 1
                desceu[k] = desceu.get(k, 0) + 1


def partida(nomes, cabe, colunas, fileiras, rodadas, semente):
    """[(nome, formato, casas, etapas de Quadro.pousa)] ou None se o sorteio não fechou."""
    sorte = random.Random(semente)
    total = len(nomes) * rodadas
    alvo = total * 4 // colunas
    assert total * 4 % colunas == 0
    fila = [n for _ in range(rodadas) for n in sorte.sample(nomes, len(nomes))]
    quadro, usados, jogo, limpas, vao, folga = Quadro(colunas), {}, [], 0, sorte.randrange(colunas), 7

    enche, teto = True, sorte.uniform(.5, .62)  # a partida vai em ondas: acumula até o teto, depois esvazia
    conta = lambda etapas: sum(len(somem) for somem, _ in etapas)

    while fila:
        cheio = set(quadro.casas())
        nivel = len(cheio) / colunas
        if enche and nivel >= teto * fileiras:
            enche = False
        elif not enche and nivel <= 2.5:
            enche, teto = True, sorte.uniform(.4, .65)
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
                        etapas = quadro.pousa(len(jogo), cs)
                        baixa += conta(etapas)
                        jogo.append((par[i], ps[i][0], cs, etapas))
                    assert not quadro.fatias
                    return jogo
        if falta < fileiras - 1:
            return None
        melhor, ultimas = None, [sum(x for x, _ in cs) / 4 for _, _, cs, _ in jogo[-4:]]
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
                    nota = (-folga * tampa - .6 * h[vao] - .55 * ondas - .25 * topo - .15 * k + sorte.gauss(0, 1.6)
                            + ((0, -5, -10, -15, -20) if enche else (0, 5, 8, 11, 14))[len(somem)])
                    centro = sum(x for x, _ in cs) / 4  # espalha: evita cair perto de onde caíram as últimas
                    nota -= 1.6 * sum(max(0, 1 - abs(centro - u) / 5) for u in ultimas)
                    if somem:
                        nota += 6 * min(2, quadro.ensaia(cs)) - .8 * min(somem)  # de preferência, somem as de baixo
                    if melhor is None or nota > melhor[0]:
                        melhor = nota, nome, forma, cs
        if melhor is None:
            return None
        _, nome, forma, cs = melhor
        fila.remove(nome)
        usados.setdefault(nome, set()).add(forma)
        etapas = quadro.pousa(len(jogo), cs)
        if etapas:  # o próximo vão a deixar aberto muda de lugar, e às vezes vale tampar um buraco
            vao, folga = sorte.choice([x for x in range(colunas) if abs(x - vao) >= colunas // 3]), sorte.choice((1.5, 3, 7))
        limpas += conta(etapas)
        jogo.append((nome, forma, cs, etapas))
    return None


def variedade(jogo, colunas):
    """Quanto maior, menos a partida parece ensaiada: fileiras somem em pontos, alturas e quantidades diferentes."""
    meio = lambda cs: sum(x for x, _ in cs) / 4 + .5
    fim = [(meio(cs), min(e[0][0]), len(e[0][0])) for _, _, cs, e in jogo if e]
    lados = [sum(int(x * 4 / colunas) == q for x, _, _ in fim) for q in range(4)]
    saltos = sum(abs(a[0] - b[0]) for a, b in zip(fim, fim[1:])) / max(1, len(fim) - 1)
    # em cada trecho de oito quedas, quanto a metade mais usada passa da outra
    esq = [meio(cs) < colunas / 2 for _, _, cs, _ in jogo]
    torto = [abs(2 * sum(esq[i:i + 8]) - 8) for i in range(len(esq) - 7)]
    # quantas quedas a peça mais antiga ficou parada no quadro: alto demais parece travado
    q, velha = Quadro(colunas), 0
    for i, (*_, cs, _) in enumerate(jogo):
        q.pousa(i, cs)
        velha = max(velha, max((i - k for k, _ in q.fatias), default=0))
    return (min(lados) * 4 - max(lados) * 1.5 + saltos + len(fim) * .4 + sum(y > 0 for _, y, _ in fim) * .5 + len({n for *_, n in fim}) * 1.5
            + 2 * sum(len(e) > 1 for *_, e in jogo) - 4 * sum(torto) / len(torto) - max(torto) - .5 * velha)


def sorteia(nomes, cabe, colunas, fileiras, rodadas, sementes):
    jogos = [j for s in sementes if (j := partida(nomes, cabe, colunas, fileiras, rodadas, s))]
    return max(jogos, key=lambda j: variedade(j, colunas))
