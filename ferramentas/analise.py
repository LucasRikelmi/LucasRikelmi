#!/usr/bin/env python3
"""Analisa a partida da abertura com o Stockfish e grava ferramentas/partida.json.

Uso: python3 ferramentas/analise.py <stockfish> <pasta com os .tsv de lichess-org/chess-openings>
Tipos e cortes: os que o Chess.com publica em support.chess.com/en/articles/8572705, em pontos esperados (0 a 1) perdidos:
ótimo (excellent) até 0,02, bom até 0,05, imprecisão até 0,10, erro até 0,20, capivarada (blunder) acima disso. Os nomes são os do Chess.com em português.
Brilhante: sacrifício de peça que é o melhor lance ou quase, não deixa a posição ruim e sem o qual a partida não estaria ganha.
Excelente (great): o único lance bom, sem contar a retomada de uma peça. O Chess.com ajusta a curva pelo rating e não publica a fórmula; aqui a curva é a do Lichess.
"""
import csv, glob, json, math, pathlib, statistics, sys
from concurrent.futures import ThreadPoolExecutor
import chess, chess.engine

LANCES = ("e4 c5 Nf3 d6 d4 cxd4 Nxd4 Nf6 f3 e5 Nb3 Be7 c4 a5 Be3 a4 Nc1 O-O Nc3 Qa5 Qd2 Na6 Be2 Nc5 O-O Bd7 Rb1 Rfc8 b4 axb3 axb3 "
          "Qd8 Nd3 Ne6 Nb4 Bc6 Rfd1 h5 Bf1 h4 Qf2 Nd7 g3 Ra3 Bh3 Rca8 Nc2 R3a6 Nb4 Ra5 Nc2 b6 Rd2 Qc7 Rbd1 Bf8 gxh4 Nf4 Bxf4 exf4 "
          "Bxd7 Qxd7 Nb4 Ra3 Nxc6 Qxc6 Nb5 Rxb3 Nd4 Qxc4 Nxb3 Qxb3 Qe2 Be7 Kg2 Qe6 h5 Ra3 Rd3 Ra2 R3d2 Ra3 Rd3 Ra7 Rd5 Rc7 Qd2 Qf6 "
          "Rf5 Qh4 Rc1 Ra7 Qxf4 Ra2+ Kh1 Qf2 Rc8+ Kh7 Qh6+").split()
# segundos gastos em cada lance, publicados pelo ChessBase no PGN da partida. Ritmo: 25 min mais 10 s por lance
GASTO = [int(x) for x in ("0 1 0 1 0 1 0 1 0 25 6 40 9 18 9 3 4 64 26 85 99 296 55 28 56 37 56 113 29 2 2 55 30 19 4 24 27 27 258 3 12 30 136 286 58 4 57 13 5 6 53 35 "
         "136 383 21 71 64 47 6 1 28 3 91 80 239 1 14 5 2 1 2 1 25 28 50 38 8 6 49 1 5 1 2 12 7 14 28 27 6 1 21 18 61 10 3 7 29 2 2").split()]
NOS = 4_000_000
VALOR = {1: 1, 2: 3, 3: 3, 4: 5, 5: 9, 6: 0}

pos, b = [chess.Board()], chess.Board()
for san in LANCES:
    b.push_san(san)
    pos.append(b.copy(stack=False))
livro = {}
for f in glob.glob(sys.argv[2] + "/*.tsv"):
    for r in csv.DictReader(open(f), delimiter="\t"):
        x = chess.Board()
        for s in r["pgn"].split():
            if not s.endswith("."):
                x.push_san(s)
        livro[x.epd()] = (r["eco"], r["name"])


def avalia(faixa):
    with chess.engine.SimpleEngine.popen_uci(sys.argv[1]) as e:
        e.configure({"Threads": 1, "Hash": 256})
        out = []
        for i in faixa:
            r = e.analyse(pos[i], chess.engine.Limit(nodes=NOS), multipv=2, game=object())
            out.append((i, [(x["score"].white().score(mate_score=10000), x["score"].white().mate(), x["pv"][0].uci()) for x in r]))
        return out


with ThreadPoolExecutor(4) as t:
    ev = dict(x for l in t.map(avalia, [range(k, len(pos), 4) for k in range(4)]) for x in l)
pontos = lambda cp, lado: .5 + lado * (1 / (1 + math.exp(-0.00368208 * max(-1500, min(1500, cp)))) - .5)

saida, abertura = [], None
for i, san in enumerate(LANCES):
    p, lado = pos[i], 1 if i % 2 == 0 else -1
    m = p.parse_san(san)
    antes, depois = pontos(ev[i][0][0], lado), pontos(ev[i + 1][0][0], lado)
    melhor = ev[i][0][2] == m.uci()
    perda = 0 if melhor else max(0, antes - depois)
    outro = pontos(ev[i][1][0], lado) if len(ev[i]) > 1 else antes
    # material entregue na casa de destino, descontado o que o lance capturou
    ataques = [x for x in pos[i + 1].legal_moves if x.to_square == m.to_square]
    ganho = VALOR[p.piece_type_at(m.to_square)] if p.piece_type_at(m.to_square) else 0
    vale = VALOR[p.piece_type_at(m.from_square)]
    troca = min((VALOR[pos[i + 1].piece_type_at(x.from_square)] for x in ataques), default=None)
    defendida = pos[i + 1].is_attacked_by(p.turn, m.to_square)
    entrega = 0 if troca is None else vale - ganho - (troca if defendida and troca else 0)
    alvo = m.to_square - 8 * lado if p.is_en_passant(m) else m.to_square
    retoma = i > 0 and pos[i - 1].parse_san(LANCES[i - 1]).to_square == alvo
    if pos[i + 1].epd() in livro:
        tipo, abertura = "livro", livro[pos[i + 1].epd()]
    elif vale > 1 and entrega >= 2 and perda <= .02 and depois >= .5 and outro < .9: tipo = "brilhante"
    elif melhor and not retoma and antes - outro >= .10: tipo = "excelente"
    elif melhor: tipo = "melhor"
    else: tipo = next(n for n, c in (("ótimo", .02), ("bom", .05), ("imprecisão", .10), ("erro", .20), ("capivarada", 9)) if perda <= c)
    saida.append(dict(san=san, tipo=tipo, cp=ev[i + 1][0][0], mate=ev[i + 1][0][1], perda=round(perda, 3), outro=round(outro, 3),
                      melhor=p.san(chess.Move.from_uci(ev[i][0][2])), eco=abertura if tipo == "livro" else None))
ultimo = max(i for i, s in enumerate(saida) if s["tipo"] == "livro")
relogio = [1500, 1500]
for i, s in enumerate(saida):
    if i < ultimo:
        s["tipo"] = "livro"
    relogio[i % 2] += 10 - GASTO[i]
    s["relogio"] = list(relogio)


def precisao(cor):
    """Fórmula que o Lichess publica (lichess.org/page/accuracy): média de duas médias, a ponderada pela tensão e a harmônica."""
    v = [50.0] + [100 * pontos(s["cp"], 1) for s in saida]
    j = max(2, min(8, len(saida) // 10))
    janelas = [v[:j]] * (j - 2) + [v[i:i + j] for i in range(len(v) - j + 1)]
    itens = []
    for i in range(cor, len(saida), 2):
        q = (v[i] - v[i + 1]) * (1 if cor == 0 else -1)
        nota = 100 if q <= 0 else max(0, min(100, 103.1668100711649 * math.exp(-0.04354415386753951 * q) - 3.166924740191411 + 1))
        itens.append((nota, max(.5, min(12, statistics.pstdev(janelas[i])))))
    pond = sum(n * p for n, p in itens) / sum(p for _, p in itens)
    harm = len(itens) / sum(1 / max(n, 1e-9) for n, _ in itens)
    return round((pond + harm) / 2, 1)


json.dump(dict(motor="Stockfish 16", nos=NOS, precisao=[precisao(0), precisao(1)], lances=saida), open(pathlib.Path(__file__).with_name("partida.json"), "w"), ensure_ascii=False, indent=0)
for i, s in enumerate(saida):
    print(i // 2 + 1, "." if i % 2 == 0 else "…", *s.values())
