#!/usr/bin/env python3
"""Gera os SVGs do README: abertura com o tabuleiro, respostas do xadrez, stack em peças e botões.

Uso: python3 ferramentas/artes.py <pasta do repo lucasrikelmi.dev>
Precisa de fonttools, brotli e chess. O GitHub não carrega fonte externa em SVG, então todo texto vira contorno.
Cada arquivo sai em -claro e -escuro. As animações param com prefers-reduced-motion e mostram a posição final.
"""
import json, pathlib, subprocess, sys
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
    "q": '<path d="M20 26l15 18 5-27 10 25 10-25 5 27 15-18-10 48H30zM26 74h48v13H26z"/><circle cx="20" cy="23" r="5"/><circle cx="40" cy="14" r="5"/><circle cx="60" cy="14" r="5"/><circle cx="80" cy="23" r="5"/>',
    "k": '<path d="M46 8h8v8h8v8h-8v10h-8V24h-8v-8h8zM50 34c14-10 34-2 27 17-3 9-9 15-11 23H34c-2-8-8-14-11-23-7-19 13-27 27-17zM26 74h48v13H26z"/>',
}
PARTIDA = ("e4 c5 Nf3 d6 d4 cxd4 Nxd4 Nf6 f3 e5 Nb3 Be7 c4 a5 Be3 a4 Nc1 O-O Nc3 Qa5 Qd2 Na6 Be2 Nc5 O-O Bd7 Rb1 Rfc8 b4 axb3 axb3 "
           "Qd8 Nd3 Ne6 Nb4 Bc6 Rfd1 h5 Bf1 h4 Qf2 Nd7 g3 Ra3 Bh3 Rca8 Nc2 R3a6 Nb4 Ra5 Nc2 b6 Rd2 Qc7 Rbd1 Bf8 gxh4 Nf4 Bxf4 exf4 "
           "Bxd7 Qxd7 Nb4 Ra3 Nxc6 Qxc6 Nb5 Rxb3 Nd4 Qxc4 Nxb3 Qxb3 Qe2 Be7 Kg2 Qe6 h5 Ra3 Rd3 Ra2 R3d2 Ra3 Rd3 Ra7 Rd5 Rc7 Qd2 Qf6 "
           "Rf5 Qh4 Rc1 Ra7 Qxf4 Ra2+ Kh1").split()


def antes_do_fim():
    b = chess.Board()
    for m in PARTIDA:
        b.push_san(m)
    return b


def xy(c, L):
    return chess.square_file(c) * L, (7 - chess.square_rank(c)) * L


def tabuleiro(b0, lances, L, tema, k, passo=1.4, pausa=6.0, inicio=.8, seta=None):
    """Desenha a posição final e anima as peças desde b0. Devolve (corpo, css)."""
    c = TEMAS[tema]
    b, onde, sumiu, mov = b0.copy(), {}, {}, {}
    for s, p in b.piece_map().items():
        onde[s] = len(onde)
        mov[onde[s]] = [p, [(0, s)]]
    lista = []
    for i, san in enumerate(lances):
        m = b.parse_san(san)
        lista.append(m)
        ini = inicio + i * passo
        if m.to_square in onde:
            sumiu[onde[m.to_square]] = ini + .45
        n = onde.pop(m.from_square)
        onde[m.to_square] = n
        mov[n][1].append((ini, m.to_square))
        b.push(m)
    total = inicio + len(lances) * passo + pausa
    pc = lambda s: f"{s / total * 100:.2f}%"
    o = f'<path fill="{c["borda"]}" d="M-7-7h{8 * L + 14}v{8 * L + 14}h-{8 * L + 14}z"/><path fill="{c["casa1"]}" d="M0 0h{8 * L}v{8 * L}H0z"/><path fill="{c["casa2"]}" d="'
    o += "".join(f"M{x * L} {y * L}h{L}v{L}h-{L}z" for y in range(8) for x in range(8) if (x + y) % 2) + '"/>'
    css = ""
    if lista:  # casas do último lance
        for s in (lista[-1].from_square, lista[-1].to_square):
            x, y = xy(s, L)
            o += f'<path class="{k}u" fill="{SOL}" fill-opacity=".75" d="M{x} {y}h{L}v{L}h-{L}z"/>'
        z = inicio + (len(lista) - 1) * passo
        css += f".{k}u{{animation:{k}u {total}s infinite}}@keyframes {k}u{{0%,{pc(z)}{{opacity:0}}{pc(z + .1)},100%{{opacity:1}}}}"
    for n, (p, cam) in sorted(mov.items(), key=lambda v: len(v[1][1])):
        fx, fy = xy(cam[-1][1], L)
        cls = ""
        if len(cam) > 1:
            q, ant = [], cam[0][1]
            for ini, s in cam[1:]:
                x0, y0 = xy(ant, L)
                x1, y1 = xy(s, L)
                q += [f"{pc(ini)}{{transform:translate({x0 - fx}px,{y0 - fy}px)}}", f"{pc(ini + .55)}{{transform:translate({x1 - fx}px,{y1 - fy}px)}}"]
                ant = s
            x0, y0 = xy(cam[0][1], L)
            css += f".{k}{n}{{animation:{k}{n} {total}s ease-in-out infinite}}@keyframes {k}{n}{{0%{{transform:translate({x0 - fx}px,{y0 - fy}px)}}{''.join(q)}}}"
            cls = f' class="{k}{n}"'
        some = ""
        if n in sumiu:
            css += f".{k}s{n}{{opacity:0;animation:{k}s{n} {total}s infinite}}@keyframes {k}s{n}{{0%,{pc(sumiu[n])}{{opacity:1}}{pc(sumiu[n] + .1)},100%{{opacity:0}}}}"
            some = f' class="{k}s{n}"'
        cor = f'fill="{PAPEL}" stroke="{TINTA}"' if p.color else f'fill="{TINTA}" stroke="#efe9fd"'
        o += f'<g{some}><g{cls}><g transform="translate({fx} {fy}) scale({L / 100})" {cor} stroke-width="4" stroke-linejoin="round" stroke-linecap="round">{PECAS[p.symbol().lower()]}</g></g></g>'
    return o, css, b


def abertura():
    b0 = antes_do_fim()
    for tema, c in TEMAS.items():
        o, css, fim = tabuleiro(b0, ["Qf2", "Rc8+", "Kh7"], 58, tema, "a", passo=1.5, pausa=9)
        assert fim.fen().split()[0] == "2R5/4bppk/1p1p4/5R1P/4PQ2/5P2/r4q1P/7K", fim.fen()
        corpo = (f'<path fill="{c["fundo"]}" d="M0 0h1280v560H0z"/><g transform="translate(768 48)">{o}</g>'
                 + t("Lucas", 178, 56, 188, c["texto"]) + t("Rikelmi", 178, 56, 342, c["texto"])
                 + t("Software que resolve operação.", 41, 60, 414, c["texto"], peso=700, larg=88)
                 + t("Aparecida de Goiânia, GO", 28, 60, 462, c["fraco"], peso=500, larg=100))
        svg(f"abertura-{tema}.svg", 1280, 560, corpo, "Lucas Rikelmi. Software que resolve operação. Ao lado, o fim de uma partida de xadrez.", css)


def respostas():
    b = antes_do_fim()
    for m in ("Qf2", "Rc8+", "Kh7"):
        b.push_san(m)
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
LINHAS = [  # de cima para baixo; (grupo, símbolo, nome)
    [("e", "docker", "Docker"), ("f", "tailwind", "Tailwind CSS"), ("b", "hibernate", "Hibernate")],
    [("d", "powerbi", "Power BI"), ("e", "playwright", "Playwright"), ("f", "angular", "Angular 22")],
    [("b", "node", "Node.js"), ("d", "duckdb", "DuckDB"), ("e", "azure", "Azure"), ("b", "csharp", "C#")],
    [("f", "js", "JavaScript"), ("b", "python", "Python"), ("e", "actions", "GitHub Actions")],
    [("e", "junit", "JUnit 5"), ("f", "react", "React 19"), ("f", "ts", "TypeScript")],
    [("b", "java", "Java 17"), ("b", "springboot", "Spring Boot 3"), ("d", "postgres", "PostgreSQL")],
]


def stack():
    js = (SITE / "js/stack/simbolos.js").read_text().split("let folha")[0]
    S = json.loads(subprocess.check_output(["node", "-e", js + ";process.stdout.write(JSON.stringify(S))"]))
    W, H, G, tam = 1280, 92, 6, 50
    alt, n, css, pecas = len(LINHAS) * H + 40, 0, "", ""
    total = 16
    for i in range(len(LINHAS) - 1, -1, -1):
        larg = [contorno(nome, tam, 800, 70)[1] + 64 + 48 for *_, nome in LINHAS[i]]
        folga = (W - 40 - G * (len(larg) - 1) - sum(larg)) / len(larg)
        assert folga > -8, (i, folga)
        x, posicoes = 20, []
        for l in larg:
            posicoes.append((x, l + folga))
            x += l + folga + G
        for (g, s, nome), (px, pl) in sorted(zip(LINHAS[i], posicoes), key=lambda v: v[1][0] * (-1) ** i):
            cor, ct = GRUPOS[g]
            y, ini = 20 + i * H, .3 + n * .3
            a, b = ini / total * 100, (ini + .5) / total * 100
            css += f".q{n}{{animation:q{n} {total}s cubic-bezier(.5,0,.9,.6) infinite}}@keyframes q{n}{{0%,{a:.1f}%{{transform:translateY(-{y + H}px)}}{b:.1f}%,97%{{transform:none;opacity:1}}100%{{transform:none;opacity:0}}}}"
            tx = px + (pl - larg[LINHAS[i].index((g, s, nome))]) / 2 + 24
            pecas += (f'<g class="q{n}"><rect x="{px:.0f}" y="{y}" width="{pl:.0f}" height="{H - G}" rx="7" fill="{cor}"/>'
                      f'<svg x="{tx:.0f}" y="{y + 19}" width="48" height="48" viewBox="{S[s][0]}" fill="{ct}" color="{ct}">{S[s][1]}</svg>'
                      + t(nome, tam, tx + 64, y + 61, ct, peso=800, larg=70) + "</g>")
            n += 1
    for tema, c in TEMAS.items():
        svg(f"stack-{tema}.svg", W, alt, f'<path fill="{c["fundo"]}" d="M0 0h{W}v{alt}H0z"/>{pecas}', "Stack de Lucas Rikelmi em peças que se encaixam", css)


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
        svg(f"github-{tema}.svg", 24, 24, f'<g fill="{c["texto"]}">{gh}</g>', "GitHub")
        svg(f"abrir-{tema}.svg", 24, 24, f'<g color="{c["texto"]}">' + tr.format("M7 17L17 7M8.500 7H17v8.500") + "</g>", "Abrir")


abertura()
respostas()
stack()
botoes()
