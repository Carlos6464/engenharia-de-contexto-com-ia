# ADR 0004: Decisão estruturada, conferida pelo código

- **Autor:** Carlos Adriano
- **Data:** 27/12/2026
- **Status:** Implementada (aprovada em 27/12/2026)
- **Bloco:** Decisão do atendimento

## Contexto

O contexto em camadas está pronto, mas nenhum comando o usa. Falta transformar a resposta
da IA em uma decisão que o sistema entenda: responder, recusar ou encaminhar.

Também falta tratar a resposta incoerente. A IA pode, por exemplo, citar a regra C1, de
fraude, e escolher `responder`. Um texto livre esconderia esse erro.

## Opções consideradas

| Opção | Vantagens | Desvantagens |
|---|---|---|
| Texto livre | Mais simples | O sistema não sabe qual ação foi escolhida; difícil de avaliar |
| Uma chamada para decidir e outra para escrever | Separa as duas tarefas | Dobra o custo e a espera; as duas podem divergir |
| Decisão com rascunho, crítica e reescrita | Pode corrigir erros | 2 ou 3 chamadas; dificulta saber de onde veio um erro |
| **Uma chamada estruturada, conferida pelo código** | Barata, fácil de avaliar e com erros visíveis | A mensagem ao cliente não passa por revisão |

## Decisão

Criar `src/utils/attend.py`, com a função `attend`, e o comando `atender`. Cada
atendimento faz uma única chamada à IA, salvo novas tentativas por falha temporária.

### Formato da decisão

O novo tipo `AttendanceDecision` tem quatro campos, nesta ordem:

| Campo | Conteúdo | Quem vê |
|---|---|---|
| `reason` | Motivo da decisão, em 1 frase | Só a equipe |
| `rule` | Código da regra principal, como `C1` | Só a equipe |
| `action` | `responder`, `recusar` ou `encaminhar` | Sistema |
| `message` | Mensagem formal ao cliente | Cliente |

O motivo vem primeiro porque o modelo gera os campos em ordem. Assim, ele analisa o caso
antes de escolher a ação.

### Conferência pelo código

Depois da resposta, o código confere, sem usar a IA:

1. se o código da regra existe em `docs/politicas.md`;
2. se a ação combina com o tipo da regra.

| Regra | Ação esperada |
|---|---|
| E (escopo) | `responder` |
| P (proibição) | `recusar` |
| C (caso crítico) | `encaminhar` |

As regras T, de conduta, valem para toda mensagem e não justificam uma ação.

Se a conferência falhar, a mensagem da IA **não é mostrada**. O comando avisa que não foi
possível atender com segurança e indica procurar um atendente. O mesmo vale se o modelo
se recusar a gerar a decisão.

### Outras decisões

- **Temperatura 0:** reduz a variação entre execuções. `generate_structured` passa a
  aceitar a temperatura como parâmetro opcional, sem mudar os comandos atuais.
- **Encaminhamento simulado:** o terminal mostra que o caso exige uma pessoa. Não há fila,
  protocolo nem gravação de dados, e a IA não deve prometer prazo de contato.
- **Pergunta vazia:** é recusada pelo código, sem chamar a IA.
- **Nova regra E6 nas políticas:** "Saudações, agradecimentos e dúvidas sobre o que o
  assistente atende". Hoje, um simples "bom dia" não se encaixa em nenhuma regra e seria
  recusado como fora do escopo.

### Uso

```bash
uv run python -m src.index atender "Não reconheço um Pix" --nome "Ana Souza" --cliente pf
uv run python -m src.index atender "O que é um CDB?" --nome "Ana Souza" --json
```

A saída normal mostra a ação e a mensagem ao cliente. Com `--json`, mostra também o motivo
e a regra, para estudo e avaliação.

### Fora deste bloco

- Os casos de teste com a IA real, que ficam na ADR 0005.
- Integração com um sistema real de atendentes.

## Consequências

**Melhora**

- Uma decisão incoerente é bloqueada antes de chegar ao cliente.
- A ação e a regra podem ser comparadas automaticamente na avaliação.

**Piora**

- Os códigos das políticas passam a ter significado no código: mudar as letras E, P ou C
  exige alterar a conferência.
- O cliente pode receber um aviso de falha em vez de uma resposta.

**Riscos que permanecem**

- A conferência só detecta incoerência. Se a IA classificar uma fraude como dúvida sobre
  Pix, com regra E2 e ação `responder`, o código aceita.
- O código não verifica se a mensagem é formal ou se contém uma recomendação.
- A ADR 0005 vai medir esses dois pontos.

## O que deve ser feito

- [x] Revisão desta ADR
- [x] Incluir a regra E6 em `docs/politicas.md`
- [x] Criar os tipos `Action` e `AttendanceDecision` em `src/types.py`
- [x] Aceitar temperatura em `generate_structured`
- [x] Criar `src/utils/attend.py`, com a conferência da decisão
- [x] Criar o comando `atender` em `src/index.py`
- [x] Criar os testes, com API simulada
- [x] Atualizar histórico, guia de estudo, índice, README e `AGENTS.md`

## Como verificar

Com `uv run pytest`, sem usar a API, os testes devem mostrar que:

- a decisão coerente é devolvida e a mensagem aparece no terminal;
- uma regra inexistente ou incompatível com a ação é bloqueada, sem mostrar a mensagem;
- a pergunta vazia não gera chamada à IA;
- a chamada usa o contexto em camadas e temperatura 0;
- o motivo e a regra só aparecem com `--json`.
