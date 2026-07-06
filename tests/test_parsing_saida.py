"""Testa o parsing da saída crua do LLM em {subject, body, cta}. Offline."""

from copyforge.crew import parsear_saida


def test_parseia_formato_com_rotulos():
    bruto = (
        "Assunto: Esqueceu algo? 🌿\n"
        "Preheader: Frete grátis até domingo\n"
        "Corpo: Oi! Vimos que você separou alguns produtos.\n"
        "Eles ainda estão te esperando.\n"
        "CTA: Voltar ao carrinho\n"
    )
    out = parsear_saida(bruto)
    assert out["subject"] == "Esqueceu algo? 🌿"
    assert out["cta"] == "Voltar ao carrinho"
    # preheader é descartado do corpo; o resto do corpo permanece
    assert "Vimos que você separou" in out["body"]
    assert "Frete grátis" not in out["body"]


def test_parseia_rotulos_em_ingles():
    bruto = "Subject: Welcome aboard\n\nGreat to have you.\n\nCTA: Get started"
    out = parsear_saida(bruto)
    assert out["subject"] == "Welcome aboard"
    assert out["cta"] == "Get started"


def test_texto_sem_rotulos_vira_corpo():
    bruto = "Só um texto solto sem nenhum rótulo reconhecível."
    out = parsear_saida(bruto)
    assert out["subject"] == ""
    assert out["cta"] == ""
    assert out["body"] == bruto


def test_texto_vazio_devolve_dict_vazio():
    out = parsear_saida("   ")
    assert out == {"subject": "", "body": "", "cta": ""}
