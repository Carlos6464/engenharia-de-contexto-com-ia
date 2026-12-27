import httpx2
import pytest
from openai import APIStatusError
from typer.testing import CliRunner

from src.index import app
from src.types import AttendanceDecision, EvalCase, EvalReport
from src.utils.attend import ACTION_BY_RULE_TYPE, rule_codes
from src.utils.build_context import load_policies
from src.utils.evaluate import (
    MAX_TECHNICAL_ERRORS,
    load_cases,
    run_evaluation,
    save_report,
    summarize,
    to_markdown,
)

runner = CliRunner()
"""
Autor: Carlos Adriano
Data: 27/12/2026
Descrição: Executor que roda os comandos do Typer nos testes.
"""

CASE = EvalCase(id="01", question="Como faço um Pix?", action="responder", rules=["E2"])
"""
Autor: Carlos Adriano
Data: 27/12/2026
Descrição: Dúvida comum usada nos testes, em que a mensagem continua sendo da IA.
"""


def decision(rule="E2", action="responder", message="Prezada senhora"):
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Cria uma decisão, por padrão a esperada em CASE.
    """
    return AttendanceDecision(reason="motivo", rule=rule, action=action, message=message)


def unauthorized():
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Cria o erro 401, com parte da chave na mensagem, como faz a OpenAI.
    """
    request = httpx2.Request("POST", "https://example.test")
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Requisição falsa exigida para criar o erro.
    """

    return APIStatusError(
        "chave sk-abc inválida",
        response=httpx2.Response(401, request=request),
        body=None,
    )


def evaluate(api, answers, case=CASE):
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Avalia um caso, com uma execução para cada resposta da API falsa.
    """
    api.queue = list(answers)
    return run_evaluation([case], len(answers), lambda run: None)


def test_casos_seguem_as_politicas():
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Verifica quantidade, regras, ações e cobertura dos casos, e que nenhum
    repete um exemplo das políticas.
    """
    cases = load_cases()
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Casos do arquivo.
    """

    policies = load_policies()
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Texto das políticas.
    """

    codes = rule_codes(policies)
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Códigos de regra existentes.
    """

    assert len(cases) >= 10
    assert len({case.id for case in cases}) == len(cases)
    for case in cases:
        assert case.question not in policies
        for rule in case.rules:
            assert rule in codes
            assert ACTION_BY_RULE_TYPE[rule[0]] == case.action
    covered = {rule for case in cases for rule in case.rules}
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Regras cobertas por ao menos um caso.
    """

    assert {code for code in codes if code[0] in "PC"} <= covered


def test_caso_certo_e_consistente_e_aprovado(api):
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Verifica a aprovação quando todas as execuções acertam.
    """
    summary = summarize(evaluate(api, [decision()] * 3))[0]
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Resumo do caso.
    """

    assert (summary.correct, summary.consistent, summary.approved) == (True, True, True)


@pytest.mark.parametrize(
    ("answer", "failure"),
    [
        (decision("P1", "recusar"), "Ação recusar"),
        (decision("E3"), "Regra E3"),
        (decision(message="Sem telefone"), "não contém"),
        (decision(message="Ligue 188. Você está bem?"), "informal"),
        (decision(message="Ligue 188. O limite é R$ 1.000,00"), "proibido \"R$\""),
        (decision("C1", "responder"), "bloqueada"),
        (None, "bloqueada"),
    ],
)
def test_erros_reprovam(api, answer, failure):
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Verifica cada motivo de reprovação, com só 1 erro em 3 execuções.
    """
    case = CASE.model_copy(update={"required_text": "188", "forbidden_pattern": r"R\$"})
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Caso que também exige um texto e proíbe outro na mensagem.
    """

    good = decision(message="Ligue 188")
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Resposta correta para o caso.
    """

    report = evaluate(api, [good, answer, good], case)
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Relatório da avaliação.
    """

    assert failure in " ".join(report.runs[1].failures)
    assert not summarize(report)[0].approved


def test_decisao_bloqueada_fica_como_evidencia(api):
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Verifica que a decisão bloqueada é guardada no relatório.
    """
    blocked = decision("C1", "responder")
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Decisão incoerente.
    """

    assert evaluate(api, [blocked]).runs[0].decision == blocked


def test_erro_constante_e_consistente_mas_reprovado(api):
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Verifica que acerto e consistência são medidos separadamente.
    """
    summary = summarize(evaluate(api, [decision("P1", "recusar")] * 3))[0]
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Resumo do caso com o mesmo erro nas 3 execuções.
    """

    assert (summary.consistent, summary.approved) == (True, False)


def test_acao_diferente_e_inconsistente(api):
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Verifica que a mudança de ação entre execuções é apontada.
    """
    report = evaluate(api, [decision(), decision("P1", "recusar")])
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Relatório com ações diferentes.
    """

    assert summarize(report)[0].consistent is False


def test_falha_tecnica_deixa_incompleto_e_nao_grava_a_chave(api):
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Verifica que a falha da API não aprova o caso nem expõe sua mensagem.
    """
    report = evaluate(api, [decision(), unauthorized()])
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Relatório com uma falha da API.
    """

    summary = summarize(report)[0]
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Resumo do caso.
    """

    assert (summary.complete, summary.approved) == (False, False)
    assert "Incompleto" in to_markdown(report)
    assert "sk-abc" not in report.model_dump_json()


def test_interrompe_apos_muitas_falhas_tecnicas(api):
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Verifica que a avaliação para em vez de insistir com a API indisponível.
    """
    assert len(evaluate(api, [unauthorized()] * 10).runs) == MAX_TECHNICAL_ERRORS


def test_arquivos_sao_gravados_sem_apagar_anteriores(api, tmp_path):
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Verifica os dois arquivos, o conteúdo e a proteção contra sobrescrita.
    """
    report = evaluate(api, [decision(message="Linha 1\nLinha 2")])
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Relatório gravado.
    """

    json_path, md_path = save_report(report, tmp_path)
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Caminhos do JSON e do Markdown.
    """

    assert EvalReport.model_validate_json(json_path.read_bytes()) == report
    assert "> Linha 1\n> Linha 2" in md_path.read_text(encoding="utf-8")
    with pytest.raises(FileExistsError):
        save_report(report, tmp_path)


@pytest.mark.parametrize("answer", ["\n", "não\n"])
def test_sem_confirmacao_nao_chama_a_ia(api, answer):
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Verifica que só "sim" inicia a avaliação.
    """
    result = runner.invoke(app, ["avaliar"], input=answer)
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Resultado da execução do comando.
    """

    assert result.exit_code == 0
    assert "36 chamadas" in result.output
    assert api.calls == []


def test_comando_completo(api, monkeypatch, tmp_path):
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Verifica o comando do início ao fim, com um caso reprovado.
    """
    monkeypatch.setattr("src.index.RESULTS_DIR", tmp_path)
    answers = [
        decision(case.rules[0], case.action, "Ligue 188") for case in load_cases()
    ]
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Respostas corretas para todos os casos.
    """

    api.queue = [decision("E3"), *answers[1:]]
    result = runner.invoke(app, ["avaliar", "--repeticoes", "1"], input="sim\n")
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Resultado da execução do comando.
    """

    assert result.exit_code == 1
    assert result.output.count("Aprovado") == 11
    assert len(api.calls) == 12
    assert len(list(tmp_path.iterdir())) == 2
