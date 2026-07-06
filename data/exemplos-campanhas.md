# Exemplos de inputs (pra o Lucas testar rápido)

Casos que a Mariana e o Lucas mais rodavam no Colab. Servem como "fixtures"
manuais e também alimentam os testes em `tests/`.

## 1. Cosméticos — carrinho abandonado
- Segmento: `ecommerce_medio`
- Produto: `Loja XPTO de cosméticos naturais`
- Campanha: `cart_abandonment`
- Contexto extra: `frete grátis acima de R$ 199 até domingo`

## 2. SaaS financeiro — boas-vindas
- Segmento: `saas_b2b`
- Produto: `SaaS de gestão financeira para PMEs`
- Campanha: `welcome`
- Contexto extra: `destacar conciliação bancária automática`

## 3. Agência — win-back
- Segmento: `agencia_marketing`
- Produto: `Cliente final: academia boutique`
- Campanha: `win_back`
- Contexto extra: `oferta de retorno: 1 mês com 30% off`

> Exemplo de saída ESPERADA do copywriter (formato que o parser entende):
>
> ```
> Assunto: Esqueceu algo? Seu carrinho ainda está quentinho 🌿
> Preheader: Frete grátis acima de R$ 199 até domingo
> Corpo: Oi! Vimos que você separou alguns produtos...
> CTA: Voltar ao carrinho
> ```
