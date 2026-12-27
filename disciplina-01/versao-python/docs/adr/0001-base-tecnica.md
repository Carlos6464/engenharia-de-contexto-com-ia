# ADR 0001: SDK da OpenAI com Pydantic, sem framework de agentes

- **Autor:** Carlos Adriano
- **Data:** 27/12/2026
- **Status:** Implementada (aprovada em 27/12/2026)
- **Bloco:** Base técnica

## Contexto

O projeto começou em TypeScript e foi refeito em Python. O capstone pede controle do
modelo por meio do contexto, então é importante enxergar exatamente o que é enviado à
IA. A base também precisa validar respostas, tolerar falhas da API e ser testável sem
custo.

## Opções consideradas

| Opção | Vantagens | Desvantagens |
|---|---|---|
| **SDK da OpenAI + Pydantic** | Mostra cada mensagem enviada; poucas dependências; próximo da versão TypeScript | Fluxos e novas tentativas ficam por nossa conta |
| Pydantic AI | Tipagem, ferramentas e troca de provedor com menos código | Esconde parte da montagem do contexto |
| LangChain / LangGraph | Bom para fluxos com estado, ramificações e RAG | Complexidade maior do que o projeto precisa |
| LiteLLM | Uma interface para vários provedores | O projeto usa só um provedor |

## Decisão

Usar o SDK oficial da OpenAI com Pydantic e o modelo `gpt-4o-mini`. O motivo principal é
didático: o contexto é o assunto do capstone, e aqui ele fica visível no código.

Decisões que acompanham essa escolha:

- **Novas tentativas próprias** (`with_retry`), com as do SDK desligadas para não
  multiplicar as chamadas.
- **Saída estruturada** quando o código depende do formato da resposta.
- **API simulada nos testes**, sem custo e sem chave.
- **Typer e Rich** no terminal, e **uv** para as dependências.

## Consequências

**Melhora**

- Cada mensagem enviada ao modelo pode ser lida e testada.
- Uma resposta fora do formato gera erro, em vez de passar despercebida.

**Piora**

- Trocar de provedor exige alterar código.
- Recursos como RAG e ferramentas teriam de ser construídos ou trazidos de um framework.

**Riscos que permanecem**

- Validar o formato não garante que o conteúdo esteja certo ou siga as regras. Isso será
  tratado nas ADRs 0002 a 0005.

## O que deve ser feito

- [x] Cliente da OpenAI e modelo em um único arquivo
- [x] Novas tentativas com espera exponencial
- [x] Resposta em streaming e histórico limitado no chat
- [x] Saída estruturada com Pydantic
- [x] Fluxo de rascunho, crítica e reescrita
- [x] Testes com API simulada
- [x] Revisão desta ADR

## Como verificar

```bash
uv run pytest                        # não usa a API
uv run python -m src.index --help
```
