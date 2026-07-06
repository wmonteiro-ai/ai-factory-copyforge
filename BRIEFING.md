# Briefing — CopyForge

> Escrito por **Mariana Costa**, fundadora e CEO da CopyForge.
> Para: novo(a) fundador(a) técnico(a) — primeiro hire de engenharia.

Oi! Que bom que você topou. Vou te contar onde a gente está, com sinceridade total — porque, como você vai ver rápido, eu não sou técnica e provavelmente vou usar palavras erradas para coisas certas (e vice-versa). Me corrige sempre.

## Quem somos

A **CopyForge** é uma startup pré-seed com a missão de **transformar campanhas de email em copy que de fato converte, usando agentes de IA**. Hoje somos **12 pessoas** (vendas, CS, design, eu, e um estagiário de marketing) e atendemos **80 clientes B2B** — principalmente e-commerces médios e SaaS brasileiros que mandam newsletters e campanhas transacionais.

Nosso diferencial é o sistema **multi-agente**: três agentes CrewAI conversando entre si — um **researcher** (que pesquisa o público e o produto), um **copywriter** (que escreve) e um **reviewer** (que critica e refina). Isso saiu de um experimento meu no Colab num domingo à noite e, surpreendentemente, funcionou melhor que GPT puro.

## Sua função

Você é o(a) **primeiro(a) hire técnico(a)**. Não tem ninguém de tecnologia aqui dentro além de você. Isso quer dizer que você vai:

- Decidir stack (eu mencionei Python + Gradio/Streamlit, ou Make + SaaS — você escolhe);
- Organizar **tudo o que existe hoje** (te aviso: é caos);
- Construir o que ainda não existe.

## Estado atual (seja paciente)

- Um **notebook Colab** com os 3 agentes CrewAI rodando — mas só eu sei abrir;
- **Código colado em mensagens do Slack** quando eu testava variações (sério, é assim);
- Uma **página no Notion** com ideias, personas e templates;
- **Não existe repositório Git formal**. Não existe deploy. Não existe UI;
- O **Lucas, do Customer Success**, está rodando o Colab manualmente até 50 vezes por dia para clientes — não escala.

## Expectativas em 12 semanas

1. **UI usável pelo Lucas** (e depois pelos clientes) — não precisa ser linda, precisa funcionar;
2. **URL pública com login** — para clientes-piloto;
3. **Métricas de uso** — quantas campanhas, custo por campanha, latência, "qualidade percebida";
4. **Material pra pitch seed** — métricas reais para mostrar a investidores em março.

## Restrições

- **Orçamento de infra: US$ 80/mês.** Apertado mesmo. Cada dólar conta;
- **Custo por campanha gira em torno de 5k tokens** — algumas explodem, e eu não entendo por quê;
- **Dados de marketing dos clientes podem ser sensíveis** (listas, segmentação, performance) — trate como tal;
- Eu vou estar disponível mas distraída com vendas e fundraising. Você tem autonomia.

Bem-vindo(a). Quebra tudo (com carinho).

— Mariana
