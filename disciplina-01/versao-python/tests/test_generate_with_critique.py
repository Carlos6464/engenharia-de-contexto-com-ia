from src.types import ContractAnalysis, Critique, Risk
from src.utils.generate_with_critique import (
    generate_structured_with_critique,
    generate_with_critique,
)


def test_aprovado_devolve_o_rascunho(api):
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Verifica que um rascunho aprovado é devolvido sem reescrita.
    """
    api.queue = ["rascunho", Critique(approved=True, feedback="")]
    assert generate_with_critique("persona", "pergunta") == "rascunho"
    assert len(api.calls) == 2


def test_critica_ve_pergunta_e_reescrita_mantem_contexto(api):
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Verifica que o crítico recebe o pedido e que a reescrita mantém persona,
    pergunta e rascunho.
    """
    api.queue = ["rascunho", Critique(approved=False, feedback="dê um exemplo"), "final"]
    assert generate_with_critique("persona", "pergunta") == "final"

    critic_input = api.calls[1]["messages"][1]["content"]
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Texto enviado ao crítico.
    """

    assert "persona" in critic_input and "pergunta" in critic_input

    rewrite = api.calls[2]["messages"]
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Mensagens enviadas na reescrita.
    """

    assert [m["content"] for m in rewrite[:3]] == ["persona", "pergunta", "rascunho"]
    assert "dê um exemplo" in rewrite[3]["content"]


def test_reescrita_estruturada_usa_o_mesmo_schema(api):
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Verifica que a reescrita estruturada usa o mesmo schema do rascunho.
    """
    final = ContractAnalysis(risks=[Risk(clause="7.2", risk="high", explanation="x")])
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Análise esperada após a reescrita.
    """

    api.queue = [
        ContractAnalysis(risks=[]),
        Critique(approved=False, feedback="faltou a 7.2"),
        final,
    ]
    assert generate_structured_with_critique("s", "p", ContractAnalysis) == final
    assert api.calls[2]["response_format"] is ContractAnalysis
