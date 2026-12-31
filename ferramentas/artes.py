#!/usr/bin/env python3
"""Gera os SVGs do README: abertura, portas do jogo e faixas da stack.

Uso: python3 ferramentas/artes.py <pasta do repo lucasrikelmi.dev>
Precisa de fonttools e brotli. O GitHub não carrega fonte externa em SVG, então todo texto vira contorno.
"""
import base64, json, pathlib, subprocess, sys
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

SITE = pathlib.Path(sys.argv[1]).resolve()
SAI = pathlib.Path(__file__).resolve().parent.parent / "imagens"
TINTA, PAPEL, LILAS, ROXO, SOL = "#1d1533", "#fdfcff", "#b7a0f2", "#6436cc", "#ffc02e"
_fontes = {}


def fonte(peso, larg):
    k = (peso, larg)
    if k not in _fontes:
        if peso == "mao":
            f = TTFont(SITE / "fontes/reenie-beanie.woff2")
        else:
            f = instantiateVariableFont(TTFont(SITE / "fontes/archivo.woff2"), {"wght": peso, "wdth": larg})
        _fontes[k] = (f, f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm)
    return _fontes[k]


def contorno(s, tam, peso=900, larg=62, x=0, y=0, a="i"):
    """Texto como caminho. Devolve (d, largura)."""
    _, gs, cmap, upm = fonte(peso, larg)
    e = tam / upm
    w = sum(gs[cmap[ord(c)]].width for c in s) * e
    x0 = x - (w / 2 if a == "m" else w if a == "f" else 0)
    p = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for c in s:
        g = gs[cmap[ord(c)]]
        g.draw(TransformPen(p, (e, 0, 0, -e, x0, y)))
        x0 += g.width * e
    return p.getCommands(), w


def t(s, tam, x, y, cor, **k):
    return f'<path fill="{cor}" d="{contorno(s, tam, x=x, y=y, **k)[0]}"/>'


def svg(nome, w, h, corpo, titulo):
    (SAI / nome).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
        f"<title>{titulo}</title>{corpo}</svg>\n")


def abertura():
    marca = (SITE / "imagens/marca.svg").read_text().split(">", 1)[1].rsplit("</svg>", 1)[0]
    def papel(n, x, y, w, h, r, i):
        b = base64.b64encode((SAI / f"{n}.webp").read_bytes()).decode()
        return (f'<g transform="translate({x} {y}) rotate({r})"><g class="p" style="animation-delay:{.15 + i * .16:.2f}s">'
                f'<image width="{w}" height="{h}" preserveAspectRatio="none" href="data:image/webp;base64,{b}"/></g></g>')
    estilo = ("<style>.p{animation:cai .9s cubic-bezier(.15,.8,.25,1) both}"
              "@keyframes cai{from{transform:translate(190px,-430px) rotate(24deg)}}"
              "@media(prefers-reduced-motion:reduce){.p{animation:none}}</style>")
    svg("abertura.svg", 1280, 440, estilo + f'<path fill="{ROXO}" d="M0 0h1280v440H0z"/>'
        + t("Eu tiro sistemas", 138, 52, 152, PAPEL) + t("do papel.", 138, 52, 280, PAPEL)
        + f'<path fill="#3d1f86" d="M61 346h70v70H61z"/><path fill="#130d22" d="M54 338h70v70H54z"/>'
        f'<g transform="translate(66 350) scale(.72)">{marca}</g>'
        + t("Lucas Rikelmi", 32, 146, 368, PAPEL, peso=800, larg=75)
        + t("desenvolvedor de software em Goiás", 24, 146, 400, PAPEL, peso=500, larg=100)
        + papel("brasil", 600, 214, 300, 476, -5, 0) + papel("benigno", 1066, 84, 300, 476, 7, 1)
        + papel("locadora", 846, 100, 306, 486, -3, 2),
        "Eu tiro sistemas do papel. Lucas Rikelmi, desenvolvedor de software em Goiás.")


# lado par da Avenida T-63, Setor Bueno, no CNEFE 2022 (consultado pelo candeia)
PORTAS = [980, 1100, 1196, 1202, 1210, 1218, 1222, 1230, 1296]
CASAS = [(LILAS, ROXO, "reto"), (SOL, ROXO, "duas"), ("#9fd3bb", "#1f6b52", "reto"), ("#ffb48a", "#a8500c", "uma"),
         (LILAS, "#1f6b52", "duas"), ("#a9cdf5", "#1a62c6", "reto"), (SOL, "#a8500c", "uma"), ("#9fd3bb", "#1a62c6", "duas"), ("#ffb48a", ROXO, "reto")]


def portas():
    L = f'stroke="{TINTA}" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"'
    for i, (n, (parede, porta, telha)) in enumerate(zip(PORTAS, CASAS), 1):
        telhado = {"reto": f'<path {L} fill="{porta}" d="M3 18h58v9H3z"/>',
                   "duas": f'<path {L} fill="{porta}" d="M2 27L32 5l30 22z"/>',
                   "uma": f'<path {L} fill="{porta}" d="M2 27V10l60 11v6z"/>'}[telha]
        svg(f"porta-{i}.svg", 68, 104,
            f'<path fill="{TINTA}" fill-opacity=".28" d="M11 33h54v69H11z"/><path {L} fill="{parede}" d="M6 27h52v70H6z"/>{telhado}'
            f'<path {L} fill="{porta}" d="M19 56h26v41H19z"/><circle cx="39" cy="78" r="2.2" fill="{PAPEL}"/>'
            f'<path {L} fill="{PAPEL}" d="M21 34h22v15H21z"/>' + t("?", 14, 32, 46.5, TINTA, larg=100, a="m"),
            f"Porta {i}, fechada")
        perto = n in (1196, 1202)
        fundo = SOL if perto else PAPEL
        frase = "quase!" if perto else "adiante" if n < 1200 else "passou"
        seta = "M16 76h34M40 67l10 9-10 9" if n < 1200 else "M52 76H18M28 67l-10 9 10 9"
        svg(f"numero-{n}.svg", 68, 96,
            f'<path fill="{TINTA}" fill-opacity=".28" d="M7 9h60v86H7z"/><path {L} fill="{fundo}" d="M2 3h61v86H2z"/>'
            + t(str(n), 31, 32.5, 33, TINTA, a="m") + t(frase, 14.5, 32.5, 54, ROXO if not perto else TINTA, peso=800, larg=85, a="m")
            + f'<path fill="none" stroke="{TINTA}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round" d="{seta}"/>',
            f"Número {n}: {frase}")


FAIXAS = [
    [("react", "React 19"), ("angular", "Angular 22"), ("ts", "TypeScript"), ("js", "JavaScript"), ("tailwind", "Tailwind CSS"), ("shadcn", "shadcn/ui"), ("vite", "Vite"), ("html", "HTML e CSS")],
    [("java", "Java 17"), ("springboot", "Spring Boot 3"), ("security", "Spring Security"), ("hibernate", "JPA e Hibernate"), ("csharp", "C#"), ("dotnet", ".NET 10"), ("node", "Node.js"), ("python", "Python")],
    [("postgres", "PostgreSQL 16"), ("sql", "SQL"), ("flyway", "Flyway"), ("duckdb", "DuckDB"), ("parquet", "Parquet"), ("powerbi", "Power BI"), ("pino", "Geocodificação"), ("leaflet", "Leaflet")],
    [("docker", "Docker"), ("azure", "Azure"), ("actions", "GitHub Actions"), ("cloudflare", "Cloudflare R2"), ("junit", "JUnit 5"), ("playwright", "Playwright"), ("vitest", "Vitest"), ("riscv", "RISC-V")],
]


def stack():
    fonte_js = (SITE / "js/stack/simbolos.js").read_text().split("let folha")[0]
    S = json.loads(subprocess.check_output(["node", "-e", fonte_js + ";process.stdout.write(JSON.stringify(S))"]))
    usados = {k for f in FAIXAS for k, _ in f}
    simbolos = "".join(f'<symbol id="{k}" viewBox="{S[k][0]}">{S[k][1]}</symbol>' for k in sorted(usados))
    H, tam = 100, 66
    grupos, larguras = "", []
    for i, f in enumerate(FAIXAS):
        x, g = 0, ""
        for k, nome in f:
            g += f'<use href="#{k}" x="{x:.0f}" y="24" width="52" height="52"/>'
            d, w = contorno(nome, tam, 800, 62, x=x + 68, y=73)
            g += f'<path d="{d}"/>'
            x += 68 + w + 58
        larguras.append(round(x))
        grupos += f'<g id="f{i}">{g}</g>'
    for tema, (b, tb, fx, tf) in {"claro": ("#e3f0ea", TINTA, "#1f6b52", PAPEL), "escuro": ("#1a132e", PAPEL, "#b79df5", TINTA)}.items():
        css = "".join(
            f".f{i}{{animation:v{i} {w / 34:.0f}s linear infinite{' reverse' if i % 2 else ''}}}@keyframes v{i}{{to{{transform:translateX(-{w}px)}}}}"
            for i, w in enumerate(larguras))
        corpo = f"<style>{css}@media(prefers-reduced-motion:reduce){{g{{animation:none!important}}}}</style><defs>{simbolos}{grupos}</defs>"
        for i, w in enumerate(larguras):
            fundo, cor = (fx, tf) if i % 2 == 0 else (b, tb)
            corpo += (f'<path fill="{fundo}" d="M0 {i * H}h1280v{H}H0z"/><g transform="translate(24 {i * H})"><g class="f{i}" fill="{cor}" color="{cor}">'
                      f'<use href="#f{i}"/><use href="#f{i}" x="{w}"/></g></g>')
        svg(f"stack-{tema}.svg", 1280, H * 4, corpo, "Stack de Lucas Rikelmi")


abertura()
portas()
stack()
