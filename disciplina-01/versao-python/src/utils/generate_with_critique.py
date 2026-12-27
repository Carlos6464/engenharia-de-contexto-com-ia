from openai import Omit, omit
from pydantic import BaseModel

from src.clients.openai import MODEL, get_openai
from src.types import Critique, History
from src.utils.with_retry import with_retry

CRITIC_SYSTEM = (
    "Você revisa respostas de outro assistente. Avalie se a resposta atende às "
    "instruções e ao pedido originais. Aprove se estiver boa; se não, diga em "
    "1 frase o que deve ser melhorado."
)
"""
Autor: Carlos Adriano
Data: 27/12/2026
Descrição: Instrução de sistema do crítico, que avalia o rascunho.
"""


def generate_text(messages: list[History]) -> str:
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Envia as mensagens ao modelo e devolve a resposta em texto livre.
    """
    response = with_retry(
        lambda: get_openai().chat.completions.create(model=MODEL, messages=messages)
    )
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Resposta completa da API.
    """

    return response.choices[0].message.content or ""


def generate_structured[T: BaseModel](
    messages: list[History], schema: type[T], temperature: float | Omit = omit
) -> T:
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Envia as mensagens ao modelo e devolve a resposta já validada no formato
    do schema. Sem temperature, vale o padrão da API. Lança ValueError se o modelo
    recusar o pedido.
    """
    response = with_retry(
        lambda: get_openai().chat.completions.parse(
            model=MODEL,
            messages=messages,
            response_format=schema,
            temperature=temperature,
        )
    )
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Resposta completa da API, com o conteúdo já convertido.
    """

    message = response.choices[0].message
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Mensagem do modelo, com o objeto validado ou a recusa.
    """

    if message.parsed is None:
        raise ValueError(message.refusal or "O modelo não devolveu uma resposta válida.")
    return message.parsed


def _critique(system: str, prompt: str, draft: str) -> Critique:
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Pede ao modelo que avalie o rascunho em relação às instruções e ao pedido
    originais.
    """
    return generate_structured(
        [
            {"role": "system", "content": CRITIC_SYSTEM},
            {
                "role": "user",
                "content": (
                    f"<instrucoes>\n{system}\n</instrucoes>\n\n"
                    f"<pedido>\n{prompt}\n</pedido>\n\n"
                    f"<resposta>\n{draft}\n</resposta>"
                ),
            },
        ],
        Critique,
    )


def _rewrite_messages(
    messages: list[History], draft: str, critique: Critique
) -> list[History]:
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Monta as mensagens da reescrita: conversa original, rascunho e crítica.
    """
    # Mantém a conversa original, para a reescrita não perder persona e pedido.
    return [
        *messages,
        {"role": "assistant", "content": draft},
        {
            "role": "user",
            "content": (
                "Reescreva a resposta anterior considerando esta crítica, sem "
                f"mencioná-la: {critique.feedback}"
            ),
        },
    ]


def _initial_messages(system: str, prompt: str) -> list[History]:
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Monta as mensagens iniciais, com a instrução de sistema e o pedido.
    """
    return [
        {"role": "system", "content": system},
        {"role": "user", "content": prompt},
    ]


def generate_with_critique(system: str, prompt: str) -> str:
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Gera um rascunho em texto, submete à crítica e só reescreve se ele não
    for aprovado.
    """
    messages = _initial_messages(system, prompt)
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Conversa original, reaproveitada na reescrita.
    """

    draft = generate_text(messages)
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Primeira versão da resposta.
    """

    critique = _critique(system, prompt, draft)
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Avaliação do rascunho feita pelo crítico.
    """

    if critique.approved:
        return draft
    return generate_text(_rewrite_messages(messages, draft, critique))


def generate_structured_with_critique[T: BaseModel](
    system: str, prompt: str, schema: type[T]
) -> T:
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Mesmo fluxo de generate_with_critique, com a saída validada pelo schema.
    """
    messages = _initial_messages(system, prompt)
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Conversa original, reaproveitada na reescrita.
    """

    draft = generate_structured(messages, schema)
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Primeira versão da resposta, já no formato do schema.
    """

    draft_json = draft.model_dump_json(indent=2)
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Rascunho em JSON, para ser enviado ao crítico e à reescrita.
    """

    critique = _critique(system, prompt, draft_json)
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Avaliação do rascunho feita pelo crítico.
    """

    if critique.approved:
        return draft
    return generate_structured(_rewrite_messages(messages, draft_json, critique), schema)
