import httpx2
import pytest
from openai import APIConnectionError, APIStatusError

from src.utils.with_retry import with_retry

REQUEST = httpx2.Request("POST", "https://example.test")
"""
Autor: Carlos Adriano
Data: 27/12/2026
Descrição: Requisição falsa exigida para criar os erros do SDK.
"""


def status_error(code):
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Cria um erro da API com o status HTTP informado.
    """
    return APIStatusError("erro", response=httpx2.Response(code, request=REQUEST), body=None)


def run(monkeypatch, failures):
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Prepara uma função que falha com cada erro da lista e depois responde
    "ok".
    """
    calls, sleeps = [], []
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Registros das chamadas feitas e das esperas pedidas.
    """

    monkeypatch.setattr("src.utils.with_retry.time.sleep", sleeps.append)

    def fn():
        """
        Autor: Carlos Adriano
        Data: 27/12/2026
        Descrição: Lança o próximo erro da lista ou devolve "ok" quando ela acaba.
        """
        calls.append(1)
        if failures:
            raise failures.pop(0)
        return "ok"

    return fn, calls, sleeps


@pytest.mark.parametrize(
    "error", [APIConnectionError(request=REQUEST), status_error(429), status_error(503)]
)
def test_repete_falhas_temporarias(monkeypatch, error):
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Verifica que falhas temporárias são repetidas com esperas de 2 e 4
    segundos.
    """
    fn, calls, sleeps = run(monkeypatch, [error, error])
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Função simulada e seus registros de chamadas e esperas.
    """

    assert with_retry(fn) == "ok"
    assert len(calls) == 3
    assert sleeps == [2, 4]


def test_desiste_apos_o_limite(monkeypatch):
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Verifica que o erro é lançado após 3 tentativas.
    """
    fn, calls, _ = run(monkeypatch, [status_error(500)] * 5)
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Função simulada e seu registro de chamadas.
    """

    with pytest.raises(APIStatusError):
        with_retry(fn)
    assert len(calls) == 3


@pytest.mark.parametrize("error", [status_error(401), ValueError("bug")])
def test_nao_repete_erro_definitivo(monkeypatch, error):
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Verifica que erros definitivos não são repetidos.
    """
    fn, calls, _ = run(monkeypatch, [error])
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Função simulada e seu registro de chamadas.
    """

    with pytest.raises(type(error)):
        with_retry(fn)
    assert len(calls) == 1
