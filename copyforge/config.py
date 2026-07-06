"""Configuração do CopyForge: segmentos, templates e modelo.

Separei os "dados" (personas, templates, prompts) do código, como a lista
`docs/o-que-precisa-organizar.md` (item 1) pediu. Veio tudo da página do
Notion (`docs/notion-link.md`) e das notas da Mariana.

TODO (herdado): isso aqui devia virar YAML/JSON editável pelo time de CS sem
mexer em Python. Por enquanto é dict hardcoded mesmo.
"""

from __future__ import annotations

# ---------------------------------------------------------------------------
# Modelo / LLM
# ---------------------------------------------------------------------------
# Mariana usava um GPT pequeno no Colab porque é barato (orçamento US$ 80/mês).
# Alternativa: um modelo Claude pequeno (Anthropic) — parecido em preço, costuma seguir
# instrução de formato melhor. Trocar exige ajustar a integração no crew.py.
MODELO_LLM = "gpt-5.4-mini"
MODELO_LLM_ALTERNATIVO = "claude-haiku-4-5"
TEMPERATURA = 0.4  # chute da Mariana; ninguém calibrou isso ainda

# ---------------------------------------------------------------------------
# Segmentos / personas de cliente (do Notion — "Personas de cliente (3)")
# ---------------------------------------------------------------------------
SEGMENTOS: dict[str, dict] = {
    "ecommerce_medio": {
        "nome": "E-commerce médio",
        "descricao": (
            "Loja online com 10k-100k contatos, manda 2-4 campanhas por semana, "
            "time de marketing enxuto (1-2 pessoas)."
        ),
        "dor": "copy genérica saída do template padrão, que não converte.",
        "tom": "próximo, direto, com senso de urgência honesto.",
    },
    "saas_b2b": {
        "nome": "SaaS B2B",
        "descricao": (
            "Produto SaaS com emails de onboarding e lifecycle, time de growth."
        ),
        "dor": "copy técnica demais (engenheiro escrevendo) que não converte.",
        "tom": "consultivo, claro, foco em valor/resultado e não em features.",
    },
    "agencia_marketing": {
        "nome": "Agência de marketing",
        "descricao": (
            "Agência que atende vários clientes e precisa de copy customizada "
            "em escala."
        ),
        "dor": "o tempo do copywriter humano não escala.",
        "tom": "versátil; adaptar à marca final do cliente da agência.",
    },
}

# ---------------------------------------------------------------------------
# Templates de campanha (do Notion — "Templates de campanha (5)")
# ---------------------------------------------------------------------------
TEMPLATES_CAMPANHA: dict[str, dict] = {
    "welcome": {
        "nome": "Welcome series (email 1)",
        "objetivo": "dar boas-vindas, ativar o usuário e criar primeira ação.",
    },
    "cart_abandonment": {
        "nome": "Cart abandonment",
        "objetivo": "recuperar carrinho abandonado sem soar desesperado.",
    },
    "win_back": {
        "nome": "Win-back (inativo 60+ dias)",
        "objetivo": "reativar cliente inativo há mais de 60 dias.",
    },
    "pos_compra": {
        "nome": "Pós-compra / upsell",
        "objetivo": "agradecer a compra e oferecer upsell relevante.",
    },
    "newsletter": {
        "nome": "Newsletter editorial mensal",
        "objetivo": "entregar conteúdo editorial e manter relacionamento.",
    },
}


def listar_segmentos() -> list[str]:
    """Chaves de segmento disponíveis (pra popular o selectbox da UI)."""
    return list(SEGMENTOS.keys())


def listar_templates() -> list[str]:
    """Chaves de template de campanha disponíveis."""
    return list(TEMPLATES_CAMPANHA.keys())
