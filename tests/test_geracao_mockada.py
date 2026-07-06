"""Testa o GeradorDeCampanha com o LLM/crew MOCKADO (runner injetado).

NUNCA chama OpenAI nem precisa do crewai. O runner é uma função fake que
devolve texto fixo, exatamente o ponto de costura que isolei pra testar.
"""

from copyforge.agents import construir_agentes, EspecificacaoAgente
from copyforge.crew import GeradorDeCampanha


def runner_fake(inputs: dict) -> str:
    # devolve algo no formato esperado, ecoando um input pra provar que passou
    return (
        f"Assunto: Oferta para {inputs['produto']}\n"
        "Corpo: Texto gerado de mentira para teste.\n"
        "CTA: Comprar agora"
    )


def test_gerar_com_runner_mockado_nao_toca_a_rede():
    gerador = GeradorDeCampanha(runner=runner_fake)
    resultado = gerador.gerar(
        segmento="ecommerce_medio",
        produto="Loja XPTO",
        campanha="cart_abandonment",
    )
    assert resultado.subject == "Oferta para Loja XPTO"
    assert resultado.cta == "Comprar agora"
    assert "mentira para teste" in resultado.body
    # dívida técnica conhecida: custo/tokens não medidos
    assert resultado.tokens is None
    assert resultado.custo_usd is None


def test_smoke_wiring_dos_agentes_sem_modelo_real():
    # smoke: os 3 agentes são montáveis sem crewai (modo EspecificacaoAgente)
    agentes = construir_agentes(usar_crewai=False)
    assert set(agentes) == {"researcher", "copywriter", "reviewer"}
    assert all(isinstance(a, EspecificacaoAgente) for a in agentes.values())
    # o reviewer é a versão rigorosa "v2" do Slack
    assert "REJEITAR" in agentes["reviewer"].goal
