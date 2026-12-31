#!/usr/bin/env python3
"""Analisa a partida da abertura com o Stockfish e grava ferramentas/partida.json.

Uso: python3 ferramentas/analise.py <stockfish> <pasta com os .tsv de lichess-org/chess-openings>
Os cortes são os do Lichess, em chance de vitória na escala de -1 a 1: 0,1 imprecisão, 0,2 erro, 0,3 erro grave.
"Brilhante" não existe no Lichess. Aqui é o melhor lance do motor que entrega 3 pontos ou mais de material e não perde a vantagem.
"""
import csv, glob, json, math, pathlib, sys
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
chance = lambda cp: 2 / (1 + math.exp(-0.00368208 * max(-1000, min(1000, cp)))) - 1

saida, abertura = [], None
for i, san in enumerate(LANCES):
    p, lado = pos[i], 1 if i % 2 == 0 else -1
    m = p.parse_san(san)
    antes, depois = ev[i][0][0], ev[i + 1][0][0]
    perda = (chance(antes) - chance(depois)) * lado
    melhor = ev[i][0][2] == m.uci()
    retoma = i > 0 and pos[i - 1].parse_san(LANCES[i - 1]).to_square == m.to_square
    unico = melhor and not retoma and len(ev[i]) > 1 and (chance(antes) - chance(ev[i][1][0])) * lado >= 0.2
    # material entregue: menor atacante legal contra a peça que andou, descontado o que ela capturou
    ataques = [x for x in pos[i + 1].legal_moves if x.to_square == m.to_square]
    ganho = VALOR[p.piece_type_at(m.to_square)] if p.piece_type_at(m.to_square) else 0
    vale = VALOR[p.piece_type_at(m.from_square)]
    troca = min((VALOR[pos[i + 1].piece_type_at(x.from_square)] for x in ataques), default=None)
    defendida = pos[i + 1].is_attacked_by(p.turn, m.to_square)
    entrega = 0 if troca is None else vale - ganho - (troca if defendida and troca else 0)
    if pos[i + 1].epd() in livro:
        tipo, abertura = "abertura", livro[pos[i + 1].epd()]
    elif perda >= 0.3: tipo = "erro grave"
    elif perda >= 0.2: tipo = "erro"
    elif perda >= 0.1: tipo = "imprecisão"
    elif melhor and entrega >= 3 and chance(depois) * lado > 0: tipo = "brilhante"
    elif unico: tipo = "único"
    elif melhor: tipo = "melhor"
    else: tipo = "bom"
    saida.append(dict(san=san, tipo=tipo, cp=depois, mate=ev[i + 1][0][1], perda=round(perda, 3), melhor=p.san(chess.Move.from_uci(ev[i][0][2])), eco=abertura))
ultimo = max(i for i, s in enumerate(saida) if s["tipo"] == "abertura")
relogio = [1500, 1500]
for i, s in enumerate(saida):
    if i < ultimo:
        s["tipo"] = "abertura"
    relogio[i % 2] += 10 - GASTO[i]
    s["relogio"] = list(relogio)
json.dump(dict(motor="Stockfish 16", nos=NOS, lances=saida), open(pathlib.Path(__file__).with_name("partida.json"), "w"), ensure_ascii=False, indent=0)
for i, s in enumerate(saida):
    print(i // 2 + 1, "." if i % 2 == 0 else "…", s["san"], s["tipo"], s["cp"], s["mate"], s["perda"], s["melhor"], (s["eco"] or [""])[-1] if s["tipo"] == "abertura" else "")
