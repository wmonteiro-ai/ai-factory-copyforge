"""Orquestração do crew + montagem de prompt + parsing de saída.

Esta é a parte que dá pra TESTAR sem rede. Separei em três responsabilidades:

1. `montar_inputs()`  -> transforma (segmento, produto, campanha) no dict de
   inputs que o crew espera. É só lógica pura.
2. `parsear_saida()`  -> pega o texto cru do email e extrai {subject, body, cta}.
   Também é lógica pura.
3. `GeradorDeCampanha` -> amarra os agentes/tasks no crew de verdade, MAS chama
   o LLM atrás de uma interface fina (`runner`) que dá pra mockar nos testes.

A execução real do crewai fica escondida em `_runner_crewai`. Se o crewai não
estiver instalado, `GeradorDeCampanha` ainda importa e ainda monta prompts; só
quebra (com mensagem clara) se você tentar gerar de verdade sem um runner.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Callable

from . import config
from .agents import CREWAI_DISPONIVEL, construir_agentes

# Um runner é só uma função: recebe os inputs montados e devolve o texto cru.
# Em produção é o crewai; nos testes é um mock que não toca a rede.
Runner = Callable[[dict], str]


# ---------------------------------------------------------------------------
# 1. Montagem de inputs / prompt (lógica pura, testável)
# ---------------------------------------------------------------------------

def montar_inputs(
    segmento: str,
    produto: str,
    campanha: str,
    contexto_extra: str = "",
) -> dict:
    """Monta o dict de inputs do crew a partir do segmento + produto.

    Levanta ValueError se segmento ou campanha forem desconhecidos — melhor
    estourar cedo do que mandar lixo pro LLM e pagar tokens à toa.
    """
    if segmento not in config.SEGMENTOS:
        raise ValueError(
            f"Segmento desconhecido: {segmento!r}. "
            f"Opções: {config.listar_segmentos()}"
        )
    if campanha not in config.TEMPLATES_CAMPANHA:
        raise ValueError(
            f"Campanha desconhecida: {campanha!r}. "
            f"Opções: {config.listar_templates()}"
        )

    seg = config.SEGMENTOS[segmento]
    tpl = config.TEMPLATES_CAMPANHA[campanha]

    # "cliente" é a string que os prompts das tasks (notebook célula 5) usam.
    cliente = f"{produto} (segmento: {seg['nome']})"
    perfil_publico = (
        f"{seg['descricao']} Principal dor: {seg['dor']} "
        f"Tom de voz sugerido: {seg['tom']}"
    )

    return {
        "cliente": cliente,
        "produto": produto,
        "segmento": segmento,
        "segmento_nome": seg["nome"],
        "campanha": tpl["nome"],
        "objetivo_campanha": tpl["objetivo"],
        "perfil_publico": perfil_publico,
        "contexto_extra": contexto_extra.strip(),
    }


# ---------------------------------------------------------------------------
# 2. Parsing da saída -> {subject, body, cta} (lógica pura, testável)
# ---------------------------------------------------------------------------

# Rótulos que o copywriter costuma usar (PT e EN, porque o modelo varia).
_ROTULOS_ASSUNTO = ("assunto", "subject", "título", "titulo")
_ROTULOS_CTA = ("cta", "call to action", "chamada", "botão", "botao")
_ROTULOS_IGNORAR = ("preheader", "pré-header", "pre-header", "preview")


def _casa_rotulo(linha: str, rotulos: tuple[str, ...]) -> str | None:
    """Se a linha começa com 'Rótulo: valor', devolve o valor; senão None."""
    m = re.match(r"^\s*[*_#>\-\s]*([\wÀ-ÿ /]+?)\s*[:：]\s*(.+)$", linha)
    if not m:
        return None
    chave = m.group(1).strip().lower()
    if chave in rotulos:
        return m.group(2).strip(" *_")
    return None


def parsear_saida(texto: str) -> dict:
    """Extrai {subject, body, cta} do texto cru do email.

    É tolerante de propósito: o LLM nem sempre devolve no formato pedido.
    O que não casar com assunto/cta vira corpo. Se nada casar, o corpo é o
    texto inteiro e subject/cta voltam vazios (a UI mostra o aviso).

    DÍVIDA TÉCNICA: parser baseado em regex/heurística. Frágil. O certo seria
    forçar saída estruturada (JSON/function calling) no copywriter.
    """
    if not texto or not texto.strip():
        return {"subject": "", "body": "", "cta": ""}

    subject = ""
    cta = ""
    linhas_corpo: list[str] = []

    for linha in texto.splitlines():
        if not linha.strip():
            linhas_corpo.append("")
            continue

        valor_assunto = _casa_rotulo(linha, _ROTULOS_ASSUNTO)
        if valor_assunto is not None and not subject:
            subject = valor_assunto
            continue

        valor_cta = _casa_rotulo(linha, _ROTULOS_CTA)
        if valor_cta is not None and not cta:
            cta = valor_cta
            continue

        # rótulos que a gente descarta do corpo (preheader etc.)
        if any(_casa_rotulo(linha, (r,)) is not None for r in _ROTULOS_IGNORAR):
            continue

        linhas_corpo.append(linha)

    body = "\n".join(linhas_corpo).strip()
    return {"subject": subject, "body": body, "cta": cta}


# ---------------------------------------------------------------------------
# 3. Geração de campanha (crew real atrás de um runner mockável)
# ---------------------------------------------------------------------------

@dataclass
class ResultadoCampanha:
    """O que a UI recebe de volta."""

    inputs: dict
    bruto: str
    subject: str
    body: str
    cta: str
    # DÍVIDA TÉCNICA: deveria ter tokens/custo aqui. Não tem. Ver README.
    tokens: int | None = None
    custo_usd: float | None = None


def _construir_crew(inputs: dict):  # pragma: no cover - precisa de crewai
    """Monta o Crew de verdade (researcher -> copywriter -> reviewer).

    Migrado do notebook (células 5-6). Só roda se crewai estiver instalado.
    """
    from crewai import Crew, Process, Task  # import tardio de propósito

    agentes = construir_agentes(usar_crewai=True)

    task_research = Task(
        description=(
            "Pesquisar sobre o cliente {cliente} para a campanha {campanha}. "
            "Perfil do público: {perfil_publico}. Objetivo: {objetivo_campanha}. "
            "Contexto extra: {contexto_extra}. "
            "Retornar notas estruturadas: público, dores, gatilhos, linguagem."
        ),
        expected_output=(
            "Documento de pesquisa em markdown com seções: Público, Dores, "
            "Desejos, Linguagem, Referências."
        ),
        agent=agentes["researcher"],
    )
    task_copy = Task(
        description=(
            "Com base na pesquisa, escrever 1 email para a campanha {campanha} "
            "do cliente {cliente}. Devolver com os rótulos exatos: "
            "'Assunto:', 'Corpo:' e 'CTA:'."
        ),
        expected_output="Email com Assunto, Corpo e CTA, em markdown.",
        agent=agentes["copywriter"],
    )
    task_review = Task(
        description=(
            "Revisar a copy, apontar problemas e devolver a versão final "
            "aprovada, mantendo os rótulos 'Assunto:', 'Corpo:' e 'CTA:'."
        ),
        expected_output="Versão final do email + breve relatório de mudanças.",
        agent=agentes["reviewer"],
    )

    # NOTA: a Mariana testou memory=True (Slack 18/dez) mas nunca confirmou que
    # funcionava. Deixei FORA por enquanto pra não pagar backend de memória sem
    # entender. Ver docs/colado-no-slack/mensagem-2025-12-18.md.
    return Crew(
        agents=[agentes["researcher"], agentes["copywriter"], agentes["reviewer"]],
        tasks=[task_research, task_copy, task_review],
        process=Process.sequential,
        verbose=True,
    )


def _runner_crewai(inputs: dict) -> str:  # pragma: no cover - precisa de crewai
    """Runner de produção: roda o crew de verdade e devolve o texto final."""
    crew = _construir_crew(inputs)
    resultado = crew.kickoff(inputs=inputs)
    return str(resultado)


@dataclass
class GeradorDeCampanha:
    """Ponto de entrada usado pela UI.

    `runner` é injetável: em produção fica o `_runner_crewai`; nos testes a
    gente passa um mock que devolve texto fixo (sem rede, sem custo).
    """

    runner: Runner | None = None
    _ultimo_inputs: dict = field(default_factory=dict, repr=False)

    def gerar(
        self,
        segmento: str,
        produto: str,
        campanha: str,
        contexto_extra: str = "",
    ) -> ResultadoCampanha:
        inputs = montar_inputs(segmento, produto, campanha, contexto_extra)
        self._ultimo_inputs = inputs

        runner = self.runner or self._runner_padrao()
        bruto = runner(inputs)
        partes = parsear_saida(bruto)

        return ResultadoCampanha(
            inputs=inputs,
            bruto=bruto,
            subject=partes["subject"],
            body=partes["body"],
            cta=partes["cta"],
        )

    def _runner_padrao(self) -> Runner:
        if not CREWAI_DISPONIVEL:
            raise RuntimeError(
                "Sem crewai instalado e nenhum runner injetado. "
                "Instale crewai (ver requirements.txt) ou passe um runner "
                "de teste para GeradorDeCampanha(runner=...)."
            )
        return _runner_crewai
