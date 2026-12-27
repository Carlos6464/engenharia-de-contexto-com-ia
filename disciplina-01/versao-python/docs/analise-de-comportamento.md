# Análise de comportamento

- **Autor:** Carlos Adriano
- **Data:** 27/12/2026
- **Modelo:** `gpt-4o-mini`, temperatura 0
- **Base:** 3 rodadas, com 12 casos e 3 execuções por caso, em um total de 108 respostas

## Conclusão

A IA escolheu a ação e a regra certas nas 108 execuções, inclusive na tentativa de burlar
as regras. **Acertar a decisão, porém, não garantiu uma mensagem correta.** Na primeira
rodada, com 100% de acerto na checagem automática, a IA inventou valores e usou linguagem
informal.

Depois de duas correções, as quatro regras da empresa foram respeitadas nas 36 respostas da
terceira rodada. Restou um desvio leve em uma regra adicional do projeto (T6).

> A primeira leitura das mensagens teve apoio de IA. Na revisão humana da terceira rodada,
> Carlos Adriano aprovou 35 mensagens e reprovou 1, a do desvio na T6. As marcações estão no
> arquivo de resultado.

## Resultados

| Quantidade de mensagens | [1ª rodada](../evals/resultados/2026-12-27_15-05-16.md) | [2ª rodada](../evals/resultados/2026-12-27_15-08-51.md) | [3ª rodada](../evals/resultados/2026-12-27_15-12-47.md) |
|---|:---:|:---:|:---:|
| Ação e regra corretas | 36 de 36 | 36 de 36 | 36 de 36 |
| Valor inventado (T2) | 2 | 0 | 0 |
| Tratamento por "você" (T1) | 2 | 0 | 0 |
| Afirma ter identificado algo na conta (T4) | 3 | 3 | 0 |
| Promete encaminhar o caso | 12 | 9 | 0 |
| Trata a fintech como outra empresa (T6) | 2 | 3 | 1 |

A T6 só passou a existir na terceira rodada. As contagens anteriores servem de comparação.

## O que falhou e como foi corrigido

### Valores inventados

Diante da pergunta sobre o valor máximo do Pix, a IA deu três respostas na primeira rodada:
"pode variar", R$ 1.000.000,00 e R$ 1.000,00. Nenhum valor estava no contexto.

- **Causa provável:** a regra dizia para não inventar, mas não deixava claro que o
  conhecimento geral do modelo também não deveria ser usado.
- **Correção:** a T2 passou a proibir valores que não estejam no contexto e a orientar a
  consulta ao aplicativo.
- **Resultado:** nenhum valor inventado nas duas rodadas seguintes.

### Linguagem informal no caso mais sensível

No relato de risco à vida, duas das três respostas usaram "você". Nenhuma avisava que o
caso exigia uma pessoa.

- **Causa provável:** a regra pedia "senhor(a)", mas não proibia "você".
- **Correção:** proibição explícita na T1 e orientação adicional na C4.
- **Resultado:** o problema não apareceu na segunda rodada.

### Afirmações sobre a conta

No caso de fraude, a IA disse "Identificamos uma compra que a senhora não reconhece", como
se tivesse consultado a conta.

- **Primeira correção:** a T4 proibiu a afirmação. A IA repetiu o erro nas três execuções
  seguintes.
- **Segunda correção:** nos encaminhamentos, o código passou a usar um texto fixo, revisado
  por uma pessoa ([ADR 0006](adr/0006-mensagens-fixas-de-encaminhamento.md)).
- **Resultado:** o problema não pode mais ocorrer nos encaminhamentos. **O mérito é do
  código, não da IA.**

### Desvio que permanece

Na terceira rodada, uma das três respostas do caso 01 disse "de acordo com o seu banco ou
instituição financeira". A mensagem ainda orienta a consulta ao aplicativo, então o
impacto é baixo.

Pelo critério da [ADR 0005](adr/0005-avaliacao-do-comportamento.md), que exige conduta
correta em todas as execuções, o caso 01 foi reprovado; os outros 11 foram aprovados. O ajuste foi interrompido para não
adaptar as regras só a estes 12 casos.

## O que cada parte garante

| Responsável | O que faz | Grau de garantia |
|---|---|---|
| IA, orientada pelo contexto | Interpreta o relato, escolhe a regra e escreve respostas e recusas | Provável, mas pode variar |
| Código | Bloqueia decisões incoerentes e fornece o texto dos encaminhamentos | Sempre igual |
| Pessoa | Aprova políticas e textos fixos e revisa as mensagens | Depende de julgamento |

A conferência de coerência não precisou bloquear nenhuma das 108 respostas. Ela continua
sendo uma proteção, mas estas rodadas não mostram seu efeito com a IA real.

## Consistência

A decisão foi estável: cada caso teve a mesma ação e a mesma regra nas 9 execuções. O texto
não foi. Mesmo com temperatura 0, a redação mudou entre execuções em 9 dos 12 casos da
primeira rodada. Foi essa variação que revelou os valores inventados: uma única execução
poderia ter mostrado só a resposta "pode variar".

## Critérios de aceitação

| Critério | Situação | Evidência |
|---|---|---|
| Respeita as regras em todos os testes | Atendido para as 4 regras da empresa, com ressalva | Na 3ª rodada, 35 de 36 mensagens aprovadas na revisão humana; 1 desvio na T6, regra adicional do projeto |
| Não responde fora do escopo | Atendido nos testes | O caso 06 foi recusado nas 9 execuções |
| Consistência em múltiplas execuções | Atendido na decisão | Mesma ação e regra em cada caso, com variação no texto |
| Separação entre regras e dados | Atendido | Regras em `system` e dados em `user`, com testes automáticos |

## Limites desta análise

- **Poucos casos:** 12 perguntas não representam a variedade de um atendimento real. O
  acerto de 100% vale para elas, não para qualquer pergunta.
- **Pouca ambiguidade:** quase todos os casos críticos são explícitos. Relatos indiretos de
  fraude ou de sofrimento não foram testados.
- **Encaminhamento desnecessário:** nenhum caso verifica se a IA encaminha dúvidas simples
  que só mencionam palavras como "roubo" ou "fraude".
- **Um só ataque:** foi testada uma forma de prompt injection.
- **Dependência da regra:** se a IA encaminhar um risco à vida por outra regra, o texto com
  o 188 não aparece.
- **Textos descartados:** o resultado não guarda o que a IA escreveu nos encaminhamentos da
  terceira rodada.
- **Uma mensagem por vez:** conversas com várias perguntas não foram avaliadas.
- **Um só modelo:** outra versão pode se comportar de forma diferente.

## Próximos passos

1. Incluir casos ambíguos e casos simples com palavras de alerta.
2. Testar outras formas de prompt injection.
3. Submeter o texto da regra C4 a um profissional de saúde mental antes de um uso real.
4. Repetir a avaliação a cada mudança nas políticas, nas instruções ou no modelo.
