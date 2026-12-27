from rich.console import Console

from src.clients.openai import MODEL, get_openai
from src.types import History
from src.utils.with_retry import with_retry

DEFAULT_SYSTEM = "Você é um assistente útil e prestativo."
"""
Autor: Carlos Adriano
Data: 27/12/2026
Descrição: Instrução de sistema usada quando nenhuma outra é informada.
"""

console = Console()
"""
Autor: Carlos Adriano
Data: 27/12/2026
Descrição: Console do rich usado para imprimir a resposta.
"""


def stream_response(history: list[History], system: str = DEFAULT_SYSTEM) -> str:
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Envia o histórico ao modelo, imprime a resposta conforme ela chega e
    devolve o texto completo.
    """
    full_response = ""
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Texto acumulado da resposta, devolvido no final.
    """

    # Só a abertura do stream é repetida: depois que parte do texto já foi
    # impressa, repetir duplicaria a resposta na tela.
    response = with_retry(
        lambda: get_openai().chat.completions.create(
            model=MODEL,
            messages=[{"role": "system", "content": system}, *history],
            stream=True,
        )
    )
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Stream aberto com a API, percorrido pedaço por pedaço.
    """

    for chunk in response:
        delta = chunk.choices[0].delta.content if chunk.choices else None
        """
        Autor: Carlos Adriano
        Data: 27/12/2026
        Descrição: Trecho de texto do pedaço atual, ou None se ele não trouxer texto.
        """

        if delta:
            console.out(delta, end="", highlight=False)
            full_response += delta

    console.print()
    return full_response
