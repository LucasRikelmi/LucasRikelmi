<picture><source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="imagens/abertura-celular-escuro.svg"><source media="(max-width: 600px)" srcset="imagens/abertura-celular-claro.svg"><source media="(prefers-color-scheme: dark)" srcset="imagens/abertura-escuro.svg"><img src="imagens/abertura-claro.svg" width="100%" alt="Lucas Rikelmi. Software que resolve operação. Um tabuleiro repete Carlsen contra Karjakin, Mundial de 2016, lance a lance, com os relógios e a avaliação de cada lance."></picture>

<a href="https://raw.githubusercontent.com/LucasRikelmi/LucasRikelmi/main/imagens/partida.svg#n0"><picture><source media="(prefers-color-scheme: dark)" srcset="imagens/link-lances-escuro.svg"><img src="imagens/link-lances-claro.svg" height="42" alt="Ver a partida lance a lance, com botões de voltar e avançar"></picture></a>

<a href="https://lucasrikelmi.dev"><picture><source media="(prefers-color-scheme: dark)" srcset="imagens/link-portfolio-escuro.svg"><img src="imagens/link-portfolio-claro.svg" height="42" alt="Portfólio"></picture></a>
<a href="https://lucasrikelmi.dev/curriculo/Curriculo_Lucas_Rikelmi.pdf"><picture><source media="(prefers-color-scheme: dark)" srcset="imagens/link-curriculo-escuro.svg"><img src="imagens/link-curriculo-claro.svg" height="42" alt="Currículo em PDF"></picture></a>
<a href="https://www.linkedin.com/in/lucasrikelmi"><picture><source media="(prefers-color-scheme: dark)" srcset="imagens/link-linkedin-escuro.svg"><img src="imagens/link-linkedin-claro.svg" height="42" alt="LinkedIn"></picture></a>
<a href="mailto:lucas@lucasrikelmi.dev"><picture><source media="(prefers-color-scheme: dark)" srcset="imagens/link-email-escuro.svg"><img src="imagens/link-email-claro.svg" height="42" alt="E-mail: lucas@lucasrikelmi.dev"></picture></a>

Moro em Aparecida de Goiânia, estudo Ciência da Computação na PUC Goiás e procuro estágio em desenvolvimento ou dados, remoto ou em Goiânia e região. Os seis projetos desta página estão no ar e abrem sem instalar nada.

## Um lance vale o título mundial

A partida lá em cima é a última do desempate do Mundial de 2016. Ela para aqui, no lance 50: as brancas jogam, e as pretas ameaçam mate no próximo lance. **O que você faz no lugar do Carlsen?**

<picture><source media="(prefers-color-scheme: dark)" srcset="imagens/posicao-escuro.svg"><img src="imagens/posicao-claro.svg" width="340" align="left" alt="Brancas: rei h1, dama f4, torres c8 e f5, peões e4, f3, h2 e h5. Pretas: rei h7, dama f2, torre a2, bispo e7, peões b6, d6, f7 e g7. Brancas jogam."></picture>

**Clique em um lance para ver no tabuleiro.**

<details name="lance">
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="imagens/lance-torre-f7-escuro.svg"><img src="imagens/lance-torre-f7-claro.svg" width="300" alt="Torre captura em f7"></picture></summary>
<br>

<picture><source media="(prefers-color-scheme: dark)" srcset="imagens/torre-f7-escuro.svg"><img src="imagens/torre-f7-claro.svg" width="460" alt="Tabuleiro animado depois do lance: Torre captura em f7"></picture>

**Não deu tempo.** A torre ameaça, mas é a vez das pretas: dama em g2, apoiada pela torre em a2, e acabou.

</details>

<details name="lance">
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="imagens/lance-dama-h6-escuro.svg"><img src="imagens/lance-dama-h6-claro.svg" width="300" alt="Dama em h6, entregando a dama"></picture></summary>
<br>

<picture><source media="(prefers-color-scheme: dark)" srcset="imagens/dama-h6-escuro.svg"><img src="imagens/dama-h6-claro.svg" width="100%" alt="Tabuleiro animado depois do lance: Dama em h6, entregando a dama"></picture>

**Brilhante, é esse.** Carlsen entregou a dama e Karjakin abandonou: qualquer captura leva mate no lance seguinte. Ele tinha 1min42s no relógio, e Karjakin, 15 segundos.

</details>

<details name="lance">
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="imagens/lance-dama-d6-escuro.svg"><img src="imagens/lance-dama-d6-claro.svg" width="300" alt="Dama captura em d6"></picture></summary>
<br>

<picture><source media="(prefers-color-scheme: dark)" srcset="imagens/dama-d6-escuro.svg"><img src="imagens/dama-d6-claro.svg" width="460" alt="Tabuleiro animado depois do lance: Dama captura em d6"></picture>

**Um peão a mais e um título a menos.** As pretas respondem com dama em g2, mate.

</details>

<br clear="both">

*Lances e tempo gasto em cada um: [ChessBase](https://en.chessbase.com/post/newsblog-wcc-carlsen-karjakin-2016-11-30-en). Tipo de cada lance: Stockfish 16, com os [critérios que o Chess.com publica](https://support.chess.com/en/articles/8572705). Precisão: [fórmula do Lichess](https://lichess.org/page/accuracy).*

## O que eu construí

### Candeia

**96,1% dos endereços com número ficam a até 100 m do ponto do Censo**, em [municípios que não entraram no ajuste](https://github.com/LucasRikelmi/candeia#comparação-numa-amostra-nova).

<a href="https://candeia.lucasrikelmi.dev/exemplo/"><img src="imagens/candeia.webp" width="100%" alt="Tela do projeto Candeia"></a>

Biblioteca no npm que transforma endereço brasileiro em latitude e longitude. O índice do Censo tem um arquivo por município, e em cidade grande o navegador baixa só a fatia da rua pedida. Cada pull request mede o acerto em 14 mil endereços e falha se algum grupo piorar mais de 1 ponto. Um [servidor MCP em C#](https://github.com/LucasRikelmi/candeia-mcp) leva essa busca a assistentes de IA.

<i>JavaScript, Python, DuckDB, Parquet</i>

<b><a href="https://candeia.lucasrikelmi.dev/exemplo/"><picture><source media="(prefers-color-scheme: dark)" srcset="imagens/abrir-escuro.svg"><img src="imagens/abrir-claro.svg" width="16" height="16" alt=""></picture> Abrir</a> &nbsp; <a href="https://github.com/LucasRikelmi/candeia"><picture><source media="(prefers-color-scheme: dark)" srcset="imagens/github-escuro.svg"><img src="imagens/github-claro.svg" width="16" height="16" alt=""></picture> Código</a></b>

<br>
<br>

### Locadora

**8 pedidos ao mesmo tempo, 1 contrato.** É um [teste automático](https://github.com/LucasRikelmi/locadora/blob/main/api/src/test/java/org/locadora/locadora_api/service/ContratoServiceTest.java#L148), com PostgreSQL de verdade.

<a href="https://locadora.lucasrikelmi.dev"><img src="imagens/locadora.webp" width="100%" alt="Tela do projeto Locadora"></a>

Sistema de aluguel de carros com API em Spring Boot e telas em React, publicado na Azure com Docker. O contrato trava o veículo no banco, então ninguém aluga o mesmo carro duas vezes. Para entrar: <code>gestor</code> e <code>locadora-demo</code>.

<i>Java 17, Spring Boot 3, PostgreSQL, React, TypeScript, Docker, Azure</i>

<b><a href="https://locadora.lucasrikelmi.dev"><picture><source media="(prefers-color-scheme: dark)" srcset="imagens/abrir-escuro.svg"><img src="imagens/abrir-claro.svg" width="16" height="16" alt=""></picture> Abrir</a> &nbsp; <a href="https://github.com/LucasRikelmi/locadora"><picture><source media="(prefers-color-scheme: dark)" srcset="imagens/github-escuro.svg"><img src="imagens/github-claro.svg" width="16" height="16" alt=""></picture> Código</a></b>

<br>
<br>

### Simulador RV32

<a href="https://simulador.lucasrikelmi.dev/"><img src="imagens/simulador.webp" align="right" width="440" alt="Tela do projeto Simulador RV32"></a>

**34 instruções do RV32I e 8 pseudoinstruções**, com [montador próprio](https://github.com/LucasRikelmi/simulador-rv32#o-que-ele-simula).

Roda assembly RISC-V no navegador e conta onde cada ciclo é gasto: cache, barramento, DMA ou interrupção. O núcleo em TypeScript é testado à parte da tela.

<i>TypeScript, Angular, Vitest</i>

<b><a href="https://simulador.lucasrikelmi.dev/"><picture><source media="(prefers-color-scheme: dark)" srcset="imagens/abrir-escuro.svg"><img src="imagens/abrir-claro.svg" width="16" height="16" alt=""></picture> Abrir</a> &nbsp; <a href="https://github.com/LucasRikelmi/simulador-rv32"><picture><source media="(prefers-color-scheme: dark)" srcset="imagens/github-escuro.svg"><img src="imagens/github-claro.svg" width="16" height="16" alt=""></picture> Código</a></b>

<br clear="both">
<br>
<br>

### Censo em mapa

<a href="https://lucasrikelmi.dev/lab/cnefe/"><img src="imagens/brasil.webp" align="right" width="440" alt="Tela do projeto Censo em mapa"></a>

**111 milhões de linhas somadas**, com total igual ao que o IBGE publica.

Um pipeline agrupa o cadastro de endereços do Censo por município. O resultado abre em um mapa feito em canvas, sem biblioteca, e em um relatório do Power BI.

<i>Python, DuckDB, Canvas, Power BI</i>

<b><a href="https://lucasrikelmi.dev/lab/cnefe/"><picture><source media="(prefers-color-scheme: dark)" srcset="imagens/abrir-escuro.svg"><img src="imagens/abrir-claro.svg" width="16" height="16" alt=""></picture> Abrir</a></b>

<br clear="both">
<br>
<br>

### Benigno

<a href="https://lucasrikelmi.github.io/benigno-gestao-competencias/"><img src="imagens/benigno.webp" align="right" width="440" alt="Tela do projeto Benigno"></a>

Acompanhamento semanal de humor e metas, com cinco perfis de acesso e uma camada única para falar com a API. Trabalho em equipe na PUC Goiás: a interface e parte da arquitetura são minhas.

<i>JavaScript, HTML e CSS, OpenAPI</i>

<b><a href="https://lucasrikelmi.github.io/benigno-gestao-competencias/"><picture><source media="(prefers-color-scheme: dark)" srcset="imagens/abrir-escuro.svg"><img src="imagens/abrir-claro.svg" width="16" height="16" alt=""></picture> Abrir</a> &nbsp; <a href="https://github.com/LucasRikelmi/benigno-gestao-competencias"><picture><source media="(prefers-color-scheme: dark)" srcset="imagens/github-escuro.svg"><img src="imagens/github-claro.svg" width="16" height="16" alt=""></picture> Código</a></b>

<br clear="both">
<br>
<br>

### NEXO

<a href="https://lucasrikelmi.dev/demo/nexo/index.html"><img src="imagens/nexo.webp" align="right" width="440" alt="Tela do projeto NEXO"></a>

Gestão de visitas de campo que lê CSV de milhões de linhas sem travar a aba e gera PDF em lote. A base fica cifrada no navegador com AES-256-GCM, e a chave sai da senha por Argon2id.

<i>JavaScript, Web Crypto, IndexedDB</i>

<b><a href="https://lucasrikelmi.dev/demo/nexo/index.html"><picture><source media="(prefers-color-scheme: dark)" srcset="imagens/abrir-escuro.svg"><img src="imagens/abrir-claro.svg" width="16" height="16" alt=""></picture> Abrir</a></b>

<br clear="both">
<br>
<br>

## Com o que eu trabalho

<div><sup><sup><samp><samp><samp><samp><samp><samp><samp><samp><samp><samp><samp><samp><samp><samp><samp><samp><samp><samp><samp><samp><samp><samp><samp><samp><samp><samp><details name="stack" open><summary>Ferramentas da stack em peças que caem. A lista em texto está logo abaixo</summary><a id="stack-caindo"></a><br><picture><source media="(prefers-color-scheme: dark)" srcset="imagens/respiro-escuro.svg"><img src="imagens/respiro-claro.svg" height="40" alt=""></picture><br><a href="#user-content-stack-parada"><picture><source media="(prefers-color-scheme: dark)" srcset="imagens/ver-stack-escuro.svg"><img src="imagens/ver-stack-claro.svg" height="42" alt="Parar e ver a stack completa"></picture></a><br><picture><source media="(prefers-color-scheme: dark)" srcset="imagens/respiro-escuro.svg"><img src="imagens/respiro-claro.svg" height="12" alt=""></picture><br><picture><source media="(prefers-color-scheme: dark)" srcset="imagens/stack-escuro.svg"><img src="imagens/stack-claro.svg" width="100%" alt="Ferramentas da stack em peças que caem. A lista em texto está logo abaixo"></picture></details><details name="stack"><summary>Todas as ferramentas em peças encaixadas. A lista em texto está logo abaixo</summary><a id="stack-parada"></a><br><picture><source media="(prefers-color-scheme: dark)" srcset="imagens/respiro-escuro.svg"><img src="imagens/respiro-claro.svg" height="40" alt=""></picture><br><a href="#user-content-stack-caindo"><picture><source media="(prefers-color-scheme: dark)" srcset="imagens/soltar-stack-escuro.svg"><img src="imagens/soltar-stack-claro.svg" height="42" alt="Soltar as peças"></picture></a><br><picture><source media="(prefers-color-scheme: dark)" srcset="imagens/respiro-escuro.svg"><img src="imagens/respiro-claro.svg" height="12" alt=""></picture><br><picture><source media="(prefers-color-scheme: dark)" srcset="imagens/stack-completa-escuro.svg"><img src="imagens/stack-completa-claro.svg" width="100%" alt="Todas as ferramentas em peças encaixadas. A lista em texto está logo abaixo"></picture></details></samp></samp></samp></samp></samp></samp></samp></samp></samp></samp></samp></samp></samp></samp></samp></samp></samp></samp></samp></samp></samp></samp></samp></samp></samp></samp></sup></sup></div>

- **Front-end:** React 19, TypeScript, Tailwind CSS, shadcn/ui, TanStack Query e Vite (Locadora); Angular 22 (Simulador); JavaScript, HTML e CSS sem framework (Candeia, Benigno, NEXO, Censo em mapa)
- **Back-end:** Java 17, Spring Boot 3, Spring Security, JPA e Hibernate (Locadora); C# e .NET 10 ([servidor MCP do Candeia](https://github.com/LucasRikelmi/candeia-mcp)); Node.js e Python (Candeia)
- **Dados e mapas:** PostgreSQL 16 e Flyway (Locadora); DuckDB, Parquet e Leaflet (Candeia); Power BI e DAX (Censo em mapa); IndexedDB e KML (NEXO)
- **Segurança:** JWT e BCrypt (Locadora); AES-256-GCM e Argon2id (NEXO); CTF, fora do trabalho
- **Testes e entrega:** JUnit 5, Testcontainers, Playwright, Docker e Azure (Locadora); Vitest (Locadora, Simulador); node:test (Candeia); GitHub Actions
- **Baixo nível:** RISC-V, Assembly, cache, DMA e interrupções (Simulador)
- **Experiência profissional:** Windows Server, suporte técnico, Excel e VBA
