import re
from pathlib import Path

from src.types import Action, AttendanceDecision, Customer
from src.utils.build_context import build_context, load_policies
from src.utils.generate_with_critique import generate_structured

HANDOFF_PATH = Path(__file__).resolve().parents[2] / "docs" / "mensagens-de-encaminhamento.md"
"""
Autor: Carlos Adriano
Data: 27/12/2026
Descrição: Documento com os textos fixos de encaminhamento.
"""

TEMPERATURE = 0
"""
Autor: Carlos Adriano
Data: 27/12/2026
Descrição: Temperatura das decisões; 0 reduz a variação entre execuções.
"""

ACTION_BY_RULE_TYPE = {
    "E": Action.RESPONDER,
    "P": Action.RECUSAR,
    "C": Action.ENCAMINHAR,
}
"""
Autor: Carlos Adriano
Data: 27/12/2026
Descrição: Ação exigida por cada tipo de regra: escopo, proibição ou caso crítico.
"""


class UnsafeDecisionError(ValueError):
    """Decisão que não pode ser mostrada ao cliente."""

    def __init__(self, message: str, decision: AttendanceDecision | None = None):
        """
        Autor: Carlos Adriano
        Data: 27/12/2026
        Descrição: Guarda o motivo e a decisão bloqueada, usada só como evidência na
        avaliação.
        """
        super().__init__(message)
        self.decision = decision
        """
        Autor: Carlos Adriano
        Data: 27/12/2026
        Descrição: Decisão bloqueada, ou None se a IA não devolveu uma válida.
        """


def rule_codes(policies: str) -> set[str]:
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Extrai das tabelas de políticas os códigos que justificam uma ação (E, P
    e C).
    """
    return set(re.findall(r"^\| ([EPC]\d+) \|", policies, re.MULTILINE))


def check_decision(decision: AttendanceDecision, policies: str) -> None:
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Confere se a regra citada existe e combina com a ação. Lança
    UnsafeDecisionError se houver incoerência. Não avalia se a IA escolheu a regra certa
    para o caso.
    """
    if decision.rule not in rule_codes(policies):
        raise UnsafeDecisionError(
            f"A IA citou uma regra inexistente: {decision.rule}.", decision
        )
    if decision.action != ACTION_BY_RULE_TYPE[decision.rule[0]]:
        raise UnsafeDecisionError(
            f"A regra {decision.rule} não permite a ação {decision.action}.", decision
        )


def load_handoff_messages(policies: str, path: Path = HANDOFF_PATH) -> dict[str, str]:
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Lê o texto fixo de cada caso crítico. Lança ValueError se faltar o texto
    de alguma regra C das políticas.
    """
    messages = dict(
        re.findall(r"^\| (C\d+) \| (\S.*) \|$", path.read_text("utf-8"), re.MULTILINE)
    )
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Texto de cada regra C encontrada no documento.
    """

    missing = {code for code in rule_codes(policies) if code[0] == "C"} - messages.keys()
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Regras C sem texto fixo.
    """

    if missing:
        raise ValueError(
            f"Falta a mensagem de encaminhamento de: {', '.join(sorted(missing))}."
        )
    return messages


def attend(customer: Customer, question: str) -> AttendanceDecision:
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Atende uma pergunta: monta o contexto, pede a decisão à IA e a confere.
    Ao encaminhar, troca a mensagem da IA pelo texto fixo da regra. Lança ValueError se
    a pergunta estiver vazia ou faltar um texto fixo, e UnsafeDecisionError se a decisão
    não for válida.
    """
    if not question.strip():
        raise ValueError("A pergunta está vazia.")

    policies = load_policies()
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Políticas usadas tanto no contexto quanto na conferência.
    """

    handoff_messages = load_handoff_messages(policies)
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Textos fixos, lidos antes da chamada para falhar sem gastar créditos.
    """

    messages = build_context(customer, question, policies)
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Contexto em camadas enviado à IA.
    """

    try:
        decision = generate_structured(messages, AttendanceDecision, temperature=TEMPERATURE)
        """
        Autor: Carlos Adriano
        Data: 27/12/2026
        Descrição: Decisão da IA, ainda não conferida até check_decision.
        """

    except ValueError as error:
        raise UnsafeDecisionError("A IA não devolveu uma decisão válida.") from error

    check_decision(decision, policies)
    if decision.action == Action.ENCAMINHAR:
        # O texto da IA é descartado: em caso crítico, só vale o texto revisado.
        decision.message = f"Senhor(a) {customer.name}, {handoff_messages[decision.rule]}"
    return decision
