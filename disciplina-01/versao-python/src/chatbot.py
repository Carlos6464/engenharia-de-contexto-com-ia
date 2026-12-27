from typing import Annotated

import typer
from openai import OpenAIError
from rich.console import Console
from rich.text import Text

from src.index import PERSONAS
from src.types import History, Persona
from src.utils.stream_response import DEFAULT_SYSTEM, stream_response

MAX_TURNS = 10
"""
Autor: Carlos Adriano
Data: 27/12/2026
Descrição: Quantidade de perguntas recentes, com suas respostas, enviadas ao modelo a
cada chamada.
"""

console = Console()
"""
Autor: Carlos Adriano
Data: 27/12/2026
Descrição: Console do rich usado na conversa.
"""

app = typer.Typer()
"""
Autor: Carlos Adriano
Data: 27/12/2026
Descrição: Aplicação Typer do chat.
"""


def recent_history(history: list[History]) -> list[History]:
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Limita o histórico enviado ao modelo. O corte sempre começa em uma
    pergunta.
    """
    return history[-(2 * MAX_TURNS - 1) :]


@app.command(help="Chat no terminal com histórico e streaming.")
def main(
    system_prompt: Annotated[
        str | None, typer.Argument(help="Instrução de sistema personalizada.")
    ] = None,
    persona: Annotated[
        Persona | None, typer.Option(help="Usa uma das personas prontas.")
    ] = None,
) -> None:
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Comando que mantém o chat no terminal até o usuário digitar "sair".
    """
    if system_prompt and persona:
        raise typer.BadParameter("Informe a instrução de sistema ou --persona, não ambos.")
    system = PERSONAS[persona] if persona else system_prompt or DEFAULT_SYSTEM
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Instrução de sistema escolhida: persona, texto informado ou padrão.
    """

    history: list[History] = []
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Histórico completo da conversa.
    """

    console.print("Digite sua pergunta ou 'sair' para encerrar.", style="dim")

    while True:
        try:
            user_prompt = console.input("\n[bold cyan]Você:[/] ").strip()
            """
            Autor: Carlos Adriano
            Data: 27/12/2026
            Descrição: Pergunta digitada pelo usuário.
            """
        except (EOFError, KeyboardInterrupt):
            console.print()
            break
        if user_prompt.lower() == "sair":
            break
        if not user_prompt:
            continue

        history.append({"role": "user", "content": user_prompt})
        console.print("\n[bold green]Assistente:[/]")
        try:
            full_response = stream_response(recent_history(history), system)
            """
            Autor: Carlos Adriano
            Data: 27/12/2026
            Descrição: Resposta completa do modelo, guardada no histórico.
            """
        except OpenAIError as error:
            # Remove a pergunta sem resposta para não desalinhar o histórico.
            history.pop()
            console.print(Text(f"\nErro: {error}", style="red"))
            continue
        history.append({"role": "assistant", "content": full_response})

    console.print("Encerrando o chatbot. Até logo!")


if __name__ == "__main__":
    app()
