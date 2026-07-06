"""Testa a montagem de inputs (segmento -> prompt). Lógica pura, offline."""

import pytest

from copyforge.crew import montar_inputs


def test_monta_inputs_com_dados_do_segmento():
    inputs = montar_inputs(
        segmento="ecommerce_medio",
        produto="Loja XPTO de cosméticos naturais",
        campanha="cart_abandonment",
        contexto_extra="frete grátis até domingo",
    )
    # o "cliente" passado ao crew junta produto + nome do segmento
    assert "Loja XPTO" in inputs["cliente"]
    assert "E-commerce médio" in inputs["cliente"]
    # o perfil do público traz a dor e o tom do segmento
    assert "copy genérica" in inputs["perfil_publico"]
    assert "urgência" in inputs["perfil_publico"]
    # campanha vira o nome legível do template
    assert inputs["campanha"] == "Cart abandonment"
    assert inputs["contexto_extra"] == "frete grátis até domingo"


def test_segmento_invalido_estoura_value_error():
    with pytest.raises(ValueError):
        montar_inputs("segmento_que_nao_existe", "X", "welcome")


def test_campanha_invalida_estoura_value_error():
    with pytest.raises(ValueError):
        montar_inputs("saas_b2b", "X", "campanha_inexistente")
