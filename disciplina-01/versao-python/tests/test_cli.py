import json

import httpx2
from openai import APIStatusError
from typer.testing import CliRunner

from src import chatbot
from src.index import app
from src.types import ContractAnalysis, Critique, Risk

runner = CliRunner()
"""
Autor: Carlos Adriano
Data: 27/12/2026
Descrição: Executor que roda os comandos do Typer nos testes.
"""

ANALYSIS = ContractAnalysis(
    risks=[Risk(clause="7.2 [multa]", risk="high", explanation="Multa de 30%")]
)
"""
Autor: Carlos Adriano
Data: 27/12/2026
Descrição: Análise de contrato usada como resposta da API falsa.
"""

APPROVED = Critique(approved=True, feedback="")
"""
Autor: Carlos Adriano
Data: 27/12/2026
Descrição: Crítica que aprova o rascunho.
"""


def unauthorized():
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Cria o erro 401 de chave inválida.
    """
    request = httpx2.Request("POST", "https://example.test")
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Requisição falsa exigida para criar o erro.
    """

    return APIStatusError(
        "chave inválida", response=httpx2.Response(401, request=request), body=None
    )


def test_perguntar(api):
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Verifica que o comando perguntar mostra a resposta.
    """
    api.queue = ["Entradas e saídas", APPROVED]
    result = runner.invoke(app, ["perguntar", "financeiro", "O que é fluxo de caixa?"])
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Resultado da execução do comando.
    """

    assert result.exit_code == 0
    assert "Entradas e saídas" in result.output


def test_analisar_mostra_tabela(api):
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Verifica que a tabela mostra colchetes sem tratá-los como marcação.
    """
    api.queue = [ANALYSIS, APPROVED]
    result = runner.invoke(app, ["analisar"])
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Resultado da execução do comando.
    """

    assert result.exit_code == 0
    assert "[multa]" in result.output


def test_analisar_arquivo_em_json(api, tmp_path):
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Verifica a leitura do arquivo, as opções do comando e a saída em JSON.
    """
    contract = tmp_path / "contrato.txt"
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Arquivo temporário com o contrato.
    """

    contract.write_text("Cláusula secreta", encoding="utf-8")
    api.queue = [ANALYSIS, APPROVED]
    result = runner.invoke(
        app, ["analisar", str(contract), "--cliente", "pf", "--detalhe", "low", "--json"]
    )
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Resultado da execução do comando.
    """

    assert json.loads(result.stdout) == ANALYSIS.model_dump()
    prompt = api.calls[0]["messages"][1]["content"]
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Prompt enviado ao modelo.
    """

    assert "Cláusula secreta" in prompt
    assert "pessoa física" in prompt
    assert "apenas as cláusulas mais críticas" in prompt


def test_erro_da_api_sai_com_codigo_1(api):
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Verifica que um erro da API encerra o comando com código 1.
    """
    api.queue = [unauthorized()]
    result = runner.invoke(app, ["analisar"])
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Resultado da execução do comando.
    """

    assert result.exit_code == 1
    assert "chave inválida" in result.output


def test_chat_mantem_historico_e_se_recupera_de_erro(api):
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Verifica que o chat guarda o histórico e continua após um erro.
    """
    api.queue = [["Olá", "!"], unauthorized(), ["Tudo bem"]]
    result = runner.invoke(chatbot.app, ["Seja breve"], input="oi\nfalha\ntudo bem?\nsair\n")
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Resultado da execução do chat.
    """

    assert result.exit_code == 0
    assert "Olá!" in result.output
    assert api.calls[2]["messages"] == [
        {"role": "system", "content": "Seja breve"},
        {"role": "user", "content": "oi"},
        {"role": "assistant", "content": "Olá!"},
        {"role": "user", "content": "tudo bem?"},
    ]


def test_historico_enviado_e_limitado_e_comeca_no_usuario():
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Verifica o limite do histórico e que ele começa em uma pergunta.
    """
    history = [
        {"role": "user" if i % 2 == 0 else "assistant", "content": str(i)}
        for i in range(41)
    ]
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Histórico maior que o limite.
    """

    recent = chatbot.recent_history(history)
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Histórico após o corte.
    """

    assert len(recent) == 19
    assert recent[0]["role"] == "user"
    assert recent[-1] == history[-1]
