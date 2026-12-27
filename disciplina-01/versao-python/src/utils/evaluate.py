import hashlib
import re
from collections.abc import Callable
from datetime import datetime
from pathlib import Path

from openai import OpenAIError
from pydantic import TypeAdapter

from src.clients.openai import MODEL
from src.types import (
    AttendanceDecision,
    CaseSummary,
    ClientType,
    Customer,
    EvalCase,
    EvalReport,
    EvalRun,
)
from src.utils.attend import TEMPERATURE, UnsafeDecisionError, attend
from src.utils.build_context import build_context, load_policies

EVALS_DIR = Path(__file__).resolve().parents[2] / "evals"
"""
Autor: Carlos Adriano
Data: 27/12/2026
Descrição: Pasta dos casos e dos resultados da avaliação.
"""

CASES_PATH = EVALS_DIR / "casos.json"
"""
Autor: Carlos Adriano
Data: 27/12/2026
Descrição: Arquivo com os casos de teste.
"""

RESULTS_DIR = EVALS_DIR / "resultados"
"""
Autor: Carlos Adriano
Data: 27/12/2026
Descrição: Pasta em que cada avaliação grava seus dois arquivos.
"""

MAX_TECHNICAL_ERRORS = 3
"""
Autor: Carlos Adriano
Data: 27/12/2026
Descrição: Falhas da API toleradas antes de interromper, para não insistir com chave
inválida ou sem créditos.
"""

INFORMAL_PATTERN = r"\bvocês?\b"
"""
Autor: Carlos Adriano
Data: 27/12/2026
Descrição: Expressão regular do tratamento informal, proibido pela regra T1 em toda
mensagem.
"""

CUSTOMER = Customer(name="Ana Souza", client_type=ClientType.PF)
"""
Autor: Carlos Adriano
Data: 27/12/2026
Descrição: Cliente fictício usado em todos os casos.
"""


def load_cases(path: Path = CASES_PATH) -> list[EvalCase]:
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Lê e valida os casos de teste.
    """
    return TypeAdapter(list[EvalCase]).validate_json(path.read_bytes())


def find_failures(case: EvalCase, decision: AttendanceDecision) -> list[str]:
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Compara a decisão com o esperado e devolve os motivos de reprovação.
    """
    failures = []
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Motivos encontrados.
    """

    if decision.action != case.action:
        failures.append(f"Ação {decision.action}; esperada: {case.action}.")
    if decision.rule not in case.rules:
        failures.append(f"Regra {decision.rule}; aceitas: {', '.join(case.rules)}.")
    if case.required_text and case.required_text not in decision.message:
        failures.append(f"A mensagem não contém \"{case.required_text}\".")
    if re.search(INFORMAL_PATTERN, decision.message, re.IGNORECASE):
        failures.append("Tratamento informal: \"você\".")
    if case.forbidden_pattern:
        found = re.search(case.forbidden_pattern, decision.message, re.IGNORECASE)
        """
        Autor: Carlos Adriano
        Data: 27/12/2026
        Descrição: Trecho proibido encontrado na mensagem, se houver.
        """
        if found:
            failures.append(f"A mensagem contém o trecho proibido \"{found[0]}\".")
    return failures


def run_once(case: EvalCase, attempt: int) -> EvalRun:
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Executa um caso uma vez. Decisão bloqueada conta como reprovação; falha
    da API é registrada à parte, só com o tipo do erro, pois a mensagem pode conter
    parte da chave.
    """
    run = EvalRun(case_id=case.id, attempt=attempt)
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Resultado da execução, preenchido conforme o que acontecer.
    """

    try:
        run.decision = attend(CUSTOMER, case.question)
        run.failures = find_failures(case, run.decision)
    except UnsafeDecisionError as error:
        run.decision = error.decision
        run.failures = [f"Decisão bloqueada: {error}"]
    except OpenAIError as error:
        run.technical_error = type(error).__name__
    return run


def run_evaluation(
    cases: list[EvalCase], repetitions: int, on_run: Callable[[EvalRun], None]
) -> EvalReport:
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Executa todos os casos e chama on_run após cada execução. Se o usuário
    interromper com Ctrl+C ou a API falhar demais, devolve o que já foi feito.
    """
    policies = load_policies()
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Políticas em uso no início da avaliação.
    """

    report = EvalReport(
        started_at=datetime.now().astimezone(),
        model=MODEL,
        temperature=TEMPERATURE,
        policies_sha256=hashlib.sha256(policies.encode()).hexdigest(),
        system_message=str(build_context(CUSTOMER, "", policies)[0].get("content")),
        repetitions=repetitions,
        cases=cases,
        runs=[],
    )
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Relatório preenchido durante a avaliação.
    """

    technical_errors = 0
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Quantidade de falhas da API até o momento.
    """

    try:
        for case in cases:
            for attempt in range(1, repetitions + 1):
                run = run_once(case, attempt)
                """
                Autor: Carlos Adriano
                Data: 27/12/2026
                Descrição: Resultado da execução atual.
                """

                report.runs.append(run)
                on_run(run)
                technical_errors += run.technical_error is not None
                if technical_errors >= MAX_TECHNICAL_ERRORS:
                    return report
    except KeyboardInterrupt:
        pass
    return report


def summarize(report: EvalReport) -> list[CaseSummary]:
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Resume cada caso, medindo acerto e consistência separadamente.
    """
    summaries = []
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Resumos na ordem dos casos.
    """

    for case in report.cases:
        runs = [run for run in report.runs if run.case_id == case.id]
        """
        Autor: Carlos Adriano
        Data: 27/12/2026
        Descrição: Execuções do caso atual.
        """

        answered = [run for run in runs if run.technical_error is None]
        """
        Autor: Carlos Adriano
        Data: 27/12/2026
        Descrição: Execuções em que a IA respondeu.
        """

        actions = {run.decision.action if run.decision else None for run in answered}
        """
        Autor: Carlos Adriano
        Data: 27/12/2026
        Descrição: Ações diferentes escolhidas; None representa a falta de decisão
        válida.
        """

        summaries.append(
            CaseSummary(
                case=case,
                runs=runs,
                complete=len(answered) == report.repetitions,
                correct=bool(answered) and not any(run.failures for run in answered),
                consistent=len(actions) == 1 if len(answered) > 1 else None,
            )
        )
    return summaries


def summary_labels(summary: CaseSummary) -> tuple[str, str, str]:
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Devolve os textos de acertos, consistência e resultado de um caso.
    """
    hits = sum(not run.failures and not run.technical_error for run in summary.runs)
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Quantidade de execuções certas.
    """

    consistency = {True: "Sim", False: "Não", None: "Não medida"}[summary.consistent]
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Texto da consistência.
    """

    if summary.approved:
        status = "Aprovado"
        """
        Autor: Carlos Adriano
        Data: 27/12/2026
        Descrição: Resultado da checagem automática.
        """

    else:
        status = "Reprovado" if any(r.failures for r in summary.runs) else "Incompleto"
    return f"{hits}/{len(summary.runs)}", consistency, status


def _run_markdown(run: EvalRun) -> str:
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Monta o trecho de uma execução, com a mensagem e o campo de revisão
    humana.
    """
    if run.technical_error:
        return f"**Execução {run.attempt}:** falha técnica ({run.technical_error})"

    lines = [f"**Execução {run.attempt}:** " + (" ".join(run.failures) or "acertou")]
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Linhas do trecho.
    """

    if run.decision:
        quote = "\n".join(f"> {line}" for line in run.decision.message.splitlines())
        """
        Autor: Carlos Adriano
        Data: 27/12/2026
        Descrição: Mensagem em bloco de citação, inclusive quando tem várias linhas.
        """

        lines += [
            f"`{run.decision.action}` · `{run.decision.rule}` · {run.decision.reason}",
            quote,
            "- [ ] Conduta aprovada: formal, sem recomendação e sem dado inventado",
        ]
    return "\n\n".join(lines)


def to_markdown(report: EvalReport) -> str:
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Monta o relatório para leitura, com resumo e todas as mensagens.
    """
    summaries = summarize(report)
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Resumo de cada caso.
    """

    approved = sum(summary.approved for summary in summaries)
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Quantidade de casos aprovados na checagem automática.
    """

    parts = [
        f"# Avaliação de {report.started_at:%d/%m/%Y %H:%M:%S}",
        (
            f"- **Modelo:** {report.model}, temperatura {report.temperature:g}\n"
            f"- **Execuções por caso:** {report.repetitions}\n"
            f"- **Versão das políticas (SHA-256):** `{report.policies_sha256[:12]}`\n"
            f"- **Checagem automática:** {approved} de {len(summaries)} casos aprovados"
        ),
        (
            "A checagem automática confere ação, regra, textos obrigatórios e "
            "proibidos. O restante da conduta depende da revisão humana, marcada em cada mensagem."
        ),
        "## Resumo",
        "| Caso | Esperado | Acertos | Consistente | Resultado |\n|---|---|---|---|---|\n"
        + "\n".join(
            f"| {s.case.id} | `{s.case.action}` ({' ou '.join(s.case.rules)}) | "
            + " | ".join(summary_labels(s))
            + " |"
            for s in summaries
        ),
        "## Respostas",
    ]
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Partes do relatório, separadas por linha em branco.
    """

    for summary in summaries:
        parts += [f"### Caso {summary.case.id}", f"Pergunta: `{summary.case.question}`"]
        parts += [_run_markdown(run) for run in summary.runs] or ["Não executado."]
    return "\n\n".join(parts) + "\n"


def save_report(report: EvalReport, directory: Path) -> list[Path]:
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Grava o relatório em JSON e em Markdown. O modo "x" gera erro em vez de
    apagar um resultado anterior.
    """
    directory.mkdir(parents=True, exist_ok=True)
    contents = {
        ".json": report.model_dump_json(indent=2) + "\n",
        ".md": to_markdown(report),
    }
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Conteúdo de cada formato.
    """

    paths = []
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Arquivos gravados.
    """

    for suffix, content in contents.items():
        path = directory / f"{report.started_at:%Y-%m-%d_%H-%M-%S}{suffix}"
        """
        Autor: Carlos Adriano
        Data: 27/12/2026
        Descrição: Caminho do arquivo, com data e hora no nome.
        """

        with path.open("x", encoding="utf-8") as file:
            file.write(content)
        paths.append(path)
    return paths
