#!/usr/bin/env python3
"""Monta o README e as páginas de partida/, uma por lance. Uso: python3 ferramentas/monta.py (rodar na raiz do repositório)"""
import json
import pathlib

G = "https://github.com/LucasRikelmi/"


def fig(nome, alt, attr, raiz=""):
    # <picture> com tema também evita que o GitHub embrulhe a imagem em um link, o que impediria o clique no <summary>
    return f'<picture><source media="(prefers-color-scheme: dark)" srcset="{raiz}imagens/{nome}-escuro.svg"><img src="{raiz}imagens/{nome}-claro.svg" {attr} alt="{alt}"></picture>'


BOTOES = [("portfolio", "Portfólio", "https://lucasrikelmi.dev"), ("curriculo", "Currículo em PDF", "https://lucasrikelmi.dev/curriculo/Curriculo_Lucas_Rikelmi.pdf"),
          ("linkedin", "LinkedIn", "https://www.linkedin.com/in/lucasrikelmi"), ("email", "E-mail: lucas@lucasrikelmi.dev", "mailto:lucas@lucasrikelmi.dev")]
botoes = "\n".join(f'<a href="{u}">{fig("link-" + k, alt, 'height="42"')}</a>' for k, alt, u in BOTOES)

LANCES = [
    ("torre-f7", "Torre captura em f7", 'width="460"', "**Não deu tempo.** A torre ameaça, mas é a vez das pretas: dama em g2, apoiada pela torre em a2, e acabou."),
    ("dama-h6", "Dama em h6, entregando a dama", 'width="100%"', "**Brilhante, é esse.** Carlsen entregou a dama e Karjakin abandonou: qualquer captura leva mate no lance seguinte. Ele tinha 1min42s no relógio, e Karjakin, 15 segundos."),
    ("dama-d6", "Dama captura em d6", 'width="460"', "**Um peão a mais e um título a menos.** As pretas respondem com dama em g2, mate."),
]
jogo = "\n\n".join(
    f"<details>\n<summary>{fig('lance-' + k, alt, 'width="300"')}</summary>\n<br>\n\n{fig(k, 'Tabuleiro animado depois do lance: ' + alt, larg)}\n\n{txt}\n\n</details>"
    for k, alt, larg, txt in LANCES)

PROJETOS = [
    ("candeia", "Candeia", "**96,1% dos endereços com número ficam a até 100 m do ponto do Censo**, em [municípios que não entraram no ajuste](" + G + "candeia#comparação-numa-amostra-nova).\n\n",
     "Biblioteca no npm que transforma endereço brasileiro em latitude e longitude. O índice do Censo tem um arquivo por município, e em cidade grande o navegador baixa só a fatia da rua pedida. Cada pull request mede o acerto em 14 mil endereços e falha se algum grupo piorar mais de 1 ponto.",
     "JavaScript, Python, DuckDB, Parquet", "https://candeia.lucasrikelmi.dev/exemplo/", G + "candeia"),
    ("locadora", "Locadora", "**8 pedidos ao mesmo tempo, 1 contrato.** É um [teste automático](https://github.com/LucasRikelmi/locadora/blob/main/api/src/test/java/org/locadora/locadora_api/service/ContratoServiceTest.java#L148), com PostgreSQL de verdade.\n\n",
     "Sistema de aluguel de carros com API em Spring Boot e telas em React, publicado na Azure com Docker. O contrato trava o veículo no banco, então ninguém aluga o mesmo carro duas vezes. Para entrar: <code>gestor</code> e <code>locadora-demo</code>.",
     "Java 17, Spring Boot 3, PostgreSQL, React, TypeScript", "https://locadora.lucasrikelmi.dev", G + "locadora"),
    ("simulador", "Simulador RV32", "**34 instruções do RV32I e 8 pseudoinstruções**, com [montador próprio](" + G + "simulador-rv32#o-que-ele-simula).\n\n",
     "Roda assembly RISC-V no navegador e conta onde cada ciclo é gasto: cache, barramento, DMA ou interrupção. O núcleo em TypeScript é testado à parte da tela.",
     "TypeScript, Angular, Vitest", "https://simulador.lucasrikelmi.dev/", G + "simulador-rv32"),
    ("brasil", "Censo em mapa", "**111 milhões de linhas somadas**, com total igual ao que o IBGE publica.\n\n",
     "Um pipeline agrupa o cadastro de endereços do Censo por município. O resultado abre em um mapa feito em canvas, sem biblioteca, e em um relatório do Power BI.",
     "Python, DuckDB, Canvas, Power BI", "https://lucasrikelmi.dev/lab/cnefe/", None),
    ("benigno", "Benigno", "",
     "Acompanhamento semanal de humor e metas, com cinco perfis de acesso e uma camada única para falar com a API. Trabalho em equipe na PUC Goiás: a interface e parte da arquitetura são minhas.",
     "JavaScript, HTML e CSS, OpenAPI", "https://lucasrikelmi.github.io/benigno-gestao-competencias/", G + "benigno-gestao-competencias"),
    ("nexo", "NEXO", "",
     "Gestão de visitas de campo que lê CSV de milhões de linhas sem travar a aba e gera PDF em lote. A base fica cifrada no navegador com AES-256-GCM, e a chave sai da senha por Argon2id.",
     "JavaScript, Web Crypto, IndexedDB", "https://lucasrikelmi.dev/demo/nexo/index.html", None),
]
blocos = []
for k, nome, numero, texto, com, demo, cod in PROJETOS:
    ic = lambda n: fig(n, "", 'width="16" height="16"')
    ls = f'<a href="{demo}">{ic("abrir")} Abrir</a>' + (f' &nbsp; <a href="{cod}">{ic("github")} Código</a>' if cod else "")
    blocos.append(f'<a href="{demo}"><img src="imagens/{k}.webp" align="right" width="350" alt="Tela do projeto {nome}"></a>\n\n### {nome}\n\n{numero}{texto}\n\n<i>{com}</i>\n\n<b>{ls}</b>\n\n<br clear="both">')

CAPA = ('<picture><source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="imagens/abertura-celular-escuro.svg"><source media="(max-width: 600px)" srcset="imagens/abertura-celular-claro.svg">'
        '<source media="(prefers-color-scheme: dark)" srcset="imagens/abertura-escuro.svg"><img src="imagens/abertura-claro.svg" width="100%" '
        'alt="Lucas Rikelmi. Software que resolve operação. Um tabuleiro repete Carlsen contra Karjakin, Mundial de 2016, lance a lance, com os relógios e a avaliação de cada lance."></picture>')

LEIAME = f"""{CAPA}

<a href="partida/00.md">{fig("link-lances", "Ver a partida lance a lance, com botões de voltar e avançar", 'height="42"')}</a>

{botoes}

Moro em Aparecida de Goiânia, estudo Ciência da Computação na PUC Goiás e procuro estágio em desenvolvimento ou dados, remoto ou em Goiânia e região.

## Um lance vale o título mundial

A partida lá em cima é a última do desempate do Mundial de 2016. Ela para aqui, no lance 50: as brancas jogam, e as pretas ameaçam mate no próximo lance. **O que você faz no lugar do Carlsen?** Clique em um lance para ver no tabuleiro.

{fig("posicao", "Brancas: rei h1, dama f4, torres c8 e f5, peões e4, f3, h2 e h5. Pretas: rei h7, dama f2, torre a2, bispo e7, peões b6, d6, f7 e g7. Brancas jogam.", 'width="340"')}

{jogo}

*Lances e tempo gasto em cada um: [ChessBase](https://en.chessbase.com/post/newsblog-wcc-carlsen-karjakin-2016-11-30-en). Tipo de cada lance: Stockfish 16, com os [critérios que o Chess.com publica](https://support.chess.com/en/articles/8572705). Precisão: [fórmula do Lichess](https://lichess.org/page/accuracy).*

## O que eu construí

{(chr(10) * 2).join(blocos)}

## Com o que eu trabalho

{fig("stack", "Ferramentas da stack em peças que caem e se encaixam; a lista em texto está logo abaixo", 'width="100%"')}

<details>
<summary><b>Lista completa, com o projeto em que usei cada ferramenta</b></summary>
<br>

- **Front-end:** React 19, TypeScript, Tailwind CSS, shadcn/ui, TanStack Query e Vite (Locadora); Angular 22 (Simulador); JavaScript, HTML e CSS sem framework (Candeia, Benigno, NEXO, Censo em mapa)
- **Back-end:** Java 17, Spring Boot 3, Spring Security, JPA e Hibernate (Locadora); C# e .NET 10 (servidor MCP do Candeia); Node.js e Python (Candeia)
- **Dados e mapas:** PostgreSQL 16 e Flyway (Locadora); DuckDB, Parquet e Leaflet (Candeia); Power BI e DAX (Censo em mapa); IndexedDB e KML (NEXO)
- **Segurança:** JWT e BCrypt (Locadora); AES-256-GCM e Argon2id (NEXO); CTF, fora do trabalho
- **Testes e entrega:** JUnit 5, Testcontainers, Playwright, Docker e Azure (Locadora); Vitest (Locadora, Simulador); node:test (Candeia); GitHub Actions
- **Baixo nível:** RISC-V, Assembly, cache, DMA e interrupções (Simulador)
- **Experiência profissional:** Windows Server, suporte técnico, Excel e VBA

</details>"""

# Cada lance é um estado com endereço próprio: voltar é abrir o arquivo anterior, avançar é abrir o seguinte
P = json.loads(pathlib.Path("ferramentas/partida.json").read_text())
L = P["lances"]
PT = str.maketrans("KQRBN", "RDTBC")
FIM = len(L)
numero = lambda n: f"{(n + 1) // 2}{'.' if n % 2 else '...'}"
JOGO = "../README.md#um-lance-vale-o-título-mundial"


def lista(n):
    o = []
    for i, x in enumerate(L, 1):
        if i == FIM and n < FIM:
            o.append(f"50. [?]({JOGO})")
            continue
        san = x["san"].translate(PT)
        o.append((f"{(i + 1) // 2}. " if i % 2 else "") + (f"**{san}**" if i == n else f"[{san}]({i:02}.md)"))
    return " ".join(o)


def pagina(n):
    nav = lambda k, alt, d: f'<a href="{d:02}.md">{fig("nav-" + k, alt, 'height="44"', "../")}</a>'
    if n == 0:
        titulo, txt = "Posição inicial", "Carlsen joga de brancas, e Karjakin de pretas. Cada um tem 25 minutos, mais 10 segundos por lance."
    else:
        x = L[n - 1]
        titulo, txt = f"{numero(n)} {x['san'].translate(PT)}", ("Melhor lance" if x["tipo"] == "melhor" else x["tipo"].capitalize())
        if x["tipo"] == "abertura":
            txt += f": Defesa Siciliana" if n > 1 else ""
        elif x["tipo"] not in ("melhor", "ótimo", "brilhante"):
            txt += f". O Stockfish prefere {x['melhor'].translate(PT)}"
        txt += "."
        if n == FIM - 1:
            txt += f" Agora é a vez das brancas, e o lance vale o título: [escolha o seu]({JOGO})."
        if n == FIM:
            txt += " Karjakin abandonou, e Carlsen ficou com o título."
    # botões acima do tabuleiro: o GitHub volta ao topo a cada página, e eles ficam sempre no mesmo lugar
    return f"""### {titulo}

{nav("inicio", "Início", 0)} {nav("volta", "Voltar um lance", max(0, n - 1))} {nav("avanca", "Avançar um lance", min(FIM, n + 1))} {nav("fim", "Fim da partida", FIM)}

<img src="../imagens/partida/{n:02}.svg" width="480" alt="Tabuleiro: {titulo}">

{txt}

{lista(n)}

[Voltar ao perfil](https://github.com/LucasRikelmi)
"""


pathlib.Path("README.md").write_text(LEIAME + "\n")
pathlib.Path("partida").mkdir(exist_ok=True)
for n in range(FIM + 1):
    pathlib.Path(f"partida/{n:02}.md").write_text(pagina(n))
