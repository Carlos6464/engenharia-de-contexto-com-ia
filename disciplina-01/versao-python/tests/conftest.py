from types import SimpleNamespace

import pytest


class FakeCompletions:
    """Substitui a API: devolve as respostas da fila e guarda o que foi enviado."""

    def __init__(self):
        """
        Autor: Carlos Adriano
        Data: 27/12/2026
        Descrição: Inicia a API falsa sem respostas nem chamadas.
        """
        self.queue = []
        """
        Autor: Carlos Adriano
        Data: 27/12/2026
        Descrição: Fila de respostas ou erros que a API falsa vai devolver.
        """

        self.calls = []
        """
        Autor: Carlos Adriano
        Data: 27/12/2026
        Descrição: Argumentos recebidos em cada chamada.
        """

    def _next(self, **kwargs):
        """
        Autor: Carlos Adriano
        Data: 27/12/2026
        Descrição: Registra a chamada e devolve o próximo item da fila, ou o lança se
        for um erro.
        """
        self.calls.append(kwargs)
        item = self.queue.pop(0)
        """
        Autor: Carlos Adriano
        Data: 27/12/2026
        Descrição: Próximo item da fila.
        """

        if isinstance(item, Exception):
            raise item
        return item

    def create(self, **kwargs):
        """
        Autor: Carlos Adriano
        Data: 27/12/2026
        Descrição: Imita a criação de resposta em texto, com ou sem streaming.
        """
        item = self._next(**kwargs)
        """
        Autor: Carlos Adriano
        Data: 27/12/2026
        Descrição: Texto da resposta, ou lista de trechos no streaming.
        """

        if kwargs.get("stream"):
            return [
                SimpleNamespace(
                    choices=[SimpleNamespace(delta=SimpleNamespace(content=part))]
                )
                for part in item
            ]
        message = SimpleNamespace(content=item)
        """
        Autor: Carlos Adriano
        Data: 27/12/2026
        Descrição: Mensagem falsa no formato do SDK.
        """

        return SimpleNamespace(choices=[SimpleNamespace(message=message)])

    def parse(self, **kwargs):
        """
        Autor: Carlos Adriano
        Data: 27/12/2026
        Descrição: Imita a criação de resposta estruturada.
        """
        message = SimpleNamespace(parsed=self._next(**kwargs), refusal=None)
        """
        Autor: Carlos Adriano
        Data: 27/12/2026
        Descrição: Mensagem falsa com o objeto já validado.
        """

        return SimpleNamespace(choices=[SimpleNamespace(message=message)])


@pytest.fixture
def api(monkeypatch):
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Troca o cliente da OpenAI pela API falsa e elimina as esperas do retry.
    """
    completions = FakeCompletions()
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: API falsa entregue ao teste.
    """

    client = SimpleNamespace(chat=SimpleNamespace(completions=completions))
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Cliente falso com a mesma estrutura do cliente da OpenAI.
    """

    for module in ("generate_with_critique", "stream_response"):
        monkeypatch.setattr(f"src.utils.{module}.get_openai", lambda: client)
    monkeypatch.setattr("src.utils.with_retry.time.sleep", lambda _: None)
    return completions
