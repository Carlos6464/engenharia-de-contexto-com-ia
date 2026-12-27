# Decisões de arquitetura (ADRs)

Cada ADR registra uma decisão importante e o trabalho do bloco correspondente. Um bloco
só começa depois que o anterior termina.

| ADR | Bloco | Decisão | Status |
|---|---|---|---|
| [0001](0001-base-tecnica.md) | Base técnica | SDK da OpenAI com Pydantic, sem framework de agentes | 🟢 Implementada |
| [0002](0002-politicas-de-atendimento.md) | Políticas | O que a IA responde, recusa ou encaminha, em um documento único | 🟢 Implementada |
| [0003](0003-contexto-em-camadas.md) | Contexto em camadas | Separar instruções globais, regras e dados do usuário | 🟢 Implementada |
| [0004](0004-decisao-do-atendimento.md) | Decisão do atendimento | Resposta estruturada, conferida pelo código, e comando `atender` | 🟢 Implementada |
| [0005](0005-avaliacao-do-comportamento.md) | Avaliação | 12 casos críticos repetidos, com revisão humana das mensagens | 🟢 Implementada |
| [0006](0006-mensagens-fixas-de-encaminhamento.md) | Mensagens de encaminhamento | Texto fixo, escolhido pelo código, nos casos críticos | 🟢 Implementada |

Para criar uma ADR, copie o [modelo](0000-modelo.md).
