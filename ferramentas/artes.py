#!/usr/bin/env python3
"""Gera os SVGs do README: abertura com o tabuleiro, respostas do xadrez, stack em peças e botões.

Uso: python3 ferramentas/artes.py <pasta do repo lucasrikelmi.dev>
Precisa de fonttools, brotli e chess. O GitHub não carrega fonte externa em SVG, então todo texto vira contorno.
Cada arquivo sai em -claro e -escuro. As animações param com prefers-reduced-motion e mostram a posição final.
"""
import json, pathlib, subprocess, sys, random
import chess
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

SITE = pathlib.Path(sys.argv[1]).resolve()
SAI = pathlib.Path(__file__).resolve().parent.parent / "imagens"
TINTA, PAPEL, ROXO, SOL = "#1d1533", "#fdfcff", "#6436cc", "#ffc02e"
TEMAS = {
    "claro": dict(fundo="#f1ecfb", texto=TINTA, fraco="#544a6e", casa1="#fdfcff", casa2="#b7a0f2", borda=TINTA, botao="#f1ecfb"),
    "escuro": dict(fundo="#1a132e", texto=PAPEL, fraco="#c9bfe6", casa1="#d8ccf7", casa2="#7a5cc9", borda="#0b0716", botao="#2a2046"),
}
_f = {}


def contorno(s, tam, peso=900, larg=62, x=0, y=0, a="i"):
    if (peso, larg) not in _f:
        f = instantiateVariableFont(TTFont(SITE / "fontes/archivo.woff2"), {"wght": peso, "wdth": larg})
        _f[peso, larg] = f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm
    gs, cmap, upm = _f[peso, larg]
    e = tam / upm
    w = sum(gs[cmap[ord(c)]].width for c in s) * e
    x -= {"i": 0, "m": w / 2, "f": w}[a]
    p = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for c in s:
        g = gs[cmap[ord(c)]]
        g.draw(TransformPen(p, (e, 0, 0, -e, x, y)))
        x += g.width * e
    return p.getCommands(), w


def t(s, tam, x, y, cor, **k):
    return f'<path fill="{cor}" d="{contorno(s, tam, x=x, y=y, **k)[0]}"/>'


class Letras:
    """Texto por <use>: cada letra é desenhada uma vez no arquivo. Para o que se repete a cada lance."""
    def __init__(self):
        self.ids = {}

    def __call__(self, s, tam, x, y, cor, peso=900, larg=62):
        o = ""
        for c in s:
            k = (c, tam, peso, larg)
            d, w = contorno(c, tam, peso, larg)
            if d:
                n = self.ids.setdefault(k, (len(self.ids), d))[0]
                o += f'<use href="#g{n}" x="{x:.1f}" y="{y}"/>'
            x += w
        return f'<g fill="{cor}">{o}</g>'

    def defs(self):
        return "<defs>" + "".join(f'<path id="g{n}" d="{d}"/>' for n, d in self.ids.values()) + "</defs>"


PARADO = "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"


def svg(nome, w, h, corpo, titulo, css=""):
    estilo = f"<style>{css}{PARADO}</style>" if css else ""
    (SAI / nome).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
                            f"<title>{titulo}</title>{estilo}{corpo}</svg>\n")


# ── xadrez ───────────────────────────────────────────────────────────────────
# peças em 100 x 100, desenhadas para este README
PECAS = {
    "p": '<circle cx="50" cy="35" r="14"/><path d="M42 47h16l7 27H35zM27 74h46v13H27z"/>',
    "r": '<path d="M29 16h11v10h6V16h8v10h6V16h11v23H29zM35 39h30l3 34H32zM25 73h50v14H25z"/>',
    "b": '<circle cx="50" cy="15" r="6"/><path d="M50 20c15 11 20 25 13 38H37c-7-13-2-27 13-38zM39 58h22l5 16H34zM26 74h48v13H26z"/><path d="M50 30v15M43 37h14" fill="none"/>',
    "n": '<path d="M36 73c0-14 13-18 14-29-6 5-13 5-17 11l-9-2c-4-5-2-10 2-15l13-17 1-10 9 7c20 3 28 24 25 55zM26 74h50v13H26z"/><circle cx="43" cy="30" r="1.5"/>',
    "q": '<path d="M20 26l15 18 5-27 10 25 10-25 5 27 15-18-10 48H30zM26 74h48v13H26z"/><circle cx="20" cy="23" r="5"/><circle cx="40" cy="14" r="5"/><circle cx="60" cy="14" r="5"/><circle cx="80" cy="23" r="5"/>',
    "k": '<path d="M46 8h8v8h8v8h-8v10h-8V24h-8v-8h8zM50 34c14-10 34-2 27 17-3 9-9 15-11 23H34c-2-8-8-14-11-23-7-19 13-27 27-17zM26 74h48v13H26z"/>',
}
PARTIDA = json.loads(pathlib.Path(__file__).with_name("partida.json").read_text())
DADOS = PARTIDA["lances"]
SANS = [x["san"] for x in DADOS]


def posicao(n):
    b = chess.Board()
    for m in SANS[:n]:
        b.push_san(m)
    return b


def xy(c, L):
    return chess.square_file(c) * L, (7 - chess.square_rank(c)) * L


def xeque(b, L):
    """Casas em vermelho, da peça que dá o xeque até o rei. Vazio se não há xeque."""
    if not b.is_check():
        return ""
    rei = b.king(b.turn)
    casas = {rei}.union(*({q, *chess.SquareSet(chess.between(q, rei))} for q in b.checkers()))
    return '<path fill="#fa412d" fill-opacity=".8" d="' + "".join("M{} {}h{L}v{L}h-{L}z".format(*xy(q, L), L=L) for q in sorted(casas)) + '"/>'


def tabuleiro(b0, lances, L, tema, k, passo=1.4, pausa=6.0, inicio=.8, anda=.55):
    """Desenha a posição final e anima as peças desde b0. Devolve (corpo, css)."""
    c = TEMAS[tema]
    b, onde, sumiu, mov = b0.copy(), {}, {}, {}
    for s, p in b.piece_map().items():
        onde[s] = len(onde)
        mov[onde[s]] = [p, [(0, s)]]
    lista, xeques = [], []
    for i, san in enumerate(lances):
        m = b.parse_san(san)
        lista.append(m)
        ini = inicio + i * passo
        alvo = m.to_square if not b.is_en_passant(m) else chess.square(chess.square_file(m.to_square), chess.square_rank(m.from_square))
        if alvo in onde:
            sumiu[onde.pop(alvo)] = ini + anda * .8
        if b.is_castling(m):
            y = chess.square_rank(m.to_square)
            de, pa = ((7, 5) if b.is_kingside_castling(m) else (0, 3))
            r = onde.pop(chess.square(de, y))
            onde[chess.square(pa, y)] = r
            mov[r][1].append((ini, chess.square(pa, y)))
        n = onde.pop(m.from_square)
        onde[m.to_square] = n
        mov[n][1].append((ini, m.to_square))
        b.push(m)
        if b.is_check():
            xeques.append((i, xeque(b, L)))
    total = inicio + len(lances) * passo + pausa
    pc = lambda s: f"{s / total * 100:.2f}%"
    o = f'<path fill="{c["borda"]}" d="M-7-7h{8 * L + 14}v{8 * L + 14}h-{8 * L + 14}z"/><path fill="{c["casa1"]}" d="M0 0h{8 * L}v{8 * L}H0z"/><path fill="{c["casa2"]}" d="'
    o += "".join(f"M{x * L} {y * L}h{L}v{L}h-{L}z" for y in range(8) for x in range(8) if (x + y) % 2) + '"/>'
    css = ""
    if lista:  # casas de origem e destino do lance do momento
        for v, casa in (("o", "from_square"), ("d", "to_square")):
            fx, fy = xy(getattr(lista[-1], casa), L)
            q = "".join(f"{pc(inicio + i * passo)}{{transform:translate({xy(getattr(m, casa), L)[0] - fx}px,{xy(getattr(m, casa), L)[1] - fy}px)}}" for i, m in enumerate(lista))
            o += f'<path class="{k}{v}" fill="{SOL}" fill-opacity=".7" d="M{fx} {fy}h{L}v{L}h-{L}z"/>'
            css += f".{k}{v}{{animation:{k}{v} {total:.2f}s step-end infinite}}@keyframes {k}{v}{{0%{{transform:translate(-2000px,0)}}{q}}}"

    def janela(i, d):  # aparece quando a peça chega e some no lance seguinte; o do último lance fica
        nonlocal css
        fim, a, z = i == len(lista) - 1, pc(inicio + i * passo + anda), pc(inicio + (i + 1) * passo)
        css += f".{k}x{i}{{{'' if fim else 'opacity:0;'}animation:{k}x{i} {total:.2f}s step-end infinite}}@keyframes {k}x{i}{{0%{{opacity:0}}{a}{{opacity:1}}{'' if fim else z + '{opacity:0}'}}}"
        return f'<g class="{k}x{i}">{d}</g>'

    for i, d in xeques:
        o += janela(i, d)
    for n, (p, cam) in sorted(mov.items(), key=lambda v: len(v[1][1])):
        fx, fy = xy(cam[-1][1], L)
        cls = ""
        if len(cam) > 1:
            q, ant = [], cam[0][1]
            for ini, s in cam[1:]:
                x0, y0 = xy(ant, L)
                x1, y1 = xy(s, L)
                q += [f"{pc(ini)}{{transform:translate({x0 - fx}px,{y0 - fy}px)}}", f"{pc(ini + anda)}{{transform:translate({x1 - fx}px,{y1 - fy}px)}}"]
                ant = s
            x0, y0 = xy(cam[0][1], L)
            css += f".{k}{n}{{animation:{k}{n} {total:.2f}s ease-in-out infinite}}@keyframes {k}{n}{{0%{{transform:translate({x0 - fx}px,{y0 - fy}px)}}{''.join(q)}}}"
            cls = f' class="{k}{n}"'
        some = ""
        if n in sumiu:
            css += f".{k}s{n}{{opacity:0;animation:{k}s{n} {total:.2f}s infinite}}@keyframes {k}s{n}{{0%,{pc(sumiu[n])}{{opacity:1}}{pc(sumiu[n] + .1)},100%{{opacity:0}}}}"
            some = f' class="{k}s{n}"'
        cor = f'fill="{PAPEL}" stroke="{TINTA}"' if p.color else f'fill="{TINTA}" stroke="#efe9fd"'
        o += f'<g{some}><g{cls}><g transform="translate({fx} {fy}) scale({L / 100})" {cor} stroke-width="4" stroke-linejoin="round" stroke-linecap="round">{PECAS[p.symbol().lower()]}</g></g></g>'
    if lista and b.is_checkmate():
        x, y = xy(b.king(b.turn), L)
        o += janela(len(lista) - 1, simbolo("mate", min(x + L - 5, 8 * L - 14), max(y + 5, 14), 16))
    return o, css, b


# cor e símbolo de cada tipo: texto, ou desenho em 24 x 24
LIVRO = '<path d="M3.500 5.500c3-1 6-.6 7.700.9v13c-1.700-1.500-4.700-1.900-7.700-.9zM20.500 5.500c-3-1-6-.6-7.700.9v13c1.700-1.500 4.700-1.900 7.700-.9z"/>'
ESTRELA = '<path d="M12 2.500l2.900 6.300 6.800.8-5 4.700 1.300 6.800L12 17.700l-6 3.400 1.300-6.800-5-4.700 6.800-.8z"/>'
JOIA = '<path d="M3 10.500h4v9.500H3zM8.500 10.500l4-7.500c2 0 2.800 1.500 2.400 3.200L14.200 9.500H19c1.500 0 2.300 1.200 2 2.500l-1.500 6.200c-.3 1.100-1.100 1.800-2.300 1.800h-6.200l-2.500-1.200z"/>'
CERTO = '<path fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" d="M5 12.500l5 5 9-10.500"/>'
TIPOS = {"livro": ("#d5a47d", LIVRO), "melhor": ("#81b64c", ESTRELA), "ótimo": ("#81b64c", JOIA), "bom": ("#95b776", CERTO), "excelente": ("#749bbf", "!"),
         "imprecisão": ("#f7c631", "?!"), "erro": ("#ffa459", "?"), "capivarada": ("#fa412d", "??"), "brilhante": ("#26c2a3", "!!"),
         "mate": ("#fa412d", "#")}
PT = str.maketrans("KQRBN", "RDTBC")
PASSO, INICIO, PAUSA = .85, 1.0, 10.0


def larg(txt, *f):
    return sum(contorno(ch, *f)[1] for ch in txt)


def chance(x):
    return max(.03, min(.97, 1 / (1 + 2.718281828 ** (-.00368208 * max(-1500, min(1500, x["cp"]))))))


def desenha_hora(letras, seg, vez, urgente):
    s = f"{seg // 60}:{seg % 60:02}"
    return (f'<rect width="112" height="44" rx="6" fill="{("#c42f3d" if urgente else SOL) if vez else "#3a3054"}"/>'
            + letras(s, 32, 104 - larg(s, 32, 800, 88), 33, TINTA if vez and not urgente else PAPEL, 800, 88))


def caixa(y, faixa, cor):
    """Faixa do jogador: cor das peças, nome e precisão na partida inteira."""
    nome = ("Magnus Carlsen", "Sergey Karjakin")[cor]
    prec = f"{PARTIDA['precisao'][cor]:.0f}% de precisão"
    return (f'<rect x="-34" y="{y - 4}" width="{faixa}" height="52" rx="8" fill="#241a3d"/><rect x="-22" y="{y + 9}" width="26" height="26" rx="4" fill="{(PAPEL, TINTA)[cor]}" stroke="#b7a0f2" stroke-width="2"/>'
            + t(nome, 29, 18, y + 32, PAPEL, peso=700, larg=88) + t(prec, 20, faixa - 34 - 128, y + 30, "#c9bfe6", peso=600, larg=88, a="f"))


def simbolo(tipo, x, y, r):
    cor, s = TIPOS[tipo]
    tom = TINTA if tipo in ("imprecisão", "erro", "livro") else "#fff"
    d = t(s, r * 1.5, x, y + r * .53, tom, a="m") if len(s) < 3 else f'<g transform="translate({x - r * .62:.1f} {y - r * .62:.1f}) scale({r * 1.24 / 24:.3f})" fill="{tom}">{s}</g>'
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{cor}" stroke="{TINTA}" stroke-width="2"/>{d}'


def selos():
    return "".join(f'<g id="s{i}">{simbolo(k, 0, 0, 16)}</g>' for i, k in enumerate(TIPOS))


def selo(tipo, casa, L, extra=""):
    x, y = xy(casa, L)
    x, y = min(x + L - 5, 8 * L - 14), max(y + 5, 14)
    return f'<use href="#s{list(TIPOS).index(tipo)}" x="{x}" y="{y}"{extra}/>'


def etiqueta(letras, tipo, y):
    """Símbolo e nome do tipo do lance; devolve também a largura."""
    w = larg(tipo, 27, 800, 88) + 68
    return f'<rect y="{y}" width="{w:.0f}" height="42" rx="21" fill="{TIPOS[tipo][0]}"/><use href="#s{list(TIPOS).index(tipo)}" x="23" y="{y + 21}"/>' + letras(tipo, 27, 48, y + 30, TINTA, 800, 88), w


def decisivo(L, linhas, ameaca):
    """Destaque do lance que decide: o resto do tabuleiro escurece e a etiqueta ocupa as casas a5 a d3, vazias nas duas posições."""
    e = L / 62
    q = lambda n: xy(chess.parse_square(n), L)
    luz = ("f2", "g2", "h1") if ameaca else ("f4", "h6", "h7", "g7")
    o = f'<path fill="{TINTA}" fill-opacity=".42" fill-rule="evenodd" d="M0 0h{8 * L}v{8 * L}H0z' + "".join("M{} {}v{L}h{L}v-{L}z".format(*q(n), L=L) for n in luz) + '"/>'
    if ameaca:
        (x, y), (gx, gy), (rx, ry) = q("f2"), q("g2"), q("h1")
        m = L / 2
        o += (f'<path fill="none" stroke="#c42f3d" stroke-width="{9 * e:.1f}" d="M{x + L * .86:.1f} {y + m}H{gx + L * .5:.1f}"/><path fill="#c42f3d" d="M{gx + L * .82:.1f} {gy + m}l-{24 * e:.1f}-{17 * e:.1f}v{34 * e:.1f}z"/>'
              f'<circle class="alvo" cx="{rx + m}" cy="{ry + m}" r="{m - 3}" fill="none" stroke="#c42f3d" stroke-width="{6 * e:.1f}"/>')
    else:
        (x, y), (fx, fy) = q("h6"), q("f4")
        o += f'<rect x="{x + 2}" y="{y + 2}" width="{L - 4}" height="{L - 4}" fill="none" stroke="#26c2a3" stroke-width="{6 * e:.1f}"/>'
    a, b = linhas
    o += (f'<g transform="translate({2 * L} {4.5 * L}) rotate(-4) scale({e:.3f})"><path fill="{TINTA}" fill-opacity=".55" d="M-109-55h232v124h-232z"/><path fill="{SOL}" d="M-116-62h232V62h-232z"/>'
          + t(a, 60, 0, 4, TINTA, a="m") + t(b, 30, 0, 42, TINTA, peso=700, larg=80, a="m") + "</g>")
    return o


def navegavel():
    """partida.svg: a partida inteira em um arquivo, sem JavaScript. O contador é o fim do endereço (#n0 a #n99) e cada botão é um link
    para o número vizinho. O CSS lê o contador com :target e entrega a cada peça a casa dela naquele estado, por variável."""
    N, b, letras = len(DADOS), chess.Board(), Letras()
    onde = {sq: i for i, sq in enumerate(chess.SQUARES[k] for k in range(64) if b.piece_at(k))}
    pecas = [(b.piece_at(sq), sq) for sq in onde]
    # posição de cada peça em cada estado, em casas a partir da casa inicial
    regras, css = [], ""
    casa = {i: sq for sq, i in onde.items()}
    for n in range(N + 1):
        if n:
            m = b.parse_san(SANS[n - 1])
            alvo = m.to_square if not b.is_en_passant(m) else chess.square(chess.square_file(m.to_square), chess.square_rank(m.from_square))
            if alvo in onde:
                casa[onde.pop(alvo)] = None
            if b.is_castling(m):
                y = chess.square_rank(m.to_square)
                de, pa = (7, 5) if b.is_kingside_castling(m) else (0, 3)
                i = onde[chess.square(pa, y)] = onde.pop(chess.square(de, y))
                casa[i] = chess.square(pa, y)
            i = onde[m.to_square] = onde.pop(m.from_square)
            casa[i] = m.to_square
            b.push(m)
            assert {sq: pecas[i][0].color for sq, i in onde.items()} == {sq: q.color for sq, q in b.piece_map().items()}
        v = [f"--b:{chance(DADOS[n - 1]) if n else .5:.3f}"]
        for i, (_, ini) in enumerate(pecas):
            if casa[i] is None:
                v.append(f"--o{i}:0")
            else:
                (x, y), (x0, y0) = xy(casa[i], 100), xy(ini, 100)
                if (x, y) != (x0, y0):
                    v.append(f"--p{i}:translate({x - x0}px,{y - y0}px)")
        css += f"#n{n}:target~svg{{{';'.join(v)}}}#n{n}:target~svg .e{n}{{display:inline}}"
    css = ("svg{color:#1d1533}.fundo{fill:#f1ecfd}@media(prefers-color-scheme:dark){svg{color:#fdfcff}.fundo{fill:#1a132e}}"
           + ".bar{transform:scaleY(var(--b,.5));transition:transform .25s}" + "".join(f".p{i}{{transform:var(--p{i},none);opacity:var(--o{i},1)}}" for i in range(32))
           + ".pc{transition:transform .22s ease-out,opacity .1s .15s}.e{display:none}.e0{display:inline}:target:not(#n0)~svg .e0{display:none}"
           + "a{cursor:pointer}a:focus-visible,a:hover{opacity:.75}.alvo{animation:alvo 1s ease-in-out infinite alternate}@keyframes alvo{from{stroke-opacity:.35}}"
           + "@media(prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}"
           + ".em-pe{display:none}@media(max-aspect-ratio:1/1){.em-pe{display:inline}.deitado{display:none}}" + css)
    PERFIL = "https://github.com/LucasRikelmi"
    ICONE = {"Início": "M6 5v14M19 5l-9 7 9 7z", "Voltar": "M16 5l-9 7 9 7z", "Avançar": "M8 5l9 7-9 7z", "Fim": "M18 5v14M5 5l9 7-9 7z"}

    def nome(n):
        return "Posição inicial" if not n else f"{(n + 1) // 2}.{'' if n % 2 else '..'} {SANS[n - 1].translate(PT) if SANS[n - 1][0] != 'O' else SANS[n - 1].replace('O', '0')}"

    def recado(n):
        if n in (0, N - 1, N):
            return {0: "Mundial de 2016, última partida do desempate.", N - 1: "Escolha o lance 50 no perfil.", N: "Carlsen entrega a dama e fica com o título."}[n]
        x = DADOS[n - 1]
        if x["tipo"] == "livro":
            return "Defesa Siciliana." if n > 1 else "Peão do rei."
        if x["tipo"] in ("melhor", "excelente"):
            return "É o lance preferido do Stockfish."
        return f"O Stockfish prefere {x['melhor'].translate(PT)}."

    def cena(L, em_pe):
        T8, faixa, e = 8 * L, 8 * L + 41, L / 100
        o = (f'<path fill="{TINTA}" d="M-34-7h16v{T8 + 14}h-16z"/><g transform="translate(-34 {T8 + 7}) scale(1 -1)"><path class="bar" fill="{PAPEL}" d="M0 0h16v{T8 + 14}H0z"/></g>'
             f'<path fill="none" stroke="#7a5cc9" stroke-width="2" d="M-34-7h16v{T8 + 14}h-16z"/>' + tabuleiro(chess.Board(None), [], L, "claro", "z")[0])
        for n in range(1, N + 1):
            m = posicao(n - 1).parse_san(SANS[n - 1])
            o += f'<path class="e e{n}" fill="{SOL}" fill-opacity=".7" d="' + "".join("M{} {}h{L}v{L}h-{L}z".format(*xy(q, L), L=L) for q in (m.from_square, m.to_square)) + '"/>'
            if posicao(n).is_check():
                o += f'<g class="e e{n}">{xeque(posicao(n), L)}</g>'
        o += f'<g transform="scale({e})" stroke-width="4" stroke-linejoin="round" stroke-linecap="round">'
        for i, (q, sq) in enumerate(pecas):
            cor = f'fill="{PAPEL}" stroke="{TINTA}"' if q.color else f'fill="{TINTA}" stroke="#efe9fd"'
            o += '<g class="pc p{}"><g transform="translate({} {})" {}>{}</g></g>'.format(i, *xy(sq, 100), cor, PECAS[q.symbol().lower()])
        o += "</g>" + caixa(-67, faixa, 1) + caixa(T8 + 21, faixa, 0)
        lado = ""
        esc = 1.35 if em_pe else 1
        for n in range(N + 1):
            x = DADOS[n - 1] if n else None
            rel = x["relogio"] if n else [1500, 1500]
            o += f'<g class="e e{n}">' + "".join(f'<g transform="translate({faixa - 146} {y})">{desenha_hora(letras, rel[c], n < N and n % 2 == c, rel[c] < 60)}</g>' for c, y in ((1, -67), (0, T8 + 21)))
            if n >= 98:
                o += decisivo(L, ("Lance 50", "vale o título") if n == 98 else ("Brilhante", "Karjakin abandona"), n == 98)
            if n:
                o += selo(x["tipo"], posicao(n - 1).parse_san(x["san"]).to_square, L)
            o += "</g>"
            # texto do estado e botões
            lado += f'<g class="e e{n}">' + letras(nome(n), 60, 0, 54, "currentColor", larg=75)
            if n:
                et, w = etiqueta(letras, x["tipo"], 74)
                av = f"mate em {abs(x['mate'])}" if x["mate"] is not None else f"{x['cp'] / 100:+.1f}".replace(".", ",").replace("-", "−")
                lado += et + letras(av, 27, w + 18, 104, "currentColor", 700, 88)
            r = letras(recado(n), 27, 0, 152, "currentColor", 600, 88)
            lado += f'<a href="{PERFIL}#um-lance-vale-o-t%C3%ADtulo-mundial"><path fill="none" pointer-events="all" d="M0 124h560v40H0z"/>{r}<path stroke="{SOL}" stroke-width="3" d="M0 162h{larg(recado(n), 27, 600, 88):.0f}"/></a>' if n == 98 else r
            for j, (k, d) in enumerate(zip(ICONE, (0, max(0, n - 1), min(N, n + 1), N))):
                lado += (f'<a href="#n{d}" aria-label="{k}"><g transform="translate({j * 146} 190)"><rect width="134" height="84" rx="42" fill="{SOL}"/><g transform="translate(43 18) scale(2)" fill="{TINTA}" stroke="{TINTA}" '
                         f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="{ICONE[k]}"/></g></g></a>')
            lado += "</g>"
        if not em_pe:  # lista de lances; no celular os alvos ficariam pequenos demais para o dedo
            for n in range(1, N + 1):
                col, lin = divmod((n - 1) // 2, 10)
                x, y = col * 118 + (28 if n % 2 else 74), 312 + lin * 28
                san = SANS[n - 1].translate(PT) if n < N else "?"
                if n % 2:
                    lado += f'<g opacity=".7">{letras(f"{(n + 1) // 2}.", 18, col * 118, y + 19, "currentColor", 600, 75)}</g>'
                san = san.replace("O", "0")
                lado += (f'<a href="#n{n}" aria-label="{nome(n) if n < N else "Lance 50"}"><path fill="none" pointer-events="all" d="M{x - 3} {y}h45v27h-45z"/><path class="e e{n}" fill="{SOL}" fill-opacity=".45" d="M{x - 3} {y}h44v26h-44z"/>'
                         + letras(san, 18, x, y + 19, "currentColor", 700, 75) + "</a>")
        volta = lambda y: f'<a href="{PERFIL}"><path fill="none" pointer-events="all" d="M0 {y - 28}h260v42H0z"/>' + letras("Voltar ao perfil", 25, 0, y, "currentColor", 700, 88) + f'<path stroke="{SOL}" stroke-width="3" d="M0 {y + 8}h{larg("Voltar ao perfil", 25, 700, 88):.0f}"/></a>'
        if em_pe:
            return f'<svg class="em-pe" viewBox="0 0 650 1130"><g transform="translate(56 92)">{o}</g><g transform="translate(35 772)">{lado}{volta(330)}</g></svg>'
        return f'<svg class="deitado" viewBox="0 0 1280 700"><g transform="translate(66 102)">{o}</g><g transform="translate(656 30)">{lado}{volta(638)}</g></svg>'

    corpo = cena(62, False) + cena(72, True)
    alvos = "".join(f'<g id="n{n}"/>' for n in range(N + 1))
    (SAI / "partida.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%"><title>Carlsen x Karjakin, 2016, lance a lance</title>'
                                     f"<style>{css}</style>{alvos}<rect class=\"fundo\" width=\"100%\" height=\"100%\"/>{letras.defs()}<defs>{selos()}</defs>{corpo}</svg>\n")


def abertura():
    """A partida inteira até o lance 49. O 50 fica para o jogo logo abaixo."""
    N, b0 = 98, chess.Board()
    total = INICIO + N * PASSO + PAUSA
    fim = f"{(INICIO + N * PASSO) / total * 100:.3f}%"
    ini = f"{INICIO / total * 100:.3f}%"

    # tira: uma linha por lance, andando em degraus dentro de uma janela. Uma animação no lugar de cem
    def tira(k, x, y, w, h, linhas):
        q = "".join(f'<g transform="translate(0 {i * h})">{l}</g>' for i, l in enumerate(linhas))
        css = (f".{k}{{transform:translateY(-{N * h}px);animation:{k} {total:.2f}s infinite}}@keyframes {k}{{0%{{transform:none;animation-timing-function:step-end}}"
               f"{ini}{{transform:translateY(-{h}px);animation-timing-function:steps({N - 1},end)}}{(INICIO + (N - 1) * PASSO) / total * 100:.3f}%,100%{{transform:translateY(-{N * h}px)}}}}")
        return f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><g class="{k}">{q}</g></svg>', css

    letras = Letras()
    def hora(*a):
        return desenha_hora(letras, *a)

    def lado(cor):  # relógio aceso é o de quem vai jogar
        return [hora((DADOS[i - 1]["relogio"] if i else [1500, 1500])[cor], i % 2 == cor, (DADOS[i - 1]["relogio"][cor] if i else 1500) < 60) for i in range(N + 1)]

    def painel(c, tam):
        out = [letras("Posição inicial", tam, 0, tam, c["texto"], larg=75)]
        for i, x in enumerate(DADOS[:N]):
            san = f"{i // 2 + 1}.{'' if i % 2 == 0 else '..'} {x['san'].translate(PT) if x['san'][0] != 'O' else x['san'].replace('O', '0')}"
            et, w = etiqueta(letras, x["tipo"], tam + 16)
            av = f"mate em {abs(x['mate'])}" if x["mate"] is not None else f"{x['cp'] / 100:+.1f}".replace(".", ",").replace("-", "−")
            out.append(letras(san, tam, 0, tam, c["texto"], larg=75) + et
                       + letras(av, 27, w + 18, tam + 46, c["fraco"], peso=700, larg=88))
        return out

    for tema, c in TEMAS.items():
        for forma in ("", "-celular"):
            L = 62 if not forma else 72
            letras.ids.clear()
            o, css, fim_b = tabuleiro(b0, SANS[:N], L, tema, "a", passo=PASSO, pausa=PAUSA, inicio=INICIO, anda=.4)
            assert fim_b.board_fen() == posicao(N).board_fen()
            total_t = INICIO + N * PASSO + PAUSA
            assert abs(total_t - total) < 1e-9
            T8 = 8 * L
            # selos sobre a casa de destino
            for i, x in enumerate(DADOS[:N]):
                a, z = (INICIO + i * PASSO + .35) / total * 100, (INICIO + (i + 1) * PASSO) / total * 100
                css += f".s{i}{{opacity:0;animation:s{i} {total:.2f}s step-end infinite}}@keyframes s{i}{{0%{{opacity:0}}{a:.3f}%{{opacity:1}}{z:.3f}%,100%{{opacity:0}}}}"
                o += selo(x["tipo"], posicao(i).parse_san(x["san"]).to_square, L, f' class="s{i}"')
            # fim: o lance que vale o título, com um respiro depois do último lance
            d = (INICIO + N * PASSO + .9) / total * 100
            css += f".dec{{animation:dec {total:.2f}s infinite}}@keyframes dec{{0%,{d:.2f}%{{opacity:0}}{d + .5:.2f}%,100%{{opacity:1}}}}.alvo{{animation:alvo 1s ease-in-out infinite alternate}}@keyframes alvo{{from{{stroke-opacity:.35}}}}"
            o += f'<g class="dec">{decisivo(L, ("Lance 50", "vale o título"), True)}</g>'
            aviso = (f'<path fill="{c["fundo"]}" d="M-4 0h604v124h-604z"/>' + t("50. Sua vez", 54, 0, 54, c["texto"], larg=75) + f'<rect y="70" width="{larg("as pretas ameaçam mate", 27, 800, 88) + 32:.0f}" height="42" rx="6" fill="#c42f3d"/>'
                     + t("as pretas ameaçam mate", 27, 16, 100, PAPEL, peso=800, larg=88))
            aviso = lambda x, y, g=aviso: f'<g transform="translate({x} {y})"><g class="dec">{g}</g></g>'
            # barra de avaliação
            pts = [.5] + [chance(x) for x in DADOS[:N]]
            css += f".bar{{transform:scaleY({pts[-1]:.3f});animation:bar {total:.2f}s infinite}}@keyframes bar{{" + "".join(
                f"{(INICIO + (i - 1) * PASSO) / total * 100 if i else 0:.2f}%{{transform:scaleY({p:.3f})}}" for i, p in enumerate(pts)) + "}"
            barra = f'<path fill="{TINTA}" d="M-34-7h16v{T8 + 14}h-16z"/><g transform="translate(-34 {T8 + 7}) scale(1 -1)"><path class="bar" fill="{PAPEL}" d="M0 0h16v{T8 + 14}H0z"/></g><path fill="none" stroke="{TINTA}" stroke-width="2" d="M-34-7h16v{T8 + 14}h-16z"/>'
            # jogadores
            faixa = T8 + 41
            kp, c1 = tira("rp", faixa - 34 - 112, -67, 112, 44, lado(1))
            kb, c2 = tira("rb", faixa - 34 - 112, T8 + 21, 112, 44, lado(0))
            css += c1 + c2
            jogo = (barra + o + caixa(-67, faixa, 1) + caixa(T8 + 21, faixa, 0) + kp + kb)
            # gráfico da avaliação, com o cursor no lance atual
            gw, gh = (600, 84) if not forma else (610, 84)
            linha = " ".join(f"{i * gw / N:.1f},{gh - p * gh:.1f}" for i, p in enumerate(pts))
            css += f".cur{{transform:translateX({gw}px);animation:cur {total:.2f}s linear infinite}}@keyframes cur{{0%,{ini}{{transform:none}}{fim},100%{{transform:translateX({gw}px)}}}}"
            graf = (f'<path fill="{TINTA}" d="M0 0h{gw}v{gh}H0z"/><path fill="{PAPEL}" d="M0 {gh}L{linha} {gw},{gh}z"/><path stroke="#7a5cc9" stroke-width="2" stroke-dasharray="5 5" d="M0 {gh / 2}h{gw}"/>'
                    f'<path class="cur" fill="{SOL}" d="M-2 -5h4v{gh + 10}h-4z"/>')
            if not forma:
                p, c3 = tira("lan", 60, 372, 600, 124, painel(c, 54))
                corpo = (t("Lucas", 150, 56, 158, c["texto"]) + t("Rikelmi", 150, 56, 286, c["texto"]) + t("Software que resolve operação.", 37, 60, 338, c["texto"], peso=700, larg=88)
                         + p + aviso(60, 372) + t("Defesa Siciliana, variante Prins", 25, 60, 532, c["fraco"], peso=600, larg=95) + f'<g transform="translate(60 552)">{graf}</g>'
                         + f'<g transform="translate(754 96)">{jogo}</g>')
                w, h = 1280, 688
            else:
                p, c3 = tira("lan", 32, 920, 600, 124, painel(c, 54))
                corpo = (t("Lucas Rikelmi", 112, 30, 114, c["texto"]) + t("Software que resolve operação.", 37, 32, 172, c["texto"], peso=700, larg=88)
                         + f'<g transform="translate(56 272)">{jogo}</g>' + p + aviso(32, 920) + t("Defesa Siciliana, variante Prins", 28, 32, 1080, c["fraco"], peso=600, larg=95) + f'<g transform="translate(20 1104)">{graf}</g>')
                w, h = 650, 1212
            css += c3
            svg(f"abertura{forma}-{tema}.svg", w, h, f'<path fill="{c["fundo"]}" d="M0 0h{w}v{h}H0z"/>' + letras.defs() + f"<defs>{selos()}</defs>" + corpo, "Lucas Rikelmi. Software que resolve operação. Carlsen contra Karjakin, 2016, lance a lance.", css)


def respostas():
    b = posicao(98)
    for tema, c in TEMAS.items():
        o, *_ = tabuleiro(b, [], 50, tema, "p")
        svg(f"posicao-{tema}.svg", 440, 440, f'<path fill="{c["fundo"]}" d="M0 0h440v440H0z"/><g transform="translate(20 20)">{o}</g>', "Posição antes do lance 50 das brancas")
    finais = {"dama-h6": [(["Qh6+", "Kxh6", "Rh8#"], "Se o rei captura"), (["Qh6+", "gxh6", "Rxf7#"], "Se o peão captura")],
              "torre-f7": [(["Rxf7", "Qg2#"], "Pretas dão mate")], "dama-d6": [(["Qxd6", "Qg2#"], "Pretas dão mate")]}
    for nome, linhas in finais.items():
        for tema, c in TEMAS.items():
            corpo, css, w = "", "", 60 + 470 * len(linhas)
            for i, (l, leg) in enumerate(linhas):
                o, s, fim = tabuleiro(b, l, 50, tema, "xy"[i], pausa=4)
                assert fim.is_checkmate(), (nome, l)
                corpo += t(leg, 32, 40 + i * 470, 50, c["texto"], peso=800, larg=80) + f'<g transform="translate({40 + i * 470} 76)">{o}</g>'
                css += s
            svg(f"{nome}-{tema}.svg", w, 510, f'<path fill="{c["fundo"]}" d="M0 0h{w}v510H0z"/>' + corpo, " ou ".join(" ".join(l) for l, _ in linhas), css)
    for nome, peca, txt in (("dama-h6", "q", "Dama em h6, entregando a dama"), ("torre-f7", "r", "Torre captura em f7"), ("dama-d6", "q", "Dama captura em d6")):
        for tema, c in TEMAS.items():
            svg(f"lance-{nome}-{tema}.svg", 560, 72,
                f'<rect width="560" height="72" rx="12" fill="{c["botao"]}"/><path fill="{c["casa2"]}" d="M12 0h60v72H12a12 12 0 0 1-12-12V12A12 12 0 0 1 12 0z"/>'
                f'<g transform="translate(7 6) scale(.59)" fill="{PAPEL}" stroke="{TINTA}" stroke-width="4" stroke-linejoin="round">{PECAS[peca]}</g>'
                + t(txt, 29, 92, 46, c["texto"], peso=700, larg=88), txt)


# ── stack: peças que caem e fecham as linhas ─────────────────────────────────
GRUPOS = {"f": (SOL, TINTA), "b": (ROXO, PAPEL), "d": ("#1f6b52", PAPEL), "e": ("#ef7f3a", TINTA)}
# três blocos de 4 fileiras; a última de cada um é a peça reta que cai em pé no vão da direita e faz as 4 sumirem
BLOCOS = [
    [("b", "java", "Java 17"), ("b", "springboot", "Spring Boot 3"), ("d", "postgres", "PostgreSQL"), ("f", "react", "React 19"), ("f", "ts", "TypeScript"), ("e", "docker", "Docker"), ("b", "python", "Python"),
     ("b", "node", "Node.js"), ("e", "actions", "GitHub Actions"), ("f", "js", "JavaScript"), ("f", "angular", "Angular 22"), ("e", "azure", "Azure"), ("d", "duckdb", "DuckDB"), ("b", "csharp", "C#")],
    [("d", "powerbi", "Power BI"), ("e", "playwright", "Playwright"), ("e", "junit", "JUnit 5"), ("f", "tailwind", "Tailwind CSS"), ("b", "hibernate", "Hibernate"), ("b", "security", "Spring Security"), ("d", "flyway", "Flyway"),
     ("e", "vitest", "Vitest"), ("f", "vite", "Vite"), ("b", "dotnet", ".NET 10"), ("f", "shadcn", "shadcn/ui"), ("f", "query", "TanStack Query"), ("d", "parquet", "Parquet"), ("b", "jwt", "JWT")],
    [("d", "leaflet", "Leaflet"), ("f", "canvas", "Canvas"), ("f", "html", "HTML e CSS"), ("e", "caixa", "Testcontainers"), ("b", "openapi", "OpenAPI"), ("d", "gaveta", "IndexedDB"), ("b", "cadeado", "AES-256-GCM"),
     ("b", "chave", "Argon2id"), ("b", "riscv", "RISC-V"), ("b", "chip", "Assembly"), ("e", "janelas", "Windows Server"), ("d", "planilha", "Excel e VBA"), ("b", "mcp", "MCP"), ("d", "dax", "DAX")],
]
FORMAS = {"I": ["####"], "O": ["##", "##"], "T": ["###", ".#."], "S": [".##", "##."], "Z": ["##.", ".##"], "L": ["#..", "###"], "J": ["..#", "###"]}
CL, CA, COLS, FILAS = 89, 88, 14, 4  # largura e altura da casa, em pixels do desenho


def giros():
    """Toda forma em toda rotação, como casas (coluna, fileira) a partir da primeira casa da primeira fileira."""
    vistos = {}
    for nome, f in FORMAS.items():
        c = [(x, y) for y, l in enumerate(f) for x, v in enumerate(l) if v == "#"]
        for _ in range(4):
            c = [(-y, x) for x, y in c]
            my = min(y for _, y in c)
            x0 = min(x for x, y in c if y == my)
            vistos.setdefault(tuple(sorted((x - x0, y - my) for x, y in c)), nome)
    return [(n, c) for c, n in vistos.items()]


def encaixe(sorte, tipos, tentativas):
    """Cobre 13 x 4 com 13 peças, sem buraco."""
    livre, pecas, passos = {(x, y) for x in range(COLS - 1) for y in range(FILAS)}, [], [0]

    def tenta():
        if not livre:
            return True
        passos[0] += 1
        if passos[0] > tentativas:
            return False
        x, y = min(livre, key=lambda c: (c[1], c[0]))
        ops = [(n, [(x + a, y + b) for a, b in c]) for n, c in tipos]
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


def queda(pecas, sorte):
    """Ordem em que as peças podem cair: em cada coluna, a de baixo antes da de cima. None se duas se prendem."""
    dono = {c: i for i, (_, cs) in enumerate(pecas) for c in cs}
    antes = {i: {dono[x, y + 1] for x, y in cs if (x, y + 1) in dono} - {i} for i, (_, cs) in enumerate(pecas)}
    ordem = []
    while len(ordem) < len(pecas):
        prontas = [i for i in antes if i not in ordem and antes[i] <= set(ordem)]
        if not prontas:
            return None
        ordem.append(sorte.choice(prontas))
    return ordem


def faixa_nome(casas):
    """Maior sequência de casas lado a lado na peça: onde vai o nome."""
    return max(([(x + k, y) for k in range(n)] for x, y in casas for n in (4, 3, 2, 1) if all((x + k, y) in casas for k in range(n))), key=lambda f: (len(f), f[0][1]))


def monta_bloco(nomes, semente):
    sorte, tipos, melhor = random.Random(semente), giros(), None
    larguras = {n[2]: contorno(n[2], 42, 800, 70)[1] for n in nomes}
    fila = sorted(nomes[:-1], key=lambda n: -larguras[n[2]])
    for _ in range(4000):
        pecas = encaixe(sorte, tipos, 300)
        ordem = pecas and queda(pecas, sorte)
        if not ordem:
            continue
        cabe = sorted(range(len(pecas)), key=lambda i: -(len(faixa_nome(pecas[i][1])) * CL - (64 if pecas[i][0] == "I" else 0)))
        if any(len(faixa_nome(pecas[i][1])) == 1 for i in cabe):
            continue
        tam = {}
        for i, n in zip(cabe, fila):
            espaco = len(faixa_nome(pecas[i][1])) * CL - 24 - (62 if pecas[i][0] == "I" else 0)
            tam[i] = min(42, 42 * espaco / larguras[n[2]])
        conta = [sum(p[0] == f for p in pecas) for f in FORMAS]
        nota = min(tam.values()) * 2 + sum(min(c, 2) for c in conta) * 3 - max(conta) * 3
        if melhor is None or nota > melhor[0]:
            melhor = nota, pecas, ordem, {i: (n, tam[i]) for i, n in zip(cabe, fila)}
    _, pecas, ordem, quem = melhor
    out = [(pecas[i][0], pecas[i][1], *quem[i]) for i in ordem]
    return out + [("I", [(COLS - 1, y) for y in range(FILAS)], nomes[-1], 42)]


def desenha_peca(S, forma, casas, nome, corpo):
    (g, s, txt), r = nome, 3
    cor, ct = GRUPOS[g]
    casas = set(casas)
    d = ""
    for x, y in sorted(casas):
        d += f'<rect x="{x * CL + r}" y="{y * CA + r}" width="{CL - 2 * r}" height="{CA - 2 * r}" rx="9"/>'
        if (x + 1, y) in casas:
            d += f'<path d="M{x * CL + CL / 2} {y * CA + r}h{CL}v{CA - 2 * r}h-{CL}z"/>'
        if (x, y + 1) in casas:
            d += f'<path d="M{x * CL + r} {y * CA + CA / 2}h{CL - 2 * r}v{CA}h-{CL - 2 * r}z"/>'
    if forma == "O":
        x, y = max(casas)
        d += f'<path d="M{x * CL - 9} {y * CA - 9}h18v18h-18z"/>'
    faixa = faixa_nome(casas)
    w = contorno(txt, corpo, 800, 70)[1]
    (x0, y0), n = faixa[0], len(faixa)
    meio = lambda y: y * CA + CA / 2
    if forma == "I" and n == 4:
        ix = x0 * CL + (n * CL - w - 62) / 2 + 24
        tx = ix + 38 + w / 2
    else:
        tx = x0 * CL + n * CL / 2
        # símbolo na casa de fora da faixa do nome mais perto do centro da peça
        fora = [c for c in casas if c not in faixa]
        if forma == "O":
            ix, y1 = tx, fora[0][1]
        else:
            ix, y1 = min(fora, key=lambda c: (abs(c[1] - y0), abs(c[0] * CL + CL / 2 - tx)))
            ix = ix * CL + CL / 2
    iy = meio(y0) if forma == "I" and n == 4 else meio(y1)
    return (f'<g fill="{cor}">{d}</g><svg x="{ix - 24:.0f}" y="{iy - 24:.0f}" width="48" height="48" viewBox="{S[s][0]}" fill="{ct}" color="{ct}">{S[s][1]}</svg>'
            + t(txt, corpo, tx, meio(y0) + corpo * .36, ct, peso=800, larg=70, a="m"))


def stack():
    """O bloco novo se monta sobre o anterior, deixando um vão na direita. A peça reta desce pelo vão, as 4 fileiras de baixo somem e o novo desce."""
    js = (SITE / "js/stack/simbolos.js").read_text().split("let folha")[0]
    S = json.loads(subprocess.check_output(["node", "-e", js + ";process.stdout.write(JSON.stringify(S))"]))
    blocos = [monta_bloco(b, 7 + i) for i, b in enumerate(BLOCOS)]
    M, W, H, X = len(blocos), 1280, FILAS * CA, (1280 - COLS * CL) / 2
    CAI, PASSO_P = .5, .58
    T = 13 * PASSO_P + 2.2  # tempo de cada bloco: 13 quedas, a reta, o brilho e a descida
    total = M * T
    pc = lambda s: f"{s / total * 100:.2f}%"
    css = (f".k{{animation:k {total:.2f}s infinite}}@keyframes k{{0%,{pc(T - .25)}{{transform:none;opacity:1;animation-timing-function:cubic-bezier(.5,0,.9,.6)}}{pc(T)},{pc(2 * T - .35)}{{transform:translateY({H}px);opacity:1}}"
           f"{pc(2 * T - .25)},{pc(total - .02)}{{transform:translateY({H}px);opacity:0}}100%{{transform:none;opacity:0}}}}"
           f".b{{opacity:0;animation:b {total:.2f}s infinite}}@keyframes b{{0%,{pc(2 * T - .95)}{{opacity:0}}{pc(2 * T - .85)}{{opacity:.85}}{pc(2 * T - .7)}{{opacity:.1}}{pc(2 * T - .5)},{pc(2 * T - .3)}{{opacity:.95}}{pc(2 * T - .2)},100%{{opacity:0}}}}")
    anim = parado = ""
    cresce = ".c{animation:c .5s cubic-bezier(.5,0,.9,.6) both}@keyframes c{from{transform:translateY(-1100px)}to{transform:none}}"
    for k, bloco in enumerate(blocos):
        hora = (1 - k) % M * T + .4  # o primeiro já está embaixo e o segundo começa a cair
        grupo = fixo = ""
        for j, (forma, casas, nome, corpo) in enumerate(bloco):
            d, reta = desenha_peca(S, forma, casas, nome, corpo), j == len(bloco) - 1
            ini = 2 * T - 1.55 if reta else j * PASSO_P
            topo = (max(y for _, y in casas) + 1) * CA + (H if reta else 0) + 20
            q = f"q{k}_{j}"
            css += f".{q}{{animation:{q} {total:.2f}s infinite}}@keyframes {q}{{0%,{pc(ini)}{{transform:translateY(-{topo}px);animation-timing-function:cubic-bezier(.45,.1,.9,.6)}}{pc(ini + CAI)},100%{{transform:none}}}}"
            grupo += f'<g class="{q}" style="animation-delay:-{hora:.2f}s">{d}</g>'
            fixo += f'<g class="c" style="animation-delay:{(k - 1) * .75 + j * .055:.2f}s">{d}</g>' if k else d
        css += f".k{k}{{animation-delay:-{hora:.2f}s;" + ("opacity:0" if k == 2 else f"transform:translateY({H if k == 0 else 0}px)") + "}"
        anim += f'<g class="k k{k}">{grupo}<path class="b" style="animation-delay:-{hora:.2f}s" fill="#fff" d="M0 0h{COLS * CL}v{H}H0z"/></g>'
        parado += f'<g transform="translate({X} {16 + (M - 1 - k) * H})">{fixo}</g>'
    for tema, c in TEMAS.items():
        svg(f"stack-{tema}.svg", W, 2 * H + 32, f'<path fill="{c["fundo"]}" d="M0 0h{W}v{2 * H + 32}H0z"/><g transform="translate({X} 16)">{anim}</g>', "Stack de Lucas Rikelmi em peças que caem, se encaixam e somem quando as fileiras enchem", css)
        svg(f"stack-completa-{tema}.svg", W, M * H + 32, f'<path fill="{c["fundo"]}" d="M0 0h{W}v{M * H + 32}H0z"/>{parado}', "Stack completa de Lucas Rikelmi em peças encaixadas", cresce)
        txt = "Parar e ver a stack completa"
        w = contorno(txt, 29, 700, 88)[1] + 96
        svg(f"ver-stack-{tema}.svg", round(w), 72, f'<rect width="{w:.0f}" height="72" rx="36" fill="{SOL}"/><path fill="{TINTA}" d="M30 23h9v26h-9zM46 23h9v26h-9z"/>' + t(txt, 29, 68, 46, TINTA, peso=700, larg=88), txt)


# ── botões dos links ─────────────────────────────────────────────────────────
def botoes():
    simb = (SITE / "js/stack/simbolos.js").read_text().split("let folha")[0]
    gh = json.loads(subprocess.check_output(["node", "-e", simb + ";process.stdout.write(JSON.stringify(S.github))"]))[1]
    html = (SITE / "index.html").read_text()
    li = html.split('aria-label="LinkedIn de Lucas Rikelmi">')[1].split("</svg>")[0].split(">", 1)[1]
    tr = '<g fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round"><path d="{}"/></g>'
    icones = {"linkedin": ("LinkedIn", li), "portfolio": ("Portfólio", tr.format("M3 11l9-8 9 8M5.500 9.500V21h13V9.500M10 21v-6h4v6")),
              "curriculo": ("Currículo", tr.format("M5 2h10l4 4v16H5zM15 2v4h4M9 11h6M9 15h6")), "email": ("E-mail", tr.format("M2 5h20v14H2zM2 6l10 8 10-8"))}
    for tema, c in TEMAS.items():
        for k, (nome, ic) in icones.items():
            w = contorno(nome, 24, 700, 95)[1] + 76
            svg(f"link-{k}-{tema}.svg", round(w), 52, f'<rect width="{w:.0f}" height="52" rx="26" fill="{c["botao"]}"/><svg x="20" y="14" width="24" height="24" viewBox="0 0 24 24" fill="{c["texto"]}" color="{c["texto"]}">{ic}</svg>'
                + t(nome, 24, 54, 34.5, c["texto"], peso=700, larg=95), nome)
        w = contorno("Ver lance a lance", 24, 700, 95)[1] + 84
        svg(f"link-lances-{tema}.svg", round(w), 52, f'<rect width="{w:.0f}" height="52" rx="26" fill="{SOL}"/><path fill="{TINTA}" d="M24 16l16 10-16 10z"/>' + t("Ver lance a lance", 24, 54, 34.5, TINTA, peso=700, larg=95), "Ver lance a lance")
        svg(f"github-{tema}.svg", 24, 24, f'<g fill="{c["texto"]}">{gh}</g>', "GitHub")
        svg(f"abrir-{tema}.svg", 24, 24, f'<g color="{c["texto"]}">' + tr.format("M7 17L17 7M8.500 7H17v8.500") + "</g>", "Abrir")


abertura()
navegavel()
respostas()
stack()
botoes()
