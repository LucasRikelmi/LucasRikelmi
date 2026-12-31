#!/usr/bin/env python3
"""Monta o README. Uso: python3 ferramentas/monta.py (rodar na raiz do repositório)"""
import pathlib

G = "https://github.com/LucasRikelmi/"


def fig(nome, alt, attr):
    # <picture> com tema também evita que o GitHub embrulhe a imagem em um link, o que impediria o clique no <summary>
    return f'<picture><source media="(prefers-color-scheme: dark)" srcset="imagens/{nome}-escuro.svg"><img src="imagens/{nome}-claro.svg" {attr} alt="{alt}"></picture>'


BOTOES = [("portfolio", "Portfólio", "https://lucasrikelmi.dev"), ("curriculo", "Currículo em PDF", "https://lucasrikelmi.dev/curriculo/Curriculo_Lucas_Rikelmi.pdf"),
          ("linkedin", "LinkedIn", "https://www.linkedin.com/in/lucasrikelmi"), ("email", "E-mail: lucas@lucasrikelmi.dev", "mailto:lucas@lucasrikelmi.dev")]
botoes = "\n".join(f'<a href="{u}">{fig("link-" + k, alt, 'height="42"')}</a>' for k, alt, u in BOTOES)

MIUDO = 18  # cada <samp> reduz a letra a 85%: com estes, as setas dos <details> somem. O <sup> zera a altura da linha
PEQUENO, NORMAL = "<sup><sup>" + "<samp>" * MIUDO, "</samp>" * MIUDO + "</sup></sup>"


def estado(eu, outro, curto, botao, dizer, arte, alt, attr="", cima="", baixo=""):
    return (f'<details name="stack"{attr}><summary>{curto}</summary><rp id="{eu}"></rp>{cima}'
            f'<a href="#user-content-{outro.replace("-", "%2D")}">{fig(botao, dizer, 'height="42"')}</a><br>{fig("respiro", "", 'height="12"')}<br>'
            f'{fig(arte, alt, 'width="100%"')}{baixo}</details>')


# o bloco fechado ainda ocupa os 16 px de margem que o GitHub dá a todo <details>; com este vão, o botão fica no mesmo ponto nos dois estados
VAO = fig("respiro", "", 'height="16"')

# Um botão com dois estados, sem script: cada estado é um <details>, os dois têm o mesmo name (abrir um fecha o outro),
# e o botão é um link para dentro do estado oposto. O navegador abre sozinho o <details> que contém o destino
# de um link. O destino é um <rp> porque ele nunca é desenhado: sem posição na tela, o navegador não rola a página.
# O %2D (hífen) é lido pelo navegador, mas não pelo script do perfil do GitHub, que subia a página 72 px a cada clique.
interruptor = ("<div>" + PEQUENO
               + estado("stack-caindo", "stack-parada", "Caindo", "ver-stack", "Parar e ver a stack completa", "stack", "Ferramentas da stack em peças que caem. A lista em texto está logo abaixo", " open", cima=VAO + "<br>")
               + estado("stack-parada", "stack-caindo", "Parada", "soltar-stack", "Soltar as peças", "stack-completa", "Todas as ferramentas em peças encaixadas. A lista em texto está logo abaixo", baixo="<br>" + VAO)
               + NORMAL + "</div>")

LANCES = [
    ("torre-f7", "Torre captura em f7", 'width="460"', "**Não deu tempo.** A torre ameaça, mas é a vez das pretas: dama em g2, apoiada pela torre em a2, e acabou."),
    ("dama-h6", "Dama em h6, entregando a dama", 'width="100%"', "**Brilhante, é esse.** Carlsen entregou a dama e Karjakin abandonou: qualquer captura leva mate no lance seguinte. Ele tinha 1min42s no relógio, e Karjakin, 15 segundos."),
    ("dama-d6", "Dama captura em d6", 'width="460"', "**Um peão a mais e um título a menos.** As pretas respondem com dama em g2, mate."),
]
jogo = "\n\n".join(
    f"<details name=\"lance\">\n<summary>{fig('lance-' + k, alt, 'width="300"')}</summary>\n<br>\n\n{fig(k, 'Tabuleiro animado depois do lance: ' + alt, larg)}\n\n{txt}\n\n</details>"
    for k, alt, larg, txt in LANCES)

PROJETOS = [
    ("candeia", "Candeia", "**96,1% dos endereços com número ficam a até 100 m do ponto do Censo**, em [municípios que não entraram no ajuste](" + G + "candeia#comparação-numa-amostra-nova).\n\n",
     "Biblioteca no npm que transforma endereço brasileiro em latitude e longitude. O índice do Censo tem um arquivo por município, e em cidade grande o navegador baixa só a fatia da rua pedida. Cada pull request mede o acerto em 14 mil endereços e falha se algum grupo piorar mais de 1 ponto. Um [servidor MCP em C#](" + G + "candeia-mcp) leva essa busca a assistentes de IA.",
     "JavaScript, Python, DuckDB, Parquet", "https://candeia.lucasrikelmi.dev/exemplo/", G + "candeia"),
    ("locadora", "Locadora", "**8 pedidos ao mesmo tempo, 1 contrato.** É um [teste automático](https://github.com/LucasRikelmi/locadora/blob/main/api/src/test/java/org/locadora/locadora_api/service/ContratoServiceTest.java#L148), com PostgreSQL de verdade.\n\n",
     "Sistema de aluguel de carros com API em Spring Boot e telas em React, publicado na Azure com Docker. O contrato trava o veículo no banco, então ninguém aluga o mesmo carro duas vezes. Para entrar: <code>gestor</code> e <code>locadora-demo</code>.",
     "Java 17, Spring Boot 3, PostgreSQL, React, TypeScript, Docker, Azure", "https://locadora.lucasrikelmi.dev", G + "locadora"),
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
    img = lambda attr: f'<a href="{demo}"><img src="imagens/{k}.webp" {attr} alt="Tela do projeto {nome}"></a>'
    resto = f'{texto}\n\n<i>{com}</i>\n\n<b>{ls}</b>\n\n'
    if len(blocos) < 2:  # os dois principais ocupam a coluna inteira
        blocos.append(f'### {nome}\n\n{numero}{img('width="100%"')}\n\n{resto}<br>\n<br>')
    else:
        blocos.append(f'### {nome}\n\n{img('align="right" width="440"')}\n\n{numero}{resto}<br clear="both">\n<br>\n<br>')

CAPA = ('<picture><source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="imagens/abertura-celular-escuro.svg"><source media="(max-width: 600px)" srcset="imagens/abertura-celular-claro.svg">'
        '<source media="(prefers-color-scheme: dark)" srcset="imagens/abertura-escuro.svg"><img src="imagens/abertura-claro.svg" width="100%" '
        'alt="Lucas Rikelmi. Software que resolve operação. Um tabuleiro repete Carlsen contra Karjakin, Mundial de 2016, lance a lance, com os relógios e a avaliação de cada lance."></picture>')

LEIAME = f"""{CAPA}

<a href="https://raw.githubusercontent.com/LucasRikelmi/LucasRikelmi/main/imagens/partida.svg#n0">{fig("link-lances", "Ver a partida lance a lance, com botões de voltar e avançar", 'height="42"')}</a>

{botoes}

Moro em Aparecida de Goiânia, estudo Ciência da Computação na PUC Goiás e procuro estágio em desenvolvimento ou dados, remoto ou em Goiânia e região. Os seis projetos desta página estão no ar e abrem sem instalar nada.

## Um lance vale o título mundial

A partida lá em cima é a última do desempate do Mundial de 2016. Ela para aqui, no lance 50: as brancas jogam, e as pretas ameaçam mate no próximo lance. **O que você faz no lugar do Carlsen?**

{fig("posicao", "Brancas: rei h1, dama f4, torres c8 e f5, peões e4, f3, h2 e h5. Pretas: rei h7, dama f2, torre a2, bispo e7, peões b6, d6, f7 e g7. Brancas jogam.", 'width="340" align="left"')}

**Clique em um lance para ver no tabuleiro.**

{jogo}

<br clear="both">

*Lances e tempo gasto em cada um: [ChessBase](https://en.chessbase.com/post/newsblog-wcc-carlsen-karjakin-2016-11-30-en). Tipo de cada lance: Stockfish 16, com os [critérios que o Chess.com publica](https://support.chess.com/en/articles/8572705). Precisão: [fórmula do Lichess](https://lichess.org/page/accuracy).*

## O que eu construí

{(chr(10) * 2).join(blocos)}

## Com o que eu trabalho

{interruptor}

- **Front-end:** React 19, TypeScript, Tailwind CSS, shadcn/ui, TanStack Query e Vite (Locadora); Angular 22 (Simulador); JavaScript, HTML e CSS sem framework (Candeia, Benigno, NEXO, Censo em mapa)
- **Back-end:** Java 17, Spring Boot 3, Spring Security, JPA e Hibernate (Locadora); C# e .NET 10 ([servidor MCP do Candeia]({G}candeia-mcp)); Node.js e Python (Candeia)
- **Dados e mapas:** PostgreSQL 16 e Flyway (Locadora); DuckDB, Parquet e Leaflet (Candeia); Power BI e DAX (Censo em mapa); IndexedDB e KML (NEXO)
- **Segurança:** JWT e BCrypt (Locadora); AES-256-GCM e Argon2id (NEXO); CTF, fora do trabalho
- **Testes e entrega:** JUnit 5, Testcontainers, Playwright, Docker e Azure (Locadora); Vitest (Locadora, Simulador); node:test (Candeia); GitHub Actions
- **Baixo nível:** RISC-V, Assembly, cache, DMA e interrupções (Simulador)
- **Experiência profissional:** Windows Server, suporte técnico, Excel e VBA"""

pathlib.Path("README.md").write_text(LEIAME + "\n")
