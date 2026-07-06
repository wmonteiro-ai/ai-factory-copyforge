"""UI Streamlit do CopyForge — pra o Lucas (CS) parar de abrir o Colab.

Roda com:  streamlit run copyforge/app.py

Fluxo: escolhe segmento + produto + tipo de campanha -> clica "Gerar" ->
roda o crew (researcher -> copywriter -> reviewer) -> mostra assunto/corpo/CTA.

DÍVIDA TÉCNICA (ver README, seção "Dívida técnica herdada"):
- Sem persistência: o histórico vive só em st.session_state, some no F5.
- Sem autenticação: qualquer pessoa com a URL vê tudo. Cliente não devia ver
  campanha de outro cliente.
- Sem tracking de custo/token: o orçamento é US$ 80/mês e a gente roda às
  cegas. Crítico.
"""

from __future__ import annotations

import os

import streamlit as st

from copyforge import config
from copyforge.agents import CREWAI_DISPONIVEL
from copyforge.crew import GeradorDeCampanha


def _formatar_label(d: dict, chave: str) -> str:
    return d[chave]["nome"]


def main() -> None:
    st.set_page_config(page_title="CopyForge", page_icon="✉️")
    st.title("✉️ CopyForge — Gerador de Campanhas")
    st.caption("Escolha o segmento e o produto. A IA escreve o email.")

    # Aviso honesto de ambiente. Sem crewai instalado, a geração real não roda.
    if not CREWAI_DISPONIVEL:
        st.warning(
            "⚠️ `crewai` não está instalado neste ambiente, então a geração "
            "real está desativada. A UI e a montagem de prompt funcionam; "
            "instale o crewai (ver requirements.txt) pra gerar de verdade."
        )

    if not os.environ.get("OPENAI_API_KEY"):
        st.info("Defina OPENAI_API_KEY no `.env` antes de gerar.")

    # histórico só em memória (DÍVIDA: sem DB, some ao recarregar)
    if "historico" not in st.session_state:
        st.session_state.historico = []

    with st.form("gerar_campanha"):
        segmento = st.selectbox(
            "Segmento do cliente",
            options=config.listar_segmentos(),
            format_func=lambda k: _formatar_label(config.SEGMENTOS, k),
        )
        produto = st.text_input(
            "Produto / cliente",
            placeholder="Ex: Loja XPTO de cosméticos naturais",
        )
        campanha = st.selectbox(
            "Tipo de campanha",
            options=config.listar_templates(),
            format_func=lambda k: _formatar_label(config.TEMPLATES_CAMPANHA, k),
        )
        contexto_extra = st.text_area(
            "Contexto extra (opcional)",
            placeholder="Promoção, prazo, tom específico...",
        )
        enviar = st.form_submit_button("Gerar campanha")

    if enviar:
        if not produto.strip():
            st.error("Preencha o produto / cliente.")
            return
        gerador = GeradorDeCampanha()  # runner padrão = crewai (se houver)
        try:
            with st.spinner("Os 3 agentes estão trabalhando..."):
                resultado = gerador.gerar(segmento, produto, campanha, contexto_extra)
        except RuntimeError as e:
            st.error(str(e))
            return

        st.session_state.historico.insert(0, resultado)

    for r in st.session_state.historico:
        st.markdown("---")
        st.markdown(f"**Assunto:** {r.subject or '_(não detectado)_'}")
        st.markdown(r.body or "_(corpo vazio)_")
        st.markdown(f"**CTA:** {r.cta or '_(não detectado)_'}")
        if r.tokens is None:
            st.caption("Tokens/custo: não medido (dívida técnica conhecida).")


if __name__ == "__main__":
    main()
