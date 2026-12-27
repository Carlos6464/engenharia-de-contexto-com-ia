import time
from collections.abc import Callable

from openai import APIConnectionError, APIStatusError
from rich.console import Console

console = Console(stderr=True)
"""
Autor: Carlos Adriano
Data: 27/12/2026
Descrição: Console do rich que escreve os avisos na saída de erro.
"""


def is_retryable(error: Exception) -> bool:
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Diz se o erro é temporário e vale uma nova tentativa: falha de conexão,
    timeout, status 429 ou 5xx.
    """
    # APIConnectionError também cobre timeout (APITimeoutError herda dela).
    if isinstance(error, APIConnectionError):
        return True
    return isinstance(error, APIStatusError) and (
        error.status_code == 429 or error.status_code >= 500
    )


def with_retry[T](
    fn: Callable[[], T], retries: int = 3, delay_in_seconds: float = 1
) -> T:
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Executa fn e repete falhas temporárias com espera exponencial, até o
    limite de tentativas definido em retries.
    """
    if retries < 1:
        raise ValueError("retries deve ser pelo menos 1")

    attempt = 1
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Número da tentativa atual, começando em 1.
    """

    while True:
        try:
            return fn()
        except Exception as error:
            if not is_retryable(error) or attempt >= retries:
                raise

        delay = 2**attempt * delay_in_seconds
        """
        Autor: Carlos Adriano
        Data: 27/12/2026
        Descrição: Espera em segundos antes da próxima tentativa; dobra a cada falha.
        """

        console.print(
            f"Tentativa {attempt} falhou. Nova tentativa em {delay:g}s...",
            style="yellow",
        )
        time.sleep(delay)
        attempt += 1
