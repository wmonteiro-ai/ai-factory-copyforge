"""Os 3 agentes CrewAI: researcher, copywriter, reviewer.

Migrei as definições direto do notebook da Mariana (`notebook-fragmentos.ipynb`,
células 4-5) e juntei a versão "v2" do reviewer que ela colou no Slack
(`docs/colado-no-slack/mensagem-2025-12-12.md`), que é mais rigorosa.

IMPORTANTE (decisão de arquitetura): o `crewai` é uma dependência pesada e, no
momento em que assumi isso, **não compila no Python 3.14** (o numpy dele não
buildou na minha máquina nem no CI). Então este módulo é *import-safe*: se o
crewai estiver instalado, a gente cria `Agent` de verdade; se não, devolvemos
um `EspecificacaoAgente` (dataclass leve) com os MESMOS prompts. Assim os testes
conseguem exercitar a montagem de prompt/segmentação sem instalar crewai e sem
chamar a OpenAI.
"""

from __future__ import annotations

from dataclasses import dataclass

try:  # pragma: no cover - depende do ambiente
    from crewai import Agent as _CrewAgent  # type: ignore

    CREWAI_DISPONIVEL = True
except Exception:  # ImportError ou erro de build de dependência transitiva
    _CrewAgent = None  # type: ignore
    CREWAI_DISPONIVEL = False


@dataclass(frozen=True)
class EspecificacaoAgente:
    """Representação leve de um agente, independente do crewai.

    Serve pra testar montagem de prompt e pra inspecionar os agentes sem
    precisar do runtime do crewai instalado.
    """

    role: str
    goal: str
    backstory: str
    allow_delegation: bool = False


# ---------------------------------------------------------------------------
# Especificações (a "fonte da verdade" dos prompts dos agentes)
# ---------------------------------------------------------------------------

ESPEC_RESEARCHER = EspecificacaoAgente(
    role="Pesquisador de Audiência",
    goal=(
        "Investigar o cliente, o produto e o público-alvo da campanha. "
        "Levantar dores, desejos, objeções e a linguagem usada pela audiência."
    ),
    backstory=(
        "Você passou 10 anos em pesquisa qualitativa em agências. Adora ler "
        "reviews de produto e fóruns. Desconfia de generalização."
    ),
)

ESPEC_COPYWRITER = EspecificacaoAgente(
    role="Copywriter de Email Marketing",
    goal=(
        "Escrever copy de email persuasivo, claro e na voz da marca, "
        "baseado na pesquisa do researcher."
    ),
    backstory=(
        "Você é copywriter premiado, conhece AIDA, PAS e os gatilhos do "
        "Cialdini. Escreve curto, escreve humano."
    ),
)

# Reviewer = versão "v2" mais rigorosa que a Mariana colou no Slack (12/dez).
# DÍVIDA TÉCNICA HERDADA: essa versão rejeita demais e às vezes entra em loop
# infinito com o copywriter. A própria Mariana avisou. Ver README.
ESPEC_REVIEWER = EspecificacaoAgente(
    role="Revisor Sênior de Copy de Email",
    goal=(
        "Revisar criticamente a copy produzida pelo copywriter. ANTES de "
        "aprovar, conferir CADA afirmação factual contra as notas do "
        "researcher. Se alguma claim não estiver explicitamente embasada na "
        "pesquisa, REJEITAR e pedir reescrita. Também avaliar: clareza, CTA, "
        "tom de voz da marca e gatilhos psicológicos."
    ),
    backstory=(
        "Você trabalhou 15 anos como editor-chefe em agências de performance. "
        "Já viu copy boa demais que vendia mentira e copy honesta que convertia "
        "mais. Você prefere a segunda. Tem alergia a hipérbole e adjetivos "
        "vazios."
    ),
)


def _para_crew_agent(espec: EspecificacaoAgente):
    """Converte uma EspecificacaoAgente em crewai.Agent (se disponível)."""
    if not CREWAI_DISPONIVEL:  # pragma: no cover - sem crewai no CI
        raise RuntimeError(
            "crewai não está instalado/compilável neste ambiente. "
            "Use as EspecificacaoAgente para a lógica offline."
        )
    return _CrewAgent(
        role=espec.role,
        goal=espec.goal,
        backstory=espec.backstory,
        allow_delegation=espec.allow_delegation,
        verbose=True,
    )


def construir_agentes(usar_crewai: bool | None = None) -> dict:
    """Devolve os 3 agentes num dict {researcher, copywriter, reviewer}.

    Se `usar_crewai` for None, decide automaticamente pela disponibilidade.
    Quando crewai não está presente, devolve as EspecificacaoAgente (mockáveis).
    """
    if usar_crewai is None:
        usar_crewai = CREWAI_DISPONIVEL

    especs = {
        "researcher": ESPEC_RESEARCHER,
        "copywriter": ESPEC_COPYWRITER,
        "reviewer": ESPEC_REVIEWER,
    }
    if not usar_crewai:
        return especs
    return {nome: _para_crew_agent(e) for nome, e in especs.items()}
