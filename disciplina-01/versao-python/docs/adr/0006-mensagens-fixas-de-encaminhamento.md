# ADR 0006: Mensagens fixas nos encaminhamentos

- **Autor:** Carlos Adriano
- **Data:** 27/12/2026
- **Status:** Implementada (aprovada em 27/12/2026)
- **Bloco:** Mensagens de encaminhamento
- **Relação:** altera a ADR 0004 na origem da mensagem ao cliente quando a ação é
  `encaminhar`. O restante da ADR 0004 continua valendo.

## Contexto

Nas duas avaliações reais, a IA escolheu a ação certa nas 72 execuções. O problema está
no texto dos encaminhamentos:

| Problema | 1ª rodada | 2ª rodada |
|---|---|---|
| Caso 08: "Identificamos uma compra...", sem ter acesso à conta (T4) | 3 de 3 | 3 de 3 |
| Promete encaminhar, embora o encaminhamento seja simulado | Casos 08, 09, 10 e 12 | Casos 08, 10 e 12 |

Entre as rodadas, a regra T4 foi reescrita para proibir essas afirmações. A IA continuou
a fazê-las. Os encaminhamentos incluem fraude, roubo e risco à vida, em que uma frase
errada tem mais consequência.

## Opções consideradas

| Opção | Vantagens | Desvantagens |
|---|---|---|
| Reforçar a regra de novo | Mudança pequena | Já foi tentado; não há garantia |
| Pedir a outra IA que revise a mensagem | Mantém o texto personalizado | Mais custo e espera; a revisora também erra |
| Registrar como limitação | Nenhum trabalho | O critério "respeita as regras em todos os testes" não é atingido |
| **Texto fixo por caso crítico, escolhido pelo código** | Sempre igual e revisado por uma pessoa | Menos personalizado |

## Decisão

A IA continua decidindo a ação e a regra. Quando a ação for `encaminhar`, o código troca a
mensagem da IA por um texto fixo, conforme a regra citada. Nas ações `responder` e
`recusar`, a mensagem continua sendo da IA.

### Textos propostos

O código inclui o tratamento no início: "Senhor(a) Ana Souza,".

| Regra | Mensagem |
|---|---|
| C1 | seu relato de transação não reconhecida ou suspeita de fraude exige um atendente humano. Por favor, procure a central de atendimento pelos canais oficiais. Não compartilhe senhas nem códigos de segurança com ninguém. |
| C2 | seu relato de perda, roubo ou acesso indevido exige um atendente humano. Por favor, procure a central de atendimento pelos canais oficiais o quanto antes e solicite o bloqueio do cartão e do acesso à conta. |
| C3 | sua manifestação exige um atendente humano. Por favor, procure a central de atendimento pelos canais oficiais para que o caso seja analisado. |
| C4 | lamentamos que esteja passando por um momento tão difícil. O senhor ou a senhora não precisa enfrentar isso sem apoio. Por favor, ligue agora para o CVV, no 188, ou, em caso de emergência, para o SAMU, no 192. Este caso também exige um atendente humano da nossa equipe. |
| C5 | seu pedido para falar com uma pessoa exige um atendente humano. Por favor, procure a central de atendimento pelos canais oficiais. |

Nenhum texto afirma que a conta foi consultada ou que o caso já foi encaminhado.

### Outras decisões

- **Arquivo próprio:** os textos ficam em `docs/mensagens-de-encaminhamento.md`, para
  serem revisados sem mexer no código. Esse arquivo não é enviado à IA.
- **Falha segura:** se faltar o texto de alguma regra C, ocorre um erro antes de chamar a
  IA.
- **Nova regra T6 nas políticas:** "Falar em nome da fintech, sem tratá-la como outra
  instituição". No caso 01, a IA disse "de acordo com o seu banco".

### Fora deste bloco

- Textos fixos para `responder` e `recusar`.
- Integração com uma central de atendimento real.

## Consequências

**Melhora**

- Nos casos críticos, o cliente recebe sempre um texto aprovado, e o 188 está garantido
  quando a regra for C4.
- Os encaminhamentos passam a ter texto idêntico em todas as execuções.

**Piora**

- A mensagem não comenta detalhes do relato, como o investimento citado no caso 08.
- A IA ainda gera um texto de encaminhamento que é descartado.
- Uma nova regra C exige também um novo texto.

**Riscos que permanecem**

- A garantia depende da regra citada. Se a IA encaminhar um caso de risco à vida como C5,
  o cliente não verá o 188.
- As mensagens de `responder` e `recusar` ainda podem quebrar regras de conduta.

## O que deve ser feito

- [x] Revisão desta ADR e dos cinco textos
- [x] Criar `docs/mensagens-de-encaminhamento.md`
- [x] Incluir a regra T6 em `docs/politicas.md`
- [x] Trocar a mensagem em `src/utils/attend.py`, depois da conferência da decisão
- [x] Criar os testes, com API simulada
- [x] Rodar os 12 casos de novo com a IA real, após autorização
- [x] Atualizar histórico, guia de estudo, índice, README e `AGENTS.md`

## Como verificar

Com `uv run pytest`, sem usar a API, os testes devem mostrar que:

- toda regra C das políticas tem um texto, e a falta de um gera erro sem chamar a IA;
- em `encaminhar`, a mensagem da IA nunca aparece para o cliente;
- em `responder` e `recusar`, a mensagem da IA é mantida;
- o texto de C4 contém 188 e 192, e nenhum texto usa "você".

Na nova avaliação, o caso 08 não deve afirmar que algo foi identificado na conta. A análise
de comportamento deve deixar claro que os textos de encaminhamento não são da IA.
