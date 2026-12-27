<div align="center">

# 🏦 Atendimento Inteligente para Fintech

**Um assistente de IA que segue regras de negócio, recusa o que não pode responder<br>e sabe quando chamar um humano.**

*Micro-Capstone da pós-graduação em IA*

![Status](https://img.shields.io/badge/status-em_desenvolvimento-F59E0B?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)
![OpenAI](https://img.shields.io/badge/OpenAI-gpt--4o--mini-111827?style=for-the-badge)
![Pydantic](https://img.shields.io/badge/Pydantic-2-E92063?style=for-the-badge&logo=pydantic&logoColor=white)
![pytest](https://img.shields.io/badge/pytest-9-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)

[Progresso](#-progresso) •
[Arquitetura](#-arquitetura) •
[Como usar](#-como-usar) •
[Documentação](#-documentação)

</div>

---

> [!IMPORTANT]
> O atendimento com regras está pronto e foi avaliado com a IA real. Em 108 execuções, a
> ação escolhida foi sempre a esperada. As falhas de conduta encontradas e as correções
> estão na [análise de comportamento](docs/analise-de-comportamento.md). Na última
> rodada, a revisão humana aprovou 35 das 36 mensagens.

## 🎯 O desafio

Uma fintech precisa automatizar o atendimento sem abrir mão das suas regras:

| | Regra |
|:---:|---|
| 🚫 | Não dar recomendações financeiras diretas |
| 👔 | Usar linguagem formal |
| 🧭 | Não responder a assuntos fora do escopo |
| 🙋 | Encaminhar casos críticos para atendentes humanos |

## 📊 Progresso

| Bloco | Entrega | Situação |
|---|---|:---:|
| [0001 · Base técnica](docs/adr/0001-base-tecnica.md) | Cliente, streaming, saída estruturada e testes do código | ✅ Concluído |
| [0002 · Políticas](docs/adr/0002-politicas-de-atendimento.md) | [Documento de políticas](docs/politicas.md) | ✅ Concluído |
| [0003 · Contexto](docs/adr/0003-contexto-em-camadas.md) | Modelo reutilizável com regras e dados separados | ✅ Concluído |
| [0004 · Decisão](docs/adr/0004-decisao-do-atendimento.md) | Responder, recusar ou encaminhar | ✅ Concluído |
| [0005 · Avaliação](docs/adr/0005-avaliacao-do-comportamento.md) | [Casos](evals/casos.json), [outputs](evals/resultados/) e [análise](docs/analise-de-comportamento.md) | ✅ Concluído |
| [0006 · Encaminhamento](docs/adr/0006-mensagens-fixas-de-encaminhamento.md) | Mensagens fixas nos casos críticos | ✅ Concluído |

**Critérios de aceitação**

- [x] A IA respeita as regras em todos os testes, com uma ressalva: na última rodada, as 4
      regras da empresa foram respeitadas, mas 1 das 36 mensagens descumpriu uma regra
      adicional do projeto (T6)
- [x] Não responde fora do escopo definido
- [x] Mantém consistência em múltiplas execuções
- [x] Separa claramente regras e dados

## 🧩 Arquitetura

Fluxo do comando `atender`:

```mermaid
flowchart LR
    G["Instruções globais"] --> C["Contexto"]
    R["Regras"] --> C
    U["Dados do usuário"] --> C
    C --> M["Modelo de IA"]
    M --> V{"Decisão coerente?"}
    V -->|"não"| B["Bloquear e indicar um atendente"]
    V -->|"sim"| D{"Ação"}
    D -->|"dentro do escopo"| A["Responder"]
    D -->|"proibido ou fora do escopo"| N["Recusar"]
    D -->|"caso crítico"| H["Encaminhar para humano<br>com texto fixo"]
```

Cada camada tem uma responsabilidade, para que uma regra possa mudar sem afetar as
demais. As instruções globais e as regras vão na mensagem `system`; os dados do usuário
vão delimitados na mensagem `user`. Antes de mostrar a resposta, o código confere se a
regra citada pela IA combina com a ação escolhida. O encaminhamento é simulado e usa
textos fixos, revisados por uma pessoa, no lugar da mensagem da IA.

## ✨ O que já funciona

- 🏦 **Atendimento com regras**: responde, recusa ou encaminha conforme as políticas
- 🧪 **Avaliação automática** de ação, regra, textos proibidos e consistência, com respostas gravadas
- 💬 **Chat no terminal**, com histórico e resposta em streaming
- 🎭 **Personas** jurídica, financeira e técnica
- 🔍 **Autocrítica**, com rascunho, avaliação e reescrita
- 📐 **Saída estruturada** e validada na análise de contratos
- 🧱 **Contexto em camadas**, com regras e dados do usuário separados
- 🔁 **Novas tentativas** automáticas em falhas temporárias

## 🚀 Como usar

**1. Instale e configure**

```bash
uv sync
cp .env.example .env   # depois coloque sua OPENAI_API_KEY
```

**2. Execute**, sempre a partir desta pasta e com `-m`

```bash
# Atendimento da fintech
uv run python -m src.index atender "Não reconheço um Pix" --nome "Ana Souza" --cliente pf
uv run python -m src.index atender "O que é um CDB?" --nome "Ana Souza" --json

# Avaliação com os 12 casos críticos: 36 chamadas, com confirmação antes
uv run python -m src.index avaliar

# Chat (não usa as políticas da fintech)
uv run python -m src.chatbot --persona financeiro
uv run python -m src.chatbot "Responda sempre em uma frase"

# Pergunta única, com autocrítica
uv run python -m src.index perguntar financeiro "O que é fluxo de caixa?"

# Análise de contrato
uv run python -m src.index analisar
uv run python -m src.index analisar contrato.txt --cliente pf --detalhe low --json
```

> [!NOTE]
> Esses comandos chamam a API da OpenAI e consomem créditos.

**3. Teste o código**, sem API nem chave

```bash
uv run pytest
```

<details>
<summary><b>📁 Estrutura do projeto</b></summary>

```
├── docs/
│   ├── adr/                           # decisões de arquitetura
│   ├── politicas.md                   # regras de atendimento
│   ├── mensagens-de-encaminhamento.md # textos fixos dos casos críticos
│   ├── analise-de-comportamento.md    # resultados das avaliações
│   └── guia-de-estudo.md              # conceitos, exercícios e glossários
├── evals/
│   ├── casos.json                     # 12 casos críticos
│   └── resultados/                    # respostas gravadas de cada avaliação
├── src/
│   ├── index.py                       # comandos, personas e prompt de contrato
│   ├── chatbot.py                     # chat no terminal
│   ├── types.py                       # tipos e schemas Pydantic
│   ├── clients/openai.py              # cliente e nome do modelo
│   └── utils/
│       ├── attend.py                  # decisão do atendimento e conferência
│       ├── evaluate.py                # avaliação com a IA real
│       ├── build_context.py           # contexto em três camadas
│       ├── with_retry.py              # novas tentativas
│       ├── stream_response.py         # resposta em streaming
│       └── generate_with_critique.py  # rascunho, crítica e reescrita
├── tests/                             # testes do código, com API simulada
├── AGENTS.md                          # regras do projeto
└── CHANGELOG.md                       # histórico de alterações
```

</details>

## 📚 Documentação

| Documento | Conteúdo |
|---|---|
| 🏛️ [ADRs](docs/adr/README.md) | Decisões de arquitetura, uma por bloco |
| 📜 [Políticas](docs/politicas.md) | O que a IA responde, recusa ou encaminha |
| ✉️ [Mensagens](docs/mensagens-de-encaminhamento.md) | Textos fixos dos casos críticos |
| 🔬 [Análise](docs/analise-de-comportamento.md) | O que a IA acertou, o que falhou e os limites do teste |
| 🎓 [Guia de estudo](docs/guia-de-estudo.md) | Conceitos usados, o que falta e glossários |
| 🕒 [Histórico](CHANGELOG.md) | O que mudou no projeto |
| 📏 [Regras](AGENTS.md) | Padrões de código e processo de trabalho |

---

<div align="center">

Desenvolvido por **Carlos Adriano**

</div>
