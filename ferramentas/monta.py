#!/usr/bin/env python3
"""Preenche o jogo e os projetos no README. Uso: python3 ferramentas/monta.py < ferramentas/README.modelo.md > README.md"""
import sys

PORTAS = [980, 1100, 1196, 1202, 1210, 1218, 1222, 1230, 1296]


def fig(arq, larg, alt):
    # <picture> com tema evita que o GitHub embrulhe a imagem em um link, o que impediria o clique no <summary>
    return f'<picture><source media="(prefers-color-scheme: dark)" srcset="imagens/{arq}"><img src="imagens/{arq}" width="{larg}" alt="{alt}"></picture>'


celulas = []
for i, n in enumerate(PORTAS, 1):
    dica = "quase, fica entre o 1196 e o 1202" if n in (1196, 1202) else "o 1200 fica mais adiante" if n < 1200 else "já passou do 1200"
    celulas.append(f'<td valign="top"><details><summary>{fig(f"porta-{i}.svg", 60, f"Bater na porta {i}")}</summary>{fig(f"numero-{n}.svg", 60, f"Número {n}: {dica}")}</details></td>')
jogo = "<table><tr>\n" + "\n".join(celulas) + "\n</tr></table>"

R = "https://github.com/LucasRikelmi/"
PROJETOS = [
    ("candeia", "Candeia", "um endereço anotado à mão", "Acha endereço brasileiro no mapa sem API paga, sem chave e sem mandar o dado para fora. A busca roda no navegador, sobre o cadastro do Censo de 2022, e a biblioteca está no npm.",
     "JavaScript, Python, DuckDB, Parquet", [("Testar um endereço", "https://candeia.lucasrikelmi.dev/exemplo/"), ("Código", R + "candeia"), ("Dados abertos", "https://dados.lucasrikelmi.dev")]),
    ("locadora", "Locadora", "um contrato de locação", "Oito atendentes alugam o mesmo carro no mesmo instante, e só um contrato fecha. Cuida da frota, da devolução e do caixa. Está no ar com dados fictícios: entre como <code>gestor</code>, senha <code>locadora-demo</code>.",
     "Java 17, Spring Boot 3, PostgreSQL, React, TypeScript, Docker, Azure", [("Abrir o sistema", "https://locadora.lucasrikelmi.dev"), ("Código", R + "locadora")]),
    ("simulador", "Simulador RV32", "um pente de memória", "Um computador RISC-V por dentro, ciclo a ciclo: cache, barramento, DMA e interrupções. Copiar 64 palavras leva 2.760 ciclos pela CPU e 242 pelo DMA.",
     "TypeScript, Angular, Vitest", [("Abrir o simulador", "https://simulador.lucasrikelmi.dev/"), ("Código", R + "simulador-rv32")]),
    ("brasil", "Brasil em pontos", "o mapa do Brasil em 5.570 pontos", "Os 111 milhões de registros do Censo de 2022 somados por município, em um mapa que mostra onde havia obra e onde a porta não tem número.",
     "Python, DuckDB, Canvas, Power BI", [("Abrir o mapa", "https://lucasrikelmi.dev/lab/cnefe/")]),
    ("benigno", "Benigno", "um check-in semanal", "A equipe dá uma nota por semana, e humor baixo com meta atrasada vira aviso para o gestor. Projeto acadêmico em equipe: fiz o front-end e parte da arquitetura.",
     "JavaScript, HTML e CSS, OpenAPI", [("Abrir a demonstração", "https://lucasrikelmi.github.io/benigno-gestao-competencias/"), ("Código", R + "benigno-gestao-competencias")]),
    ("nexo", "NEXO", "uma carta de confirmação de visita", "Organiza equipes que visitam empresas: importa a base e gera cartas, recibos e termos em PDF. Tudo fica cifrado no computador de quem usa.",
     "JavaScript, Web Crypto, IndexedDB", [("Abrir a demonstração", "https://lucasrikelmi.dev/demo/nexo/index.html")]),
]
blocos = []
for arq, nome, alt, texto, com, links in PROJETOS:
    ls = " · ".join(f'<a href="{u}">{r}</a>' for r, u in links)
    blocos.append(f'<a href="{links[0][1]}"><img src="imagens/{arq}.webp" align="left" width="130" hspace="12" alt="{nome}: {alt}"></a>\n\n### {nome}\n\n{texto}\n\n<i>{com}</i><br>\n<b>{ls}</b>\n\n<br clear="both">')
sys.stdout.write(sys.stdin.read().replace("@@JOGO@@", jogo).replace("@@PROJETOS@@", "\n\n".join(blocos)))
