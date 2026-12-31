<a href="https://lucasrikelmi.dev"><img src="imagens/abertura.svg" width="100%" alt="Eu tiro sistemas do papel. Lucas Rikelmi, desenvolvedor de software em Goiás."></a>

Sou de Aparecida de Goiânia, estudo Ciência da Computação na PUC Goiás e faço software, do banco de dados à tela. Procuro estágio em desenvolvimento de software e dados, remoto ou em Goiânia e região.

**[Portfólio](https://lucasrikelmi.dev)** · **[Currículo em PDF](https://lucasrikelmi.dev/curriculo/Curriculo_Lucas_Rikelmi.pdf)** · **[LinkedIn](https://www.linkedin.com/in/lucasrikelmi)** · **[lucas@lucasrikelmi.dev](mailto:lucas@lucasrikelmi.dev)**

## Cadê o 1200 da T-63?

Você tem uma carta para a Avenida T-63, 1200, em Goiânia. Os números sobem da esquerda para a direita. **Clique em uma porta para bater** e ache o lugar com o mínimo de batidas.

<table><tr>
<td valign="top"><details><summary><picture><source media="(prefers-color-scheme: dark)" srcset="imagens/porta-1.svg"><img src="imagens/porta-1.svg" width="60" alt="Bater na porta 1"></picture></summary><picture><source media="(prefers-color-scheme: dark)" srcset="imagens/numero-980.svg"><img src="imagens/numero-980.svg" width="60" alt="Número 980: o 1200 fica mais adiante"></picture></details></td>
<td valign="top"><details><summary><picture><source media="(prefers-color-scheme: dark)" srcset="imagens/porta-2.svg"><img src="imagens/porta-2.svg" width="60" alt="Bater na porta 2"></picture></summary><picture><source media="(prefers-color-scheme: dark)" srcset="imagens/numero-1100.svg"><img src="imagens/numero-1100.svg" width="60" alt="Número 1100: o 1200 fica mais adiante"></picture></details></td>
<td valign="top"><details><summary><picture><source media="(prefers-color-scheme: dark)" srcset="imagens/porta-3.svg"><img src="imagens/porta-3.svg" width="60" alt="Bater na porta 3"></picture></summary><picture><source media="(prefers-color-scheme: dark)" srcset="imagens/numero-1196.svg"><img src="imagens/numero-1196.svg" width="60" alt="Número 1196: quase, fica entre o 1196 e o 1202"></picture></details></td>
<td valign="top"><details><summary><picture><source media="(prefers-color-scheme: dark)" srcset="imagens/porta-4.svg"><img src="imagens/porta-4.svg" width="60" alt="Bater na porta 4"></picture></summary><picture><source media="(prefers-color-scheme: dark)" srcset="imagens/numero-1202.svg"><img src="imagens/numero-1202.svg" width="60" alt="Número 1202: quase, fica entre o 1196 e o 1202"></picture></details></td>
<td valign="top"><details><summary><picture><source media="(prefers-color-scheme: dark)" srcset="imagens/porta-5.svg"><img src="imagens/porta-5.svg" width="60" alt="Bater na porta 5"></picture></summary><picture><source media="(prefers-color-scheme: dark)" srcset="imagens/numero-1210.svg"><img src="imagens/numero-1210.svg" width="60" alt="Número 1210: já passou do 1200"></picture></details></td>
<td valign="top"><details><summary><picture><source media="(prefers-color-scheme: dark)" srcset="imagens/porta-6.svg"><img src="imagens/porta-6.svg" width="60" alt="Bater na porta 6"></picture></summary><picture><source media="(prefers-color-scheme: dark)" srcset="imagens/numero-1218.svg"><img src="imagens/numero-1218.svg" width="60" alt="Número 1218: já passou do 1200"></picture></details></td>
<td valign="top"><details><summary><picture><source media="(prefers-color-scheme: dark)" srcset="imagens/porta-7.svg"><img src="imagens/porta-7.svg" width="60" alt="Bater na porta 7"></picture></summary><picture><source media="(prefers-color-scheme: dark)" srcset="imagens/numero-1222.svg"><img src="imagens/numero-1222.svg" width="60" alt="Número 1222: já passou do 1200"></picture></details></td>
<td valign="top"><details><summary><picture><source media="(prefers-color-scheme: dark)" srcset="imagens/porta-8.svg"><img src="imagens/porta-8.svg" width="60" alt="Bater na porta 8"></picture></summary><picture><source media="(prefers-color-scheme: dark)" srcset="imagens/numero-1230.svg"><img src="imagens/numero-1230.svg" width="60" alt="Número 1230: já passou do 1200"></picture></details></td>
<td valign="top"><details><summary><picture><source media="(prefers-color-scheme: dark)" srcset="imagens/porta-9.svg"><img src="imagens/porta-9.svg" width="60" alt="Bater na porta 9"></picture></summary><picture><source media="(prefers-color-scheme: dark)" srcset="imagens/numero-1296.svg"><img src="imagens/numero-1296.svg" width="60" alt="Número 1296: já passou do 1200"></picture></details></td>
</tr></table>

<details>
<summary><b>Desisto, ou já achei: ver a resposta</b></summary>
<br>
<picture><source media="(prefers-color-scheme: dark)" srcset="imagens/resposta.webp"><img src="imagens/resposta.webp" width="100%" alt="Mapa da Avenida T-63 com um alfinete entre os números 1196 e 1202"></picture>

**O 1200 não existe no cadastro do Censo de 2022.** Ele cairia entre o 1196 e o 1202, e é ali que o [Candeia](https://github.com/LucasRikelmi/candeia) põe o alfinete, avisando que a posição é estimada.

Começando pela porta do meio, três batidas resolvem, porque cada uma descarta metade da rua. É uma busca binária. As portas são reais: nove números do lado par da avenida, no Setor Bueno.

</details>

## Projetos

<a href="https://candeia.lucasrikelmi.dev/exemplo/"><img src="imagens/candeia.webp" align="left" width="130" hspace="12" alt="Candeia: um endereço anotado à mão"></a>

### Candeia

Acha endereço brasileiro no mapa sem API paga, sem chave e sem mandar o dado para fora. A busca roda no navegador, sobre o cadastro do Censo de 2022, e a biblioteca está no npm.

<i>JavaScript, Python, DuckDB, Parquet</i><br>
<b><a href="https://candeia.lucasrikelmi.dev/exemplo/">Testar um endereço</a> · <a href="https://github.com/LucasRikelmi/candeia">Código</a> · <a href="https://dados.lucasrikelmi.dev">Dados abertos</a></b>

<br clear="both">

<a href="https://locadora.lucasrikelmi.dev"><img src="imagens/locadora.webp" align="left" width="130" hspace="12" alt="Locadora: um contrato de locação"></a>

### Locadora

Oito atendentes alugam o mesmo carro no mesmo instante, e só um contrato fecha. Cuida da frota, da devolução e do caixa. Está no ar com dados fictícios: entre como <code>gestor</code>, senha <code>locadora-demo</code>.

<i>Java 17, Spring Boot 3, PostgreSQL, React, TypeScript, Docker, Azure</i><br>
<b><a href="https://locadora.lucasrikelmi.dev">Abrir o sistema</a> · <a href="https://github.com/LucasRikelmi/locadora">Código</a></b>

<br clear="both">

<a href="https://simulador.lucasrikelmi.dev/"><img src="imagens/simulador.webp" align="left" width="130" hspace="12" alt="Simulador RV32: um pente de memória"></a>

### Simulador RV32

Um computador RISC-V por dentro, ciclo a ciclo: cache, barramento, DMA e interrupções. Copiar 64 palavras leva 2.760 ciclos pela CPU e 242 pelo DMA.

<i>TypeScript, Angular, Vitest</i><br>
<b><a href="https://simulador.lucasrikelmi.dev/">Abrir o simulador</a> · <a href="https://github.com/LucasRikelmi/simulador-rv32">Código</a></b>

<br clear="both">

<a href="https://lucasrikelmi.dev/lab/cnefe/"><img src="imagens/brasil.webp" align="left" width="130" hspace="12" alt="Brasil em pontos: o mapa do Brasil em 5.570 pontos"></a>

### Brasil em pontos

Os 111 milhões de registros do Censo de 2022 somados por município, em um mapa que mostra onde havia obra e onde a porta não tem número.

<i>Python, DuckDB, Canvas, Power BI</i><br>
<b><a href="https://lucasrikelmi.dev/lab/cnefe/">Abrir o mapa</a></b>

<br clear="both">

<a href="https://lucasrikelmi.github.io/benigno-gestao-competencias/"><img src="imagens/benigno.webp" align="left" width="130" hspace="12" alt="Benigno: um check-in semanal"></a>

### Benigno

A equipe dá uma nota por semana, e humor baixo com meta atrasada vira aviso para o gestor. Projeto acadêmico em equipe: fiz o front-end e parte da arquitetura.

<i>JavaScript, HTML e CSS, OpenAPI</i><br>
<b><a href="https://lucasrikelmi.github.io/benigno-gestao-competencias/">Abrir a demonstração</a> · <a href="https://github.com/LucasRikelmi/benigno-gestao-competencias">Código</a></b>

<br clear="both">

<a href="https://lucasrikelmi.dev/demo/nexo/index.html"><img src="imagens/nexo.webp" align="left" width="130" hspace="12" alt="NEXO: uma carta de confirmação de visita"></a>

### NEXO

Organiza equipes que visitam empresas: importa a base e gera cartas, recibos e termos em PDF. Tudo fica cifrado no computador de quem usa.

<i>JavaScript, Web Crypto, IndexedDB</i><br>
<b><a href="https://lucasrikelmi.dev/demo/nexo/index.html">Abrir a demonstração</a></b>

<br clear="both">

## Stack

<picture><source media="(prefers-color-scheme: dark)" srcset="imagens/stack-escuro.svg"><img src="imagens/stack-claro.svg" width="100%" alt="Faixas com as ferramentas da stack; a lista completa em texto está logo abaixo"></picture>

<details>
<summary><b>Ver a lista, com o projeto em que usei cada uma</b></summary>
<br>

- **Front-end:** React 19, TypeScript, Tailwind CSS, shadcn/ui, TanStack Query e Vite (Locadora); Angular 22 (Simulador); JavaScript, HTML e CSS sem framework (Candeia, Benigno, NEXO, Brasil em pontos)
- **Back-end:** Java 17, Spring Boot 3, Spring Security, JPA e Hibernate (Locadora); C# e .NET 10 (servidor MCP do Candeia); Node.js e Python (Candeia)
- **Dados e mapas:** PostgreSQL 16 e Flyway (Locadora); DuckDB, Parquet e Leaflet (Candeia); Power BI e DAX (Brasil em pontos); IndexedDB e KML (NEXO)
- **Segurança:** JWT e BCrypt (Locadora); AES-256-GCM e Argon2id (NEXO); CTF, fora do trabalho
- **Testes e entrega:** JUnit 5, Testcontainers, Playwright, Docker e Azure (Locadora); Vitest (Locadora, Simulador); node:test (Candeia); GitHub Actions
- **Baixo nível:** RISC-V, Assembly, cache, DMA e interrupções (Simulador)
- **Experiência profissional:** Windows Server, suporte técnico, Excel e VBA

</details>
