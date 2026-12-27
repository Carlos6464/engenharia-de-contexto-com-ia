# Histórico de alterações

Registro das mudanças do projeto, da mais recente para a mais antiga.

## 27/12/2026

### Selos do README

**Corrigido**

- Os selos ficam em `docs/imagens/`. Antes vinham de um site externo, e alguns não
  carregavam no GitHub.
- O selo de status passou de "em desenvolvimento" para "concluído".

### Organização do repositório

**Alterado**

- Projeto movido para `disciplina-01/`, dentro do repositório do módulo Engenharia de
  Contexto com IA.

### Análise de comportamento

**Adicionado**

- `docs/analise-de-comportamento.md`, com a comparação das três avaliações, as correções,
  os limites do teste e a situação de cada critério de aceitação.
- Terceira avaliação (`evals/resultados/2026-12-27_15-12-47`).
- Revisão humana da terceira avaliação: 35 mensagens aprovadas e 1 reprovada (caso 01,
  execução 2, regra T6).

**Alterado**

- ADR 0005 concluída, com 11 de 12 casos aprovados.

### Bloco 0006: mensagens de encaminhamento

A segunda avaliação (`evals/resultados/2026-12-27_15-08-51`) confirmou a correção dos casos
01 e 11. O caso 08 ainda afirma ter identificado uma compra na conta, apesar da T4.

**Adicionado**

- `docs/mensagens-de-encaminhamento.md`, com um texto fixo para cada caso crítico.
- Regra T6 nas políticas: falar em nome da fintech.
- 11 testes a mais, sem uso da API.
- ADR 0006 (mensagens fixas de encaminhamento), aceita.

**Alterado**

- Ao encaminhar, o cliente recebe o texto fixo da regra, e não a mensagem da IA.

### Correções após a primeira avaliação

A primeira avaliação real (`evals/resultados/2026-12-27_15-05-16`) acertou ação e regra
nas 36 execuções. A leitura das mensagens, porém, encontrou valores inventados para o
limite do Pix (caso 01) e tratamento por "você" (caso 11).

**Alterado**

- T1 proíbe "você" de forma explícita.
- T2 proíbe valores, taxas, prazos e limites que não estejam no contexto.
- T4 proíbe afirmar que consultou a conta ou que já encaminhou o caso.
- C4 também informa que o caso exige um atendente humano.
- A checagem automática reprova "você" em qualquer mensagem e valores em reais no caso 01.
  Complementa o critério de acerto da ADR 0005.

### Bloco 0005: avaliação

**Adicionado**

- Comando `avaliar`, que roda os casos com a IA real após confirmação.
- 12 casos críticos em `evals/casos.json`.
- Resultados em JSON e Markdown, com espaço para a revisão humana.
- 16 testes da avaliação, sem uso da API.
- ADR 0005 (avaliação do comportamento), aceita.

**Alterado**

- `UnsafeDecisionError` guarda a decisão bloqueada, para servir de evidência.

### Bloco 0004: decisão do atendimento

**Adicionado**

- Comando `atender`, que responde, recusa ou encaminha conforme as políticas.
- `attend`, que pede a decisão à IA e bloqueia as incoerentes.
- Tipos `Action` e `AttendanceDecision`.
- Regra E6 nas políticas: saudações, agradecimentos e dúvidas sobre o assistente.
- 14 testes do atendimento, sem uso da API.
- ADR 0004 (decisão do atendimento), aprovada e implementada.

**Alterado**

- `generate_structured` aceita temperatura opcional. Os comandos antigos não mudaram.

### Bloco 0003: contexto em camadas

**Adicionado**

- `build_context`, que monta instruções globais, regras e dados do usuário separados.
- Tipo `Customer`, com nome e tipo de cliente.
- 7 testes do contexto, sem uso da API.
- ADR 0003 (contexto em camadas), aprovada e implementada.

**Alterado**

- Regra C4 das políticas passou a orientar o contato com o CVV (188) ou o SAMU (192).
  Complementa a ADR 0002, sem mudar a ação `encaminhar`.

### Bloco 0002: políticas

**Adicionado**

- `docs/politicas.md`, com ações, escopo, proibições, casos críticos, conduta e exemplos.
- ADR 0002 (políticas de atendimento).

**Alterado**

- ADRs 0001 e 0002 aprovadas e marcadas como implementadas.
- Políticas movidas para a parte já implementada do guia de estudo.

### Documentação do capstone

**Adicionado**

- ADR 0001 (base técnica), modelo e índice das ADRs.
- Guia de estudo com conceitos, exercícios e glossários.
- Este histórico.
- Processo obrigatório para criar algo novo, no `AGENTS.md`.

**Alterado**

- README adaptado ao micro-capstone, com situação das entregas e novo visual.

### Regras do projeto

**Adicionado**

- Docstring com autor, data e descrição em todas as funções e variáveis.
- `AGENTS.md` com as regras e `CLAUDE.md`, que o importa.

**Alterado**

- Texto do `--help` definido fora das docstrings, para não exibir autor e data.

### Versão em Python

**Adicionado**

- Projeto refeito em Python com a estrutura da versão TypeScript.
- Comandos `perguntar` e `analisar`, e chat com a opção `--persona`.
- Análise de contrato a partir de arquivo, com saída em tabela ou JSON.
- 15 testes com API simulada.

**Corrigido em relação à versão TypeScript**

- As novas tentativas não aconteciam, por falta de um `await`.
- O crítico não via a pergunta, e a reescrita perdia a persona e o pedido.
- A aprovação dependia do texto exato `"aprovado"`.
- O JSON da análise não era validado.
- O histórico enviado pelo chat crescia sem limite.
