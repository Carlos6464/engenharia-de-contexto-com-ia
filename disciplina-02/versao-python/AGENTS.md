# Regras do projeto

Micro-capstone da pós em IA: sistema de atendimento de uma fintech com regras de
negócio, em Python, com OpenAI, Typer, Rich e pytest. Partiu da versão em TypeScript
em `../versao-guiada`.

## Processo obrigatório para algo novo

Siga estas etapas sempre que for adicionar ou criar algo novo (funcionalidade, módulo,
comando, regra de atendimento ou dependência), um bloco por vez:

1. **Plano:** mostre o que será feito e espere a aprovação antes de alterar arquivos.
2. **ADR:** crie `docs/adr/NNNN-titulo.md` a partir de `docs/adr/0000-modelo.md`, com o
   próximo número livre, e inclua-a no índice `docs/adr/README.md`. Pare e espere a
   revisão.
3. **Implementação:** só depois da ADR aceita. Implemente apenas o que ela descreve,
   com docstrings e testes.
4. **Verificação:** rode os comandos de teste e lint.
5. **Documentação:** atualize o `CHANGELOG.md`, o `docs/guia-de-estudo.md` (conceitos
   novos e o que saiu de "falta"), o status da ADR e o progresso no `README.md`.
6. **Próximo bloco:** só comece outra ADR depois de concluir a atual.

Correções de bug e ajustes pequenos de texto não precisam de ADR, mas entram no
`CHANGELOG.md`. Se uma decisão aceita mudar, crie uma ADR nova e marque a antiga como
substituída, sem reescrevê-la.

Marque uma entrega como concluída só quando ela existir e tiver sido verificada.

## Docstring obrigatória

Toda função e toda variável deve ter uma docstring neste formato. A regra vale para
cada função ou variável nova, inclusive métodos, variáveis locais e testes:

```python
MAX_TURNS = 10
"""
Autor: Carlos Adriano
Data: 27/12/2026
Descrição: Quantidade de perguntas recentes enviadas ao modelo.
"""


def somar(a: int, b: int) -> int:
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Soma dois números e devolve o resultado.
    """
    return a + b
```

- **Autor:** sempre `Carlos Adriano`.
- **Data:** dia da criação, em `DD/MM/AAAA`. Não mude ao editar código existente.
- **Descrição:** em português, explica para que serve a função ou variável. Atualize
  se o comportamento mudar.
- **Posição:** na função, é a primeira instrução do corpo. Na variável, fica logo
  abaixo da primeira atribuição.
- Parâmetros e variáveis de `for`, `with` e `except` não recebem docstring própria.
  Explique-os na descrição da função, quando necessário.

Dois cuidados com bibliotecas que leem docstrings:

- **Typer:** informe o texto de ajuda em `@app.command(help="...")`. Sem isso, o
  `--help` mostra autor e data.
- **Pydantic:** não coloque docstring na classe do modelo, pois ela é enviada à OpenAI
  dentro do schema. Documente os campos; as docstrings deles não são enviadas.

## Estrutura

A base segue as pastas e os arquivos da versão TypeScript, com nomes em `snake_case`:

- `src/index.py`: personas, prompt de contrato e comandos `atender`, `avaliar`,
  `perguntar` e `analisar`
- `src/chatbot.py`: chat no terminal
- `src/types.py`: tipos e schemas Pydantic
- `src/clients/openai.py`: cliente e nome do modelo
- `src/utils/`: retry, streaming, fluxo de crítica, montagem do contexto, decisão do
  atendimento e avaliação
- `tests/`: testes com pytest
- `docs/politicas.md`: fonte única das regras de atendimento; não as copie no código. As
  letras dos códigos (E, P e C) definem a ação permitida em `src/utils/attend.py`
- `docs/mensagens-de-encaminhamento.md`: textos fixos dos casos críticos. Toda regra C nova
  precisa de um texto aqui
- `evals/`: casos de teste da IA e resultados gravados
- `docs/adr/`: decisões de arquitetura, uma por bloco
- `docs/guia-de-estudo.md`: conceitos usados e a estudar
- `CHANGELOG.md`: histórico de alterações

## Código

- Use type hints em todas as funções de `src/`.
- Use imports absolutos a partir de `src` (`from src.types import ...`).
- Faça toda chamada à OpenAI com `get_openai()` dentro de `with_retry`.
- No atendimento, monte as mensagens com `build_context`. Dados do cliente nunca entram na
  mensagem `system`.
- Nunca mostre ao cliente uma decisão que não passou por `check_decision`, nem a mensagem
  da IA em um encaminhamento.
- Quando o código depender do formato da resposta, use um schema Pydantic com
  `generate_structured`, em vez de interpretar texto.
- Ao mostrar texto do modelo ou do usuário com o Rich, use `Text` ou `console.out`, para
  colchetes não virarem marcação.
- Escreva em português os textos exibidos ao usuário, os comentários e as docstrings.

## Comandos

```bash
uv sync                                  # instala as dependências
uv run python -m src.index --help        # sempre com -m, a partir desta pasta
uv run python -m src.chatbot
uv run pytest
uvx ruff check .
```

Adicione dependências com `uv add`, nunca editando o `uv.lock`.

## Testes e segurança

- Peça autorização antes de rodar algo que chame a API real, pois consome créditos.
- Ao mudar as políticas, as instruções ou o modelo, rode todos os casos de `avaliar` de
  novo, com autorização. Nunca apague nem edite respostas em `evals/resultados/`; só
  marque a revisão humana.
- Os casos não podem repetir exemplos de `docs/politicas.md`.
- Rode `uv run pytest` antes de concluir qualquer mudança e crie testes para
  comportamento novo.
- Os testes não podem chamar a API real. Use a fixture `api` de `tests/conftest.py`.
- Nunca exiba, registre em log ou versione o conteúdo do `.env`. Ao criar uma variável
  nova, inclua o nome dela em `.env.example`, com valor fictício.
- Não altere `../versao-guiada` sem um pedido explícito.
