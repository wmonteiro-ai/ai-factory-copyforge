# CopyForge — gerador multi-agente de campanhas de email

Oi. Aqui é o Bruno, primeira contratação técnica da CopyForge. Esse repositório era,
até semana passada, um notebook do Colab da Mariana (fundadora, não-técnica) +
código colado em mensagens do Slack + uma página no Notion. **Não existia Git,
não existia estrutura de pastas, não existia teste, não existia UI fora do
Colab.** Literalmente o Lucas (Customer Success) abria o Colab, editava a
célula 7, rodava tudo e copiava o resultado na mão, até 50 vezes por dia.

O que eu fiz nesse primeiro mergulho: peguei tudo que estava espalhado (ver
`docs/`) e transformei num **pacote Python rodável**. Ainda está longe de
produção — é de propósito, tem dívida técnica documentada lá embaixo. Mas agora
dá pra rodar, testar e evoluir sem depender da memória da Mariana.

## O que é

Um crew **CrewAI com 3 agentes** que gera uma campanha de email
(assunto + corpo + CTA) personalizada por segmento de cliente:

- **researcher** — pesquisa público, dores, gatilhos, linguagem;
- **copywriter** — escreve a copy a partir da pesquisa;
- **reviewer** — critica e refina (versão "v2" rigorosa que a Mariana colou no
  Slack — e que é instável, ver dívida técnica).

Em cima do crew tem uma **UI Streamlit** pra o Lucas: escolhe segmento +
produto + tipo de campanha, clica "Gerar", lê o resultado.

## Estrutura

```
copyforge/
  __init__.py
  config.py     # segmentos (personas), templates de campanha, modelo LLM
  agents.py     # os 3 agentes (import-safe: funciona com ou sem crewai)
  crew.py       # montagem de inputs + parsing de saída + orquestração
  app.py        # UI Streamlit
data/
  exemplos-campanhas.md   # inputs de exemplo / fixtures
docs/           # o caos herdado (notebook, Slack, Notion, notas da Mariana)
tests/          # pytest, 100% offline (LLM mockado)
```

## Como rodar

> Pré-requisito chato: **o `crewai` não compila no Python 3.14** hoje (o numpy
> dele quebra no build). Pra GERAR de verdade, use **Python 3.11 ou 3.12**. Os
> TESTES e a montagem de prompt rodam em qualquer versão (não dependem do
> crewai instalado) — ver seção de testes.

1. Crie e ative um virtualenv (Python 3.11/3.12 pra geração real).
2. `pip install -r requirements.txt`
3. Copie `.env.example` para `.env` e preencha `OPENAI_API_KEY`.
4. `streamlit run copyforge/app.py`

Deve abrir no navegador. Sem crewai instalado, a UI abre e monta prompt, mas
mostra um aviso e não gera (é esperado).

## Modelo / custo

Uso um GPT pequeno/econômico (escolha da Mariana, é barato — orçamento é US$ 80/mês).
Alternativa viável: um modelo Claude pequeno (Anthropic), parecido em preço e costuma
respeitar melhor o formato de saída. Trocar exige ajuste no `crew.py`.

## Testes

Os testes são **offline de propósito**: o LLM/crew é mockado via um *runner*
injetável (`GeradorDeCampanha(runner=...)`), então nada de rede, nada de custo,
e não precisa do crewai instalado.

```
pip install pytest
pytest -q
```

Cobrem: montagem de inputs (segmento → prompt), parsing da saída em
`{subject, body, cta}`, geração com runner mockado e um smoke test do wiring
dos 3 agentes sem modelo real.

## Dívida técnica herdada

Coisas que eu **deixei quebradas de propósito** (ou que já vieram assim) e que
são o trabalho das próximas semanas. Não conserte achando que é descuido:

1. **Sem persistência / banco.** O histórico de campanhas vive só em
   `st.session_state`. Recarregou a página, perdeu tudo. Precisa de SQLite/
   Supabase guardando inputs, outputs dos 3 agentes, timestamp.
2. **Sem autenticação.** Qualquer um com a URL vê tudo. Quando abrir pros
   clientes-piloto, cada cliente só pode ver as próprias campanhas. Hoje não há
   nenhuma noção de "dono".
3. **Sem tracking de custo/token (crítico).** Orçamento é US$ 80/mês e a gente
   roda às cegas — a Mariana só vê o total no fim do mês e leva susto. Algumas
   campanhas custam R$ 0,30, outras R$ 2,50, e ninguém sabe por quê. Sem
   instrumentação por agente/step (Langfuse seria o caminho), não dá pra
   controlar.
4. **Reviewer instável.** A versão rigorosa (Slack 12/dez) rejeita demais e
   entra em loop com o copywriter; e mesmo assim já deixou passar fato inventado
   pelo researcher ("20 anos de mercado" pra cliente com 4). Falta separar
   checagem factual de polimento e ter critério fixo de parada.
5. **Sem deploy / observabilidade.** Roda só na máquina local. Sem logging, sem
   métricas, sem URL pública com login. Se o crew trava no meio (timeout/rate
   limit), perde o trabalho parcial do researcher.
6. **Segredos crus.** A `OPENAI_API_KEY` é lida direto de `os.environ`, sem
   validação nem secret manager. Em deploy, usar os secrets da plataforma.

## TODO (curto prazo)

- [ ] confirmar se `memory=True` no crew (experimento do Slack 18/dez) faz algo
- [ ] forçar saída estruturada (JSON) no copywriter pra o parser parar de ser
      heurística frágil
- [ ] decidir sobre integração com HubSpot (tem cliente pedindo)
- [ ] métrica de satisfação (nota 1-5 / "usei como veio") pro pitch seed

— Bruno (primeiro dev)
