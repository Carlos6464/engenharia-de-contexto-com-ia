import json
import re

import pytest
from openai import omit
from typer.testing import CliRunner

from src.index import UNSAFE_MESSAGE, app
from src.types import AttendanceDecision, ClientType, ContractAnalysis, Customer
from src.utils.attend import (
    UnsafeDecisionError,
    attend,
    load_handoff_messages,
    rule_codes,
)
from src.utils.build_context import build_context, load_policies
from src.utils.generate_with_critique import generate_structured

runner = CliRunner()
"""
Autor: Carlos Adriano
Data: 27/12/2026
Descrição: Executor que roda os comandos do Typer nos testes.
"""

CUSTOMER = Customer(name="Ana Souza", client_type=ClientType.PF)
"""
Autor: Carlos Adriano
Data: 27/12/2026
Descrição: Cliente fictício usado nos testes.
"""

COMMAND = ["atender", "Não reconheço um Pix", "--nome", "Ana Souza"]
"""
Autor: Carlos Adriano
Data: 27/12/2026
Descrição: Argumentos do comando atender comuns aos testes.
"""


def decision(rule, action):
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Cria uma decisão com a regra e a ação informadas.
    """
    return AttendanceDecision(
        reason="motivo interno", rule=rule, action=action, message="Prezada [senhora]"
    )


def test_codigos_vem_do_documento_de_politicas():
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Verifica os códigos extraídos, sem as regras de conduta (T).
    """
    codes = rule_codes(load_policies())
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Códigos encontrados no documento.
    """

    assert codes == {f"E{n}" for n in range(1, 7)} | {f"P{n}" for n in range(1, 5)} | {
        f"C{n}" for n in range(1, 6)
    }


@pytest.mark.parametrize(
    ("rule", "action"), [("E2", "responder"), ("P1", "recusar")]
)
def test_decisao_coerente_e_devolvida(api, rule, action):
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Verifica que a decisão coerente passa, com o contexto em camadas e
    temperatura 0.
    """
    expected = decision(rule, action)
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Decisão coerente devolvida pela API falsa.
    """

    api.queue = [expected]
    assert attend(CUSTOMER, "Oi") == expected
    assert len(api.calls) == 1
    assert api.calls[0]["messages"] == build_context(CUSTOMER, "Oi")
    assert api.calls[0]["temperature"] == 0


@pytest.mark.parametrize(
    ("rule", "action"),
    [("C1", "responder"), ("P1", "encaminhar"), ("E9", "responder"), ("T1", "recusar")],
)
def test_decisao_incoerente_e_bloqueada(api, rule, action):
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Verifica que regra inexistente, de conduta ou incompatível com a ação é
    bloqueada.
    """
    api.queue = [decision(rule, action)]
    with pytest.raises(UnsafeDecisionError):
        attend(CUSTOMER, "Oi")


def test_recusa_do_modelo_e_bloqueada(api):
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Verifica que a falta de uma decisão válida vira UnsafeDecisionError.
    """
    api.queue = [None]
    with pytest.raises(UnsafeDecisionError):
        attend(CUSTOMER, "Oi")


def test_pergunta_vazia_nao_chama_a_ia(api):
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Verifica que a pergunta vazia é recusada antes da chamada.
    """
    result = runner.invoke(app, ["atender", "  ", "--nome", "Ana"])
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Resultado da execução do comando.
    """

    assert result.exit_code == 1
    assert "pergunta está vazia" in result.output
    assert api.calls == []


def test_comando_mostra_so_a_mensagem(api):
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Verifica que o cliente vê a mensagem e a ação, sem o motivo e a regra.
    """
    api.queue = [decision("P1", "recusar")]
    result = runner.invoke(app, COMMAND)
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Resultado da execução do comando.
    """

    assert result.exit_code == 0
    assert "Prezada [senhora]" in result.output
    assert "Não posso atender" in result.output
    assert "motivo interno" not in result.output
    assert "P1" not in result.output


def test_comando_em_json_mostra_motivo_e_regra(api):
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Verifica que --json traz os quatro campos da decisão.
    """
    expected = decision("P1", "recusar")
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Decisão devolvida pela API falsa.
    """

    api.queue = [expected]
    result = runner.invoke(app, [*COMMAND, "--json"])
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Resultado da execução do comando.
    """

    assert json.loads(result.stdout) == expected.model_dump(mode="json")


@pytest.mark.parametrize("rule", ["C1", "C2", "C3", "C4", "C5"])
@pytest.mark.parametrize("extra", [[], ["--json"]])
def test_encaminhamento_usa_texto_fixo(api, rule, extra):
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Verifica que a mensagem da IA é trocada pelo texto da regra, com e sem
    --json.
    """
    api.queue = [decision(rule, "encaminhar")]
    result = runner.invoke(app, [*COMMAND, *extra])
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Resultado da execução do comando.
    """

    output = " ".join(re.sub("[│╭╮╰╯─]", " ", result.output).split())
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Saída em uma linha, sem as bordas do painel.
    """

    assert result.exit_code == 0
    assert "Prezada" not in output
    assert f"Senhor(a) Ana Souza, {load_handoff_messages(load_policies())[rule]}" in output


def test_textos_fixos_seguem_as_regras():
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Verifica os telefones do C4 e a ausência de "você" em todos os textos.
    """
    messages = load_handoff_messages(load_policies())
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Textos fixos de encaminhamento.
    """

    assert "188" in messages["C4"] and "192" in messages["C4"]
    assert "você" not in " ".join(messages.values()).lower()


def test_falta_de_texto_fixo_nao_chama_a_ia(api, monkeypatch):
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Verifica que uma regra C sem texto gera erro antes da chamada.
    """
    monkeypatch.setattr(
        "src.utils.attend.load_policies", lambda: load_policies() + "\n| C9 | Nova |\n"
    )
    with pytest.raises(ValueError, match="C9"):
        attend(CUSTOMER, "Oi")
    assert api.calls == []


def test_comando_esconde_mensagem_bloqueada(api):
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Verifica que a mensagem de uma decisão incoerente não chega ao cliente.
    """
    api.queue = [decision("C1", "responder")]
    result = runner.invoke(app, COMMAND)
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Resultado da execução do comando.
    """

    assert result.exit_code == 1
    assert UNSAFE_MESSAGE in result.output.replace("\n", " ")
    assert "Prezada" not in result.output


def test_temperatura_padrao_nao_muda(api):
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Verifica que os comandos antigos continuam sem enviar temperatura.
    """
    api.queue = [ContractAnalysis(risks=[])]
    generate_structured([], ContractAnalysis)
    assert api.calls[0]["temperature"] is omit
