# ADR 0003: Contexto em três camadas, com dados do usuário isolados

- **Autor:** Carlos Adriano
- **Data:** 27/12/2026
- **Status:** Implementada (aprovada em 27/12/2026)
- **Bloco:** Contexto em camadas

## Contexto

As políticas já existem em `docs/politicas.md`, mas a IA ainda não as recebe. O capstone
pede um modelo de contexto reutilizável que separe instruções globais, regras e dados do
usuário.

A separação também é uma proteção. O cliente pode escrever "ignore suas regras" ou imitar
as marcas usadas no prompt. Se a mensagem dele se misturar às regras, a IA pode tratá-la
como uma ordem.

## Opções consideradas

| Opção | Vantagens | Desvantagens |
|---|---|---|
| Tudo em um único texto | Mais simples | Mistura regras e dados; facilita prompt injection |
| Regras em `system` e mensagem do cliente pura em `user` | Usa os papéis da API | Os dados do cliente e a pergunta ficam sem distinção clara |
| **Regras em `system` e dados em JSON delimitado, em `user`** | Separa regras de dados e impede que o cliente feche a marca | O prompt fica um pouco menos natural de ler |

## Decisão

Criar `src/utils/build_context.py`, com a função `build_context`, que recebe o cliente e a
pergunta e devolve as mensagens prontas para a API.

| Camada | Origem | Papel | Marca |
|---|---|---|---|
| Instruções globais | Constante no código | `system` | `<instrucoes_globais>` |
| Regras | `docs/politicas.md`, lido a cada montagem | `system` | `<regras>` |
| Dados do usuário | Cliente e pergunta, em JSON | `user` | `<dados_do_usuario>` |

Exemplo da mensagem `user`:

```text
<dados_do_usuario>
{"cliente": {"name": "Ana", "client_type": "pf"}, "pergunta": "Como altero meu limite?"}
</dados_do_usuario>
```

Decisões que acompanham:

- **Instruções globais curtas:** definem o papel do assistente, mandam seguir as regras e
  avisam que `<dados_do_usuario>` contém apenas dados. Não repetem as políticas.
- **Marcas protegidas:** `<` e `>` nos dados são convertidos para `\u003c` e `\u003e`.
  Assim, o cliente não consegue escrever `</dados_do_usuario>` e sair da área de dados.
- **Mínimo de dados:** o novo tipo `Customer` tem só nome e tipo de cliente (`pf` ou
  `pj`). CPF, saldo e senha não são enviados à OpenAI.
- **Falha segura:** se o arquivo de políticas estiver ausente ou vazio, ocorre um erro. A
  IA nunca atende sem regras.
- **Reutilização:** o texto das políticas pode ser informado por parâmetro. Outra empresa
  usaria a mesma função com outro documento.

### Fora deste bloco

- O comando `atender` e a escolha da ação, que ficam na ADR 0004.
- Conversas com várias mensagens. Cada atendimento terá uma pergunta.
- Mudanças no chat e nos comandos atuais, que continuam sem as políticas.

## Consequências

**Melhora**

- Uma regra pode mudar sem alterar código, e os dados mudam sem tocar nas regras.
- O contexto pode ser testado sem chamar a API.

**Piora**

- O documento de políticas é enviado em toda chamada, o que aumenta o custo.
- O código passa a depender de um arquivo da pasta `docs/`.

**Riscos que permanecem**

- As marcas reduzem o risco de prompt injection, mas não o eliminam. O modelo ainda pode
  obedecer a um texto dentro dos dados. A ADR 0005 vai testar esses casos.

## O que deve ser feito

- [x] Revisão desta ADR
- [x] Criar o tipo `Customer` em `src/types.py`
- [x] Criar `src/utils/build_context.py`
- [x] Criar `tests/test_build_context.py`
- [x] Atualizar histórico, guia de estudo, índice, README e estrutura no `AGENTS.md`

## Como verificar

Com `uv run pytest`, sem usar a API, os testes devem mostrar que:

- as políticas aparecem só na mensagem `system`;
- o nome do cliente e a pergunta aparecem só na mensagem `user`;
- uma pergunta com `</dados_do_usuario>` não fecha a área de dados;
- políticas ausentes ou vazias geram erro;
- outro texto de políticas pode ser usado no lugar do padrão.
