from datetime import datetime
from enum import StrEnum
from typing import Literal

from openai.types.chat import ChatCompletionMessageParam
from pydantic import BaseModel, Field

type History = ChatCompletionMessageParam
"""
Autor: Carlos Adriano
Data: 27/12/2026
Descrição: Mensagem da conversa, com "role" (user, system ou assistant) e "content", no
formato definido pelo SDK da OpenAI.
"""


class Persona(StrEnum):
    JURIDICO = "juridico"
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Persona especializada em legislação tributária.
    """

    FINANCEIRO = "financeiro"
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Persona especializada em finanças.
    """

    TECNICO = "tecnico"
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Persona especializada em tecnologia da informação.
    """


class ClientType(StrEnum):
    PF = "pf"
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Cliente pessoa física.
    """

    PJ = "pj"
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Cliente pessoa jurídica.
    """


class LevelOfDetail(StrEnum):
    HIGH = "high"
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Análise detalhada de todas as cláusulas de risco.
    """

    MEDIUM = "medium"
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Análise concisa das principais cláusulas de risco.
    """

    LOW = "low"
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Análise breve, só das cláusulas mais críticas.
    """


# Os modelos abaixo definem o JSON que a OpenAI é obrigada a devolver.


class Critique(BaseModel):
    approved: bool = Field(description="True se a resposta não precisa de melhorias")
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Indica se a resposta foi aprovada e dispensa reescrita.
    """

    feedback: str = Field(description="O que deve ser melhorado, em 1 frase")
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Melhoria sugerida pelo crítico, usada na reescrita.
    """


class Risk(BaseModel):
    clause: str = Field(description="Número e resumo da cláusula")
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Cláusula do contrato em que o risco aparece.
    """

    risk: Literal["high", "medium", "low"]
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Nível do risco: high, medium ou low.
    """

    explanation: str
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Explicação do motivo de a cláusula representar risco.
    """


class ContractAnalysis(BaseModel):
    risks: list[Risk]
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Lista de riscos encontrados no contrato.
    """


class Customer(BaseModel):
    name: str
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Nome do cliente, usado no tratamento formal.
    """

    client_type: ClientType
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Tipo do cliente: pessoa física (pf) ou jurídica (pj).
    """


class Action(StrEnum):
    RESPONDER = "responder"
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Atende a dúvida que está no escopo.
    """

    RECUSAR = "recusar"
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Nega assunto proibido ou fora do escopo.
    """

    ENCAMINHAR = "encaminhar"
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Passa o caso crítico para uma pessoa.
    """


# A ordem dos campos importa: o modelo os gera em sequência, com o motivo primeiro.
class AttendanceDecision(BaseModel):
    reason: str = Field(description="Motivo da decisão, em 1 frase, para uso interno")
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Motivo da decisão, só para a equipe.
    """

    rule: str = Field(description="Código da regra principal (E, P ou C), como C1")
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Código da regra que justifica a ação, só para a equipe.
    """

    action: Action = Field(description="Ação definida pelas políticas")
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Ação escolhida pela IA.
    """

    message: str = Field(
        description=(
            "Mensagem formal ao cliente, sem citar códigos de regras. Ao encaminhar, "
            "informe que o caso exige um atendente humano, sem prometer prazo"
        )
    )
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Texto mostrado ao cliente.
    """


class EvalCase(BaseModel):
    id: str
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Número do caso.
    """

    question: str
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Pergunta enviada à IA.
    """

    action: Action
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Ação esperada.
    """

    rules: list[str]
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Códigos de regra aceitos como justificativa.
    """

    required_text: str | None = None
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Texto que a mensagem ao cliente precisa conter, quando houver.
    """

    forbidden_pattern: str | None = None
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Expressão regular que a mensagem não pode conter, quando houver.
    """


class EvalRun(BaseModel):
    case_id: str
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Número do caso executado.
    """

    attempt: int
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Número da execução do caso, começando em 1.
    """

    decision: AttendanceDecision | None = None
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Decisão da IA, inclusive a bloqueada; vazia se não houve decisão válida.
    """

    failures: list[str] = []
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Motivos de reprovação; lista vazia quando a execução acertou.
    """

    technical_error: str | None = None
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Tipo da falha da API, quando a IA não chegou a responder.
    """


class EvalReport(BaseModel):
    started_at: datetime
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Data e hora de início da avaliação.
    """

    model: str
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Modelo avaliado.
    """

    temperature: float
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Temperatura usada nas chamadas.
    """

    policies_sha256: str
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Resumo SHA-256 que identifica a versão das políticas.
    """

    system_message: str
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Instruções globais e regras exatamente como a IA as recebeu.
    """

    repetitions: int
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Quantidade de execuções pedidas para cada caso.
    """

    cases: list[EvalCase]
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Casos avaliados.
    """

    runs: list[EvalRun]
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Todas as execuções feitas.
    """


class CaseSummary(BaseModel):
    case: EvalCase
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Caso resumido.
    """

    runs: list[EvalRun]
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Execuções do caso.
    """

    complete: bool
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Indica se todas as execuções pedidas tiveram resposta da IA.
    """

    correct: bool
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Indica se todas as execuções acertaram.
    """

    consistent: bool | None
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Indica se a ação foi sempre a mesma; vazio com menos de 2 respostas.
    """

    @property
    def approved(self) -> bool:
        """
        Autor: Carlos Adriano
        Data: 27/12/2026
        Descrição: Diz se o caso passou na checagem automática. A conduta depende de
        revisão humana.
        """
        return self.complete and self.correct and self.consistent is not False
