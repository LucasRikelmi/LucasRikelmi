#!/usr/bin/env python3
"""Gera os SVGs do README: abertura com o tabuleiro, respostas do xadrez, stack em peças e botões.

Uso: python3 ferramentas/artes.py <pasta do repo lucasrikelmi.dev>
Precisa de fonttools, brotli e chess. O GitHub não carrega fonte externa em SVG, então todo texto vira contorno.
Cada arquivo sai em -claro e -escuro. As animações param com prefers-reduced-motion e mostram a posição final.
"""
import functools, json, pathlib, random, re, subprocess, sys
import chess
import tetris
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

SITE = pathlib.Path(sys.argv[1]).resolve()
SAI = pathlib.Path(__file__).resolve().parent.parent / "imagens"
TINTA, PAPEL, ROXO, SOL = "#1d1533", "#fdfcff", "#6436cc", "#ffc02e"
TEMAS = {
    "claro": dict(fundo="#f1ecfb", texto=TINTA, fraco="#544a6e", casa1="#f0dcbc", casa2="#b1845a", borda="#4a2c1a", botao="#f1ecfb", tecla="#b7a0f2"),
    "escuro": dict(fundo="#1a132e", texto=PAPEL, fraco="#c9bfe6", casa1="#ead4b0", casa2="#a47650", borda="#38200f", botao="#2a2046", tecla="#7a5cc9"),
}
_f = {}


def compacta(d):
    """Mesmo contorno em coordenadas relativas, sem comando repetido. A conta é feita em décimos inteiros, sem acumular arredondamento."""
    o, x, y, x0, y0, ant = [], 0, 0, 0, 0, ""

    def poe(cmd, *vs):
        nonlocal ant
        for i, v in enumerate(vs):
            n = f"{abs(v) // 10 or ''}" + (f".{abs(v) % 10}" if v % 10 else "") if v else "0"
            if i == 0 and cmd != ant:
                o.append(cmd)
            elif v >= 0:
                o.append(" ")
            o.append("-" * (v < 0) + n)
        ant = cmd

    for cmd, args in re.findall(r"([MLHVQCZ])([^A-Z]*)", d):
        n = [round(float(v) * 10) for v in re.findall(r"-?[\d.]+", args)]
        if cmd == "Z":
            o.append("z")
            x, y, ant = x0, y0, ""
        elif cmd == "M":
            poe("m", n[0] - x, n[1] - y)
            x, y = x0, y0 = n[:2]
            ant = "l"  # depois de m, os pares seguintes já são linhas
            for i in range(2, len(n), 2):
                poe("l", n[i] - x, n[i + 1] - y)
                x, y = n[i:i + 2]
        elif cmd == "H":
            poe("h", n[0] - x)
            x = n[0]
        elif cmd == "V":
            poe("v", n[0] - y)
            y = n[0]
        else:
            tam = {"L": 2, "Q": 4, "C": 6}[cmd]
            for i in range(0, len(n), tam):
                poe(cmd.lower(), *(v - (y if j % 2 else x) for j, v in enumerate(n[i:i + tam])))
                x, y = n[i + tam - 2:i + tam]
    return "".join(o)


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
    return compacta(p.getCommands()), w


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
           + ".bar,.barra{transform:scaleY(var(--b,.5));transition:transform .25s}.barra{transform:scaleX(var(--b,.5))}" + "".join(f".p{i}{{transform:var(--p{i},none);opacity:var(--o{i},1)}}" for i in range(32))
           + ".pc{transition:transform .22s ease-out,opacity .1s .15s}.e{display:none}.e0{display:inline}:target:not(#n0)~svg .e0{display:none}"
           + "a{cursor:pointer;touch-action:manipulation;-webkit-tap-highlight-color:transparent}a:focus-visible{opacity:.75}@media(hover:hover){a:hover{opacity:.75}}.alvo{animation:alvo 1s ease-in-out infinite alternate}@keyframes alvo{from{stroke-opacity:.35}}"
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

    # o que aparece nas duas telas é desenhado uma vez só, em <defs>
    pronto = {}

    def usa(chave, faz, extra=""):
        i = pronto.setdefault(chave, (f"u{len(pronto)}", None))
        if i[1] is None:
            i = pronto[chave] = (i[0], faz())
        return f'<use href="#{i[0]}"{extra}/>'

    def texto(n):
        o = letras(nome(n), 60, 0, 54, "currentColor", larg=75)
        if n:
            x = DADOS[n - 1]
            et, w = etiqueta(letras, x["tipo"], 74)
            av = f"mate em {abs(x['mate'])}" if x["mate"] is not None else f"{x['cp'] / 100:+.1f}".replace(".", ",").replace("-", "−")
            o += et + letras(av, 27, w + 18, 104, "currentColor", 700, 88)
        return o + letras(recado(n), 27, 0, 152, "currentColor", 600, 88)

    def tecla(k, w, h):
        return (f'<rect width="{w}" height="{h}" rx="{h / 2}" fill="{SOL}"/><g transform="translate({w / 2 - 24} {h / 2 - 24}) scale(2)" fill="{TINTA}" stroke="{TINTA}" '
                f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="{ICONE[k]}"/></g>')

    def cena(L, em_pe):
        T8, e = 8 * L, L / 100
        # no celular a barra de avaliação fica deitada embaixo, e o tabuleiro ganha a largura da tela
        faixa, x0 = (T8 + 14, 27) if em_pe else (T8 + 41, 0)
        o = tabuleiro(chess.Board(None), [], L, "claro", "z")[0]
        if em_pe:
            o += (f'<path fill="{TINTA}" d="M-7 {T8 + 73}h{T8 + 14}v16h-{T8 + 14}z"/><g transform="translate(-7 {T8 + 73})"><path class="barra" fill="{PAPEL}" d="M0 0h{T8 + 14}v16H0z"/></g>'
                  f'<path fill="none" stroke="#7a5cc9" stroke-width="2" d="M-7 {T8 + 73}h{T8 + 14}v16h-{T8 + 14}z"/>')
        else:
            o += (f'<path fill="{TINTA}" d="M-34-7h16v{T8 + 14}h-16z"/><g transform="translate(-34 {T8 + 7}) scale(1 -1)"><path class="bar" fill="{PAPEL}" d="M0 0h16v{T8 + 14}H0z"/></g>'
                  f'<path fill="none" stroke="#7a5cc9" stroke-width="2" d="M-34-7h16v{T8 + 14}h-16z"/>')
        for n in range(1, N + 1):
            m = posicao(n - 1).parse_san(SANS[n - 1])
            o += f'<path class="e e{n}" fill="{SOL}" fill-opacity=".7" d="' + "".join("M{} {}h{L}v{L}h-{L}z".format(*xy(q, L), L=L) for q in (m.from_square, m.to_square)) + '"/>'
            if posicao(n).is_check():
                o += f'<g class="e e{n}">{xeque(posicao(n), L)}</g>'
        o += f'<g transform="scale({e})" stroke-width="4" stroke-linejoin="round" stroke-linecap="round">'
        for i, (q, sq) in enumerate(pecas):
            cor = f'fill="{PAPEL}" stroke="{TINTA}"' if q.color else f'fill="{TINTA}" stroke="#efe9fd"'
            o += '<g class="pc p{}"><g transform="translate({} {})" {}>{}</g></g>'.format(i, *xy(sq, 100), cor, usa(q.symbol().lower(), lambda q=q: PECAS[q.symbol().lower()]))
        cima, baixo = (-65, T8 + 17) if em_pe else (-67, T8 + 21)
        o += f'</g><g transform="translate({x0})">' + caixa(cima, faixa, 1) + caixa(baixo, faixa, 0) + "</g>"
        w, h, vao = (133, 96, 145) if em_pe else (134, 84, 146)
        lado, yb = "", 176 if em_pe else 190
        for n in range(N + 1):
            x = DADOS[n - 1] if n else None
            rel = x["relogio"] if n else [1500, 1500]
            o += f'<g class="e e{n}">'
            for c, y in ((1, cima), (0, baixo)):
                a = (rel[c], n < N and n % 2 == c, rel[c] < 60)
                o += usa(a, lambda a=a: desenha_hora(letras, *a), f' x="{x0 + faixa - 146}" y="{y}"')
            if n >= 98:
                o += decisivo(L, ("Lance 50", "vale o título") if n == 98 else ("Brilhante", "Karjakin abandona"), n == 98)
            if n:
                o += selo(x["tipo"], posicao(n - 1).parse_san(x["san"]).to_square, L)
            # tocar na metade direita do tabuleiro avança, na esquerda volta
            for d, xm in ((max(0, n - 1), 0), (min(N, n + 1), T8 // 2)):
                o += f'<a href="#n{d}" tabindex="-1" aria-hidden="true"><path fill="none" pointer-events="all" d="M{xm} 0h{T8 // 2}v{T8}h-{T8 // 2}z"/></a>'
            o += "</g>"
            r = usa(("t", n), lambda n=n: texto(n))
            lado += f'<g class="e e{n}">' + (f'{r}<a href="{PERFIL}#um-lance-vale-o-t%C3%ADtulo-mundial"><path fill="none" pointer-events="all" d="M0 124h560v40H0z"/><path stroke="{SOL}" stroke-width="3" d="M0 162h{larg(recado(n), 27, 600, 88):.0f}"/></a>' if n == 98 else r)
            for j, (k, d) in enumerate(zip(ICONE, (0, max(0, n - 1), min(N, n + 1), N))):
                lado += f'<a href="#n{d}" aria-label="{k}">' + usa((k, em_pe), lambda k=k: tecla(k, w, h), f' x="{j * vao}" y="{yb}"') + "</a>"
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
        wv = larg("Voltar ao perfil", 25, 700, 88)
        volta = lambda x, y: (f'<a href="{PERFIL}"><path fill="none" pointer-events="all" d="M{x - 12:.0f} {y - 40}h{wv + 24:.0f}v64h-{wv + 24:.0f}z"/>' + letras("Voltar ao perfil", 25, x, y, "currentColor", 700, 88)
                              + f'<path stroke="{SOL}" stroke-width="3" d="M{x:.0f} {y + 8}h{wv:.0f}"/></a>')
        if em_pe:
            return f'<svg class="em-pe" viewBox="0 0 600 1030"><g transform="translate(16 73)">{o}</g><g transform="translate(16 742)">{lado}{volta(568 - wv, 42)}</g></svg>'
        return f'<svg class="deitado" viewBox="0 0 1280 700"><g transform="translate(66 102)">{o}</g><g transform="translate(656 30)">{lado}{volta(0, 638)}</g></svg>'

    corpo = cena(62, False) + cena(71, True)
    alvos = "".join(f'<g id="n{n}"/>' for n in range(N + 1))
    comum = "".join(f'<g id="{i}">{d}</g>' for i, d in pronto.values())
    (SAI / "partida.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%"><title>Carlsen x Karjakin, 2016, lance a lance</title>'
                                     f"<style>{css}</style>{alvos}<rect class=\"fundo\" width=\"100%\" height=\"100%\"/>{letras.defs()}<defs>{selos()}{comum}</defs>{corpo}</svg>\n")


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
                f'<rect width="560" height="72" rx="12" fill="{c["botao"]}"/><path fill="{c["tecla"]}" d="M12 0h60v72H12a12 12 0 0 1-12-12V12A12 12 0 0 1 12 0z"/>'
                f'<g transform="translate(7 6) scale(.59)" fill="{PAPEL}" stroke="{TINTA}" stroke-width="4" stroke-linejoin="round">{PECAS[peca]}</g>'
                + t(txt, 29, 92, 46, c["texto"], peso=700, larg=88), txt)


# ── stack: peças que caem e fecham as linhas ─────────────────────────────────
GRUPOS = {"f": (SOL, TINTA), "b": (ROXO, PAPEL), "d": ("#1f6b52", PAPEL), "e": ("#ef7f3a", TINTA)}
FERRAMENTAS = [
    ("b", "java", "Java 17"), ("b", "springboot", "Spring Boot 3"), ("d", "postgres", "PostgreSQL"), ("f", "react", "React 19"),
    ("f", "ts", "TypeScript"), ("e", "docker", "Docker"), ("b", "python", "Python"), ("b", "node", "Node.js"),
    ("e", "actions", "GitHub Actions"), ("f", "js", "JavaScript"), ("f", "angular", "Angular 22"), ("e", "azure", "Azure"),
    ("d", "duckdb", "DuckDB"), ("b", "csharp", "C#"), ("d", "powerbi", "Power BI"), ("e", "playwright", "Playwright"),
    ("e", "junit", "JUnit 5"), ("f", "tailwind", "Tailwind CSS"), ("b", "hibernate", "Hibernate"), ("b", "security", "Spring Security"),
    ("d", "flyway", "Flyway"), ("e", "vitest", "Vitest"), ("f", "vite", "Vite"), ("b", "dotnet", ".NET 10"),
    ("f", "shadcn", "shadcn/ui"), ("f", "query", "TanStack Query"), ("d", "parquet", "Parquet"), ("b", "jwt", "JWT"),
    ("d", "leaflet", "Leaflet"), ("f", "canvas", "Canvas"), ("f", "html", "HTML e CSS"), ("e", "caixa", "Testcontainers"),
    ("b", "openapi", "OpenAPI"), ("d", "gaveta", "IndexedDB"), ("b", "cadeado", "AES-256-GCM"), ("b", "chave", "Argon2id"),
    ("b", "riscv", "RISC-V"), ("b", "chip", "Assembly"), ("e", "janelas", "Windows Server"), ("d", "planilha", "Excel e VBA"),
    ("b", "mcp", "MCP"), ("d", "dax", "DAX"),
]
CL, CA, COLS, FILAS, PARADAS = 89, 88, 14, 12, 12  # largura e altura da casa; colunas; fileiras do quadro que anda e do parado
SEMENTE = 46  # escolhida com ferramentas/sorteio.py, que compara centenas de partidas


def medidas(casas, forma):
    """Largura livre para o nome e se o símbolo fica ao lado dele."""
    n = len(tetris.faixa(casas))
    junto = forma == "I" and n == 4
    return n * CL - (14 if n == 1 else 24) - (62 if junto else 0), junto


@functools.cache
def largura(nome):
    return contorno(nome, 42, 800, 70)[1]


def cabe(nome, forma, casas):
    return medidas(casas, forma)[0] >= largura(nome) * .88


def corpo_da_peca(cor, casas, alto):
    """Fundo da peça em fatias {fileira: svg} e emendas {fileira de baixo: svg}: quando uma fileira some, a peça é cortada."""
    r, casas, topo = 3, set(casas), lambda y: (alto - 1 - y) * CA
    fundo, emenda = {}, {}
    for y in {y for _, y in casas}:
        xs = [x for x, b in casas if b == y]  # em toda peça, cada fileira é contínua
        fundo[y] = f'<rect x="{min(xs) * CL + r}" y="{topo(y) + r}" width="{len(xs) * CL - 2 * r}" height="{CA - 2 * r}" rx="9" fill="{cor}"/>'
        ac = [x for x in xs if (x, y + 1) in casas]
        if ac:
            emenda[y] = f'<path fill="{cor}" d="M{min(ac) * CL + r} {topo(y) - 13}h{len(ac) * CL - 2 * r}v26h-{len(ac) * CL - 2 * r}z"/>'
    return fundo, emenda


def rotulos(quem, casas, alto, minimo=.7):
    """[(fileira, casas que ocupa, svg)] do nome e do símbolo. O nome fica na faixa mais larga; se não couber, vai só o símbolo."""
    g, s, nome = quem
    ct, casas, w = GRUPOS[g][1], set(casas), largura(nome)
    meio = lambda y: (alto - 1 - y) * CA + CA / 2
    f = tetris.faixa(casas)
    (x0, y0), n = f[0], len(f)
    tx, fora = (x0 + n / 2) * CL, [c for c in casas if c not in f]
    icone = lambda x, y: f'<use href="#i{s}" x="{x - 24:.0f}" y="{meio(y) - 24:.0f}" color="{ct}" fill="{ct}"/>'
    escreve = lambda x, k: f'<use href="#n{s}" transform="translate({x:.0f} {meio(y0) + 15 * k:.0f}) scale({k:.2f})" fill="{ct}"/>'
    k = min(1, (n * CL - (14 if n == 1 else 24)) / w)
    if not fora:  # pedaço de uma fileira só: os dois lado a lado, ou o nome, ou o símbolo
        lado = min(1, (n * CL - 86) / w)
        if lado >= .88 and s != "dotnet":  # o símbolo do .NET é o próprio nome escrito
            return [(y0, f, icone(tx - w * lado / 2 - 7, y0) + escreve(tx + 31, lado))]
        return [(y0, f, escreve(tx, k) if k >= minimo else icone(tx, y0))]
    if k < minimo:
        return [(y0, f, icone(tx, y0))]
    x1, y1 = min(sorted(fora), key=lambda c: (abs(c[1] - y0), abs((c[0] + .5) * CL - tx)))
    dupla = [c for c in fora if c[1] == y1] if len(fora) == 2 and {x for x, y in fora if y == y1} == {x for x, _ in f} else [(x1, y1)]
    return [(y0, f, escreve(tx, k)), (y1, dupla, icone(sum(x + .5 for x, _ in dupla) / len(dupla) * CL, y1))]


def stack():
    js = (SITE / "js/stack/simbolos.js").read_text().split("let folha")[0]
    S = json.loads(subprocess.check_output(["node", "-e", js + ";process.stdout.write(JSON.stringify(S))"]))
    quem, X, W = {n[2]: n for n in FERRAMENTAS}, (1280 - COLS * CL) / 2, 1280
    defs = "<defs>" + "".join(f'<svg id="i{s}" width="48" height="48" viewBox="{S[s][0]}">{S[s][1]}</svg><path id="n{s}" d="{contorno(n, 42, 800, 70, a="m")[0]}"/>' for _, s, n in FERRAMENTAS) + "</defs>"

    # quadro que anda: uma partida sorteada, com a hora em que cada peça cai e cada fileira some
    jogo = tetris.partida(list(quem), cabe, COLS, FILAS, 2, SEMENTE)
    CAI, BRILHO, hora, quedas, cortes = .42, .34, .3, [], []  # cortes: (peça que causou, hora, alturas que somem, descidas, duração)
    for i, (*_, etapas) in enumerate(jogo):
        quedas.append(hora)
        t0 = hora + CAI
        for somem, desce in etapas:
            dura = .2 + .06 * max(desce.values(), default=0)
            cortes.append((i, t0, somem, desce, dura))
            t0 += BRILHO + dura + .05
        hora = max(hora + .54, t0 + (.05 if etapas else 0))
    total = hora + .5
    pc = lambda s: f"{s / total * 100:.2f}%".replace(".00%", "%")

    # vida de cada fatia: [(hora, duração, quanto desce)] e a hora em que some
    vida, altura = {}, {}
    for i, (*_, cs, _) in enumerate(jogo):
        for y in {y for _, y in cs}:
            vida[i, y], altura[i, y] = [[], None], y
    for i, t0, somem, desce, dura in cortes:
        for k in vida:
            if k[0] <= i and vida[k][1] is None and altura[k] in somem:
                vida[k][1] = t0 + BRILHO - .06
        for k, n in desce.items():
            vida[k][0].append((t0 + BRILHO, dura, n))
            altura[k] -= n
    assert all(v[1] for v in vida.values())

    # começa a mostrar com o quadro cheio, pouco antes de uma fileira sumir
    ocupa = [sum(4 for q in quedas if q < t0) - sum(COLS * len(c[2]) for c in cortes if c[1] < t0) for _, t0, *_ in cortes]
    zero = cortes[max(range(len(cortes)), key=lambda n: ocupa[n])][1] - 2
    classes, regras = {}, []

    def caminho(k, nasce=None, morre=None):
        """Classe com a vida de um desenho preso à fatia k: cai, desce com ela e some. Rótulo novo aparece quando a peça é cortada."""
        i, (desce, some) = k[0], vida[k]
        some, d, alto = min(some, morre or some), 0, (FILAS + 1) * CA
        if nasce:
            q, base = f"0%{{transform:none;opacity:0}}{pc(nasce)}{{opacity:0}}{pc(nasce + .12)}{{opacity:1}}", (0, int(zero > nasce))
        else:
            q = f"0%,{pc(quedas[i])}{{transform:translateY(-{alto}px);opacity:1;animation-timing-function:cubic-bezier(.45,.1,.9,.6)}}{pc(quedas[i] + CAI)}{{transform:none}}"
            base = (0, 1) if zero > quedas[i] + CAI else (-alto, 1)
        for t0, dura, n in desce:
            if t0 >= some:
                break
            q += f"{pc(t0)}{{transform:translateY({d}px);animation-timing-function:cubic-bezier(.5,.05,.6,1)}}{pc(t0 + dura)}{{transform:translateY({d + n * CA}px)}}"
            d += n * CA
            if t0 < zero:
                base = (d, base[1])
        q += f"{pc(some)}{{transform:translateY({d}px);opacity:1}}{pc(some + .06)},100%{{transform:translateY({d}px);opacity:0}}"
        if some < zero:
            base = (d, 0)
        if q not in classes:
            c = classes[q] = f"q{len(classes)}"
            regras.append(f".{c}{{transform:translateY({base[0]}px);opacity:{base[1]};animation-name:{c}}}@keyframes {c}{{{q}}}")
        return classes[q]

    baixo = cima = ""
    for i, (nome, forma, cs, _) in enumerate(jogo):
        fundo, emenda = corpo_da_peca(GRUPOS[quem[nome][0]][0], cs, FILAS)
        ys = sorted(fundo)
        for y, d in emenda.items():
            baixo += f'<g class="a {caminho((i, y), None, vida[i, y + 1][1])}">{d}</g>'
        for y, d in fundo.items():
            cima += f'<g class="a {caminho((i, y))}">{d}</g>'
        # rótulos: a cada corte, o pedaço que perdeu o nome ou o símbolo ganha outro
        horas = sorted({vida[i, y][1] for y in ys})
        vivos = [[y, set(f), d, None] for y, f, d in rotulos(quem[nome], cs, FILAS)]
        for h in horas:
            resto = [y for y in ys if vida[i, y][1] > h]
            grupos = []
            for y in resto:
                if grupos and grupos[-1][-1] == y - 1:
                    grupos[-1].append(y)
                else:
                    grupos.append([y])
            ficam = []
            for v in vivos:
                if v[0] in resto:
                    ficam.append(v)
                else:
                    cima += f'<g class="a {caminho((i, v[0]), v[3])}">{v[2]}</g>'
            for g in grupos:
                tem = [v for v in ficam if v[0] in g]
                novo = rotulos(quem[nome], [(x, y) for x, y in cs if y in g], FILAS)
                # quem ainda tem o nome fica como está; sem nome, troca o símbolo pelo nome se ele couber
                if any("#n" in v[2] for v in tem) or (tem and not any("#n" in d for *_, d in novo)):
                    continue
                for v in tem:
                    cima += f'<g class="a {caminho((i, v[0]), v[3], h)}">{v[2]}</g>'
                    ficam.remove(v)
                ficam += [[y, set(f), d, h] for y, f, d in novo]
            vivos = ficam
        assert not vivos
    for n, (_, t0, somem, *_) in enumerate(cortes):
        for y in somem:
            cima += f'<path class="a f{n}" fill="#fff" d="M0 {(FILAS - 1 - y) * CA + 3}h{COLS * CL}v{CA - 6}H0z"/>'
        regras.append(f".f{n}{{opacity:0;animation-name:f{n}}}@keyframes f{n}{{0%,{pc(t0)}{{opacity:0}}{pc(t0 + .07)}{{opacity:.9}}{pc(t0 + .15)}{{opacity:.15}}{pc(t0 + .25)}{{opacity:.95}}{pc(t0 + .36)},100%{{opacity:0}}}}")
    regras.insert(0, f".a{{animation:{total:.2f}s -{zero:.2f}s infinite}}")

    # quadro parado: todas de uma vez; as do alto caem quando ele abre
    sorte, ordem, par = random.Random(SEMENTE), None, None
    while not par:
        ps = tetris.cobre([(x, y) for x in range(COLS) for y in range(PARADAS)], tetris.GIROS, sorte, 3000)
        ordem = ps and tetris.ordem_de_queda(ps, sorte)
        par = ordem and tetris.distribui(ps, list(quem), cabe, {}, sorte)
    parado = ""
    for j, i in enumerate(ordem):
        fundo, emenda = corpo_da_peca(GRUPOS[quem[par[i]][0]][0], ps[i][1], PARADAS)
        escrito = "".join(d for *_, d in rotulos(quem[par[i]], ps[i][1], PARADAS))
        atraso = f' class="c" style="animation-delay:{(j - 24) * .07:.2f}s"' if j >= 24 else ""
        parado += f'<g{atraso}>{"".join(emenda.values())}{"".join(fundo.values())}{escrito}</g>'
    cresce = ".c{animation:c .5s cubic-bezier(.5,0,.9,.6) both}@keyframes c{from{transform:translateY(-1100px)}to{transform:none}}"
    for tema, c in TEMAS.items():
        for nome, corpo, css, filas in (("stack", baixo + cima, "".join(regras), FILAS), ("stack-completa", parado, cresce, PARADAS)):
            svg(f"{nome}-{tema}.svg", W, filas * CA + 32, f'<path fill="{c["fundo"]}" d="M0 0h{W}v{filas * CA + 32}H0z"/>{defs}<g transform="translate({X} 16)">{corpo}</g>', "Stack de Lucas Rikelmi em peças que caem, se encaixam e somem quando a fileira enche", css)
        svg(f"respiro-{tema}.svg", 40, 40, "", "")
        for arq, txt, ic in (("ver-stack", "Parar e ver a stack completa", "M30 23h9v26h-9zM46 23h9v26h-9z"), ("soltar-stack", "Soltar as peças", "M31 21l25 15-25 15z")):
            w = contorno("Parar e ver a stack completa", 29, 700, 88)[1] + 96  # mesma largura nos dois, para o botão não mudar de tamanho
            svg(f"{arq}-{tema}.svg", round(w), 72, f'<rect width="{w:.0f}" height="72" rx="36" fill="{SOL}"/><g transform="translate({(w - 96 - contorno(txt, 29, 700, 88)[1]) / 2:.0f})"><path fill="{TINTA}" d="{ic}"/>' + t(txt, 29, 68, 46, TINTA, peso=700, larg=88) + "</g>", txt)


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


if __name__ == "__main__":
    abertura()
    navegavel()
    respostas()
    stack()
    botoes()
