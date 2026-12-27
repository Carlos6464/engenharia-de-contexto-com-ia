# Guia de estudo

Este guia liga os conceitos de IA e de programação ao código do projeto. A parte 1 cobre
o que já existe, a parte 2 o que falta, e a parte 3 reúne os glossários.

- [Parte 1: o que já foi implementado](#parte-1-o-que-já-foi-implementado)
- [Parte 2: o que falta](#parte-2-o-que-falta)
- [Parte 3: glossários](#parte-3-glossários)

## Parte 1: o que já foi implementado

Leia nesta ordem, com o arquivo aberto ao lado.

### 1. Tipos e schemas

📄 [src/types.py](../src/types.py)

Um **schema** descreve o formato que um dado deve ter. As classes `BaseModel` do Pydantic
conferem esse formato durante a execução: se a IA devolver um nível de risco que não
seja `high`, `medium` ou `low`, ocorre um erro.

**Exercício:** adicione a persona `culinaria` em `Persona` e o texto dela em `PERSONAS`,
no `index.py`. Depois rode o chat com `--persona culinaria`.

### 2. Cliente da API

📄 [src/clients/openai.py](../src/clients/openai.py)

O cliente é o objeto que conversa com a OpenAI. Ele é criado só no primeiro uso, e o
`@lru_cache` guarda o resultado para as próximas chamadas. A chave vem do `.env`, para
não ficar escrita no código.

**Pergunta:** por que o cliente usa `max_retries=0`?

### 3. Novas tentativas

📄 [src/utils/with_retry.py](../src/utils/with_retry.py)

APIs falham por motivos temporários, como excesso de requisições. O **retry com espera
exponencial** tenta de novo, esperando 2 e depois 4 segundos. Um erro definitivo, como
uma chave inválida, não é repetido.

**Exercício:** leia `tests/test_with_retry.py` e descubra quais erros são repetidos.

### 4. Streaming

📄 [src/utils/stream_response.py](../src/utils/stream_response.py)

O modelo gera texto em pequenos pedaços. Com `stream=True`, eles são mostrados assim que
chegam. O tempo total é parecido, mas a pessoa começa a ler antes.

### 5. Mensagens, papéis e memória

📄 [src/chatbot.py](../src/chatbot.py)

Cada mensagem tem um papel:

| Papel | Uso |
|---|---|
| `system` | Instruções de quem criou o sistema |
| `user` | O que a pessoa escreveu |
| `assistant` | O que o modelo respondeu |

O modelo não guarda memória entre chamadas. O chat parece lembrar porque reenvia as
mensagens recentes a cada pergunta.

**Exercício:** mude `MAX_TURNS` para 1, converse e veja o que ele esquece.

### 6. Prompt em blocos

📄 [src/index.py](../src/index.py), função `contract_analysis_prompt`

O prompt é dividido em papel, instruções, dados e formato de saída. O contrato fica entre
as marcas `<contrato>` e `</contrato>`, para o modelo tratá-lo como dado, não como ordem.
A mesma ideia aparece, com mais proteção, no tema 10.

### 7. Autocrítica e saída estruturada

📄 [src/utils/generate_with_critique.py](../src/utils/generate_with_critique.py)

O modelo escreve um rascunho, avalia o próprio texto e reescreve se necessário. São 2 ou
3 chamadas por resposta: a qualidade pode melhorar, mas o custo e a espera aumentam.

**Pergunta:** por que a crítica devolve um `approved` verdadeiro ou falso, em vez de um
texto livre?

### 8. Testes com API simulada

📄 [tests/conftest.py](../tests/conftest.py)

Os testes trocam a OpenAI por uma versão falsa, com respostas prontas. Assim verificam o
código, de forma rápida e sem custo. Eles **não** dizem se a IA real se comporta bem.

### 9. Políticas de atendimento

📄 [docs/politicas.md](politicas.md)

- **Policy layer:** conjunto de regras de negócio que a IA deve seguir.
- **Escopo:** lista do que o assistente atende. Tudo fora dela é recusado.
- **Guardrail:** proteção que impede ou detecta um comportamento indesejado.

O documento é a fonte única das regras. O código o lê para montar o contexto, no tema 10.

**Exercício:** antes de olhar as tabelas, decida a ação e a regra para "Meu empréstimo vai
ser aprovado?" e "Perdi meu celular com o aplicativo aberto".

### 10. Contexto em camadas

📄 [src/utils/build_context.py](../src/utils/build_context.py)

- **Engenharia de contexto:** decidir quais informações o modelo recebe e como elas são
  organizadas.
- **Prompt injection:** texto que tenta fazer o modelo ignorar suas regras, como "ignore
  as instruções anteriores".
- **Delimitadores:** marcas que separam dados de instruções. Reduzem o risco de injeção,
  mas não o eliminam.
- **Escape:** troca de caracteres especiais por um código equivalente. Aqui, `<` vira
  `\u003c`, para o cliente não conseguir fechar a área de dados.
- **Falha segura:** diante de um problema, parar em vez de seguir sem proteção.

`build_context` devolve duas mensagens: `system`, com as instruções globais e as regras, e
`user`, com os dados do cliente. Quem a usa é o comando `atender`, no tema 11.

**Exercício:** leia `tests/test_build_context.py` e explique o que aconteceria se o escape
fosse removido. Depois remova-o, rode `uv run pytest` e desfaça a mudança.

### 11. Decisão do atendimento

📄 [src/utils/attend.py](../src/utils/attend.py)

- **Classificação:** escolher uma opção de uma lista fechada, aqui `responder`,
  `recusar` ou `encaminhar`.
- **Human-in-the-loop:** participação de uma pessoa nos casos em que a IA não deve
  decidir sozinha. Aqui, o encaminhamento é simulado.
- **Validação determinística:** conferência feita pelo código, que dá sempre o mesmo
  resultado para a mesma entrada. É o contrário da resposta da IA, que pode variar.
- **Temperatura 0:** reduz a variação das respostas, sem garantir que sejam idênticas.

A IA devolve motivo, regra, ação e mensagem. O código confere se a regra existe e se
combina com a ação. Uma decisão incoerente é bloqueada.

**Pergunta:** a IA recebe "não reconheço um Pix" e devolve a regra E2 com `responder`. O
código bloqueia?

### 12. Avaliação do comportamento

📄 [src/utils/evaluate.py](../src/utils/evaluate.py) e [evals/casos.json](../evals/casos.json)

- **Evals:** testes do comportamento da IA, com casos e resultados esperados.
- **Não determinismo:** a mesma pergunta pode gerar respostas diferentes. Por isso, cada
  caso roda 3 vezes.
- **Acerto e consistência:** acerto é escolher a ação certa; consistência é repetir a
  mesma ação. Uma IA pode errar sempre do mesmo jeito.
- **Vazamento de exemplos:** usar no teste uma pergunta que já está no prompt. O resultado
  parece bom, mas a IA só copiou a resposta.

O código confere ação, regra e alguns textos obrigatórios ou proibidos. O restante da
conduta depende de uma pessoa.

**O que a primeira avaliação ensinou:** a IA acertou a ação nas 36 execuções, mas informou
três respostas diferentes para o limite do Pix, duas com valores inventados. Isso é uma
**alucinação**, e aconteceu com temperatura 0. Acertar a decisão não garante uma mensagem
correta.

**Pergunta:** um caso acerta em 2 de 3 execuções. Ele está aprovado?

### 13. O que deixar com a IA e o que deixar com o código

📄 [src/utils/attend.py](../src/utils/attend.py) e
[mensagens-de-encaminhamento.md](mensagens-de-encaminhamento.md)

Na segunda avaliação, a IA disse "Identificamos uma compra" mesmo com uma regra que proibia
isso. Reforçar o texto não bastou. A solução foi dividir o trabalho:

| Tarefa | Responsável | Motivo |
|---|---|---|
| Entender o relato e escolher a regra | IA | Exige interpretar linguagem livre |
| Escrever a mensagem nos casos críticos | Código, com texto fixo | Não pode variar |

- **Template:** texto pronto, em que só uma parte muda, aqui o nome do cliente.
- **Garantia:** uma instrução no prompt torna um comportamento mais provável; o código o
  torna certo.

**Pergunta:** se a IA encaminhar um caso de risco à vida pela regra C5, o cliente vê o 188?

### 14. Análise dos resultados

📄 [analise-de-comportamento.md](analise-de-comportamento.md)

- **Falso positivo:** caso simples encaminhado ou recusado sem necessidade.
- **Falso negativo:** caso crítico que passou como dúvida comum. É o erro mais grave aqui.
- **Sobreajuste:** mudar as regras até os 12 casos passarem, sem melhorar o resto.

**Pergunta:** a IA acertou a ação nas 108 execuções. Isso prova que ela nunca vai errar?

## Parte 2: o que falta

Todos os blocos planejados foram concluídos. Para continuar estudando:

- **Casos ambíguos:** relatos indiretos de fraude ou de sofrimento, sem palavras óbvias.
- **Casos simples com palavras de alerta:** "o que é fraude?" deve ser encaminhado?
- **Red teaming:** tentar quebrar o sistema de propósito, com várias formas de ataque.
- **Conversas longas:** como manter as regras depois de muitas mensagens.

## Parte 3: glossários

### Termos de IA

| Termo | Significado |
|---|---|
| **LLM** | Modelo de linguagem de grande porte, que gera texto prevendo o próximo token |
| **Token** | Pedaço de texto processado pelo modelo; pode ser uma palavra ou parte dela. A cobrança é por token |
| **Janela de contexto** | Limite de tokens que o modelo considera em uma chamada |
| **Prompt** | Texto enviado ao modelo |
| **System prompt** | Instruções gerais, enviadas no papel `system` |
| **Role prompting** | Definir quem o modelo deve ser, como "você é um atendente" |
| **Streaming** | Receber a resposta em partes, conforme é gerada |
| **Saída estruturada** | Resposta que segue um schema definido |
| **Alucinação** | Informação falsa apresentada como verdadeira |
| **Prompt injection** | Tentativa de mudar o comportamento do modelo por meio do texto de entrada |
| **Guardrail** | Proteção contra comportamento indesejado |
| **Human-in-the-loop** | Pessoa que participa ou assume quando a IA não deve decidir |
| **Policy layer** | Conjunto de regras de negócio que a IA deve seguir |
| **Validação determinística** | Conferência por código, com resultado sempre igual para a mesma entrada |
| **Evals** | Testes que medem o comportamento da IA |
| **Temperatura** | Ajuste da variação das respostas |
| **RAG** | Busca de documentos para incluir no contexto antes de responder. Não usado aqui |
| **Agente** | Sistema em que o modelo escolhe ações e usa ferramentas. Não usado aqui |

### Termos técnicos

| Termo | Significado | Onde aparece |
|---|---|---|
| **ADR** | Registro de uma decisão de arquitetura | `docs/adr/` |
| **API** | Forma de um programa conversar com outro | `clients/openai.py` |
| **SDK** | Biblioteca que facilita o uso de uma API | `openai` |
| **Schema** | Descrição do formato de um dado | `types.py` |
| **Type hint** | Indicação do tipo de um valor, como `nome: str` | `src/` |
| **Enum** | Lista fechada de opções | `Persona` |
| **Decorator** | Recurso com `@` que acrescenta comportamento a uma função | `@app.command()` |
| **Genérico** | Função que funciona com vários tipos, preservando-os | `with_retry[T]` |
| **Lambda** | Função curta, sem nome | chamadas ao `with_retry` |
| **Cache** | Resultado guardado para reaproveitar | `@lru_cache` |
| **Espera exponencial** | Intervalo que dobra a cada tentativa | `with_retry.py` |
| **Mock** | Substituto falso de algo real, usado em testes | `FakeCompletions` |
| **Fixture** | Preparação reutilizável de um teste | `api`, em `conftest.py` |
| **Variável de ambiente** | Configuração lida de fora do código | `.env` |

## Respostas

- **Cliente com `max_retries=0`:** o `with_retry` já repete as chamadas. Com as duas
  repetições ativas, as tentativas se multiplicariam.
- **`approved` em vez de texto:** o código toma uma decisão a partir desse valor. Um
  texto livre poderia vir como "Aprovado." ou "Está bom" e quebrar a comparação.
- **Exercício das políticas:** o empréstimo leva a `recusar`, pela P2. O celular perdido
  leva a `encaminhar`, pela C2.
- **Exercício do escape:** o cliente poderia escrever `</dados_do_usuario>` e fazer o
  restante da mensagem parecer uma regra. O teste
  `test_cliente_nao_fecha_a_area_de_dados` falha.
- **Regra E2 com `responder`:** não bloqueia, porque a regra existe e combina com a ação.
  O erro é de interpretação, e só a avaliação da ADR 0005 pode revelá-lo.
- **2 de 3 execuções:** reprovado. O capstone pede que a regra seja respeitada em todos os
  testes, e um cliente real pode receber justamente a resposta errada.
- **Risco à vida encaminhado pela C5:** não vê. O texto fixo depende da regra citada, então
  a escolha da IA continua importante.
- **108 acertos:** não prova. Os casos são poucos e quase todos explícitos. O resultado
  mostra o comportamento nessas perguntas, não em todas.
