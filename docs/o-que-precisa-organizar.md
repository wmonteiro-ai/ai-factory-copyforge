# O que precisa organizar (lista da Mariana, comentada)

Esse aqui é o caos que você herdou. Não precisa fazer tudo na ordem — é mais pra você ter o mapa do território.

1. **Migrar código do notebook para módulos Python organizados.** Hoje está tudo em células Colab. Precisa virar pacote: `copyforge/agents/`, `copyforge/tasks/`, `copyforge/crew.py`, etc. Separar config (prompts) de código.

2. **Adicionar UI (Gradio ou Streamlit) para o Lucas usar.** Form simples: cliente, tipo de campanha, contexto extra → botão "gerar" → resultado renderizado. Lucas não pode mais abrir Colab.

3. **Persistir histórico de campanhas geradas (DB).** Cada execução vira um registro: inputs, outputs dos 3 agentes, tokens, custo, timestamp. Postgres/Supabase ou SQLite no MVP.

4. **Instrumentar para entender custo por campanha.** A Mariana não sabe por que algumas custam R$ 0,30 e outras R$ 2,50. Logar tokens por agente, por step. Langfuse seria ideal (free tier).

5. **Adicionar autenticação.** Lucas é um único usuário no MVP, mas em 12 semanas vamos abrir pra clientes-piloto. Pensa numa abstração que não vai te obrigar a refazer.

6. **Versionar com Git (não tem!).** Inicializar repo, definir branching mínimo, primeiro commit do que existe hoje "como está", aí refatorar em cima.

7. **Configurar deploy.** URL pública com login. Render, Railway, Fly.io, Vercel + Modal, escolha. Lembrar do orçamento: US$ 80/mês total.

8. **Tratar falhas e estado parcial.** Se o copywriter falha no meio, o researcher já gastou tokens — não pode perder. Persistir resultado de cada agente antes de chamar o próximo.

9. **Estabilizar o reviewer.** Ele rejeita demais ou de menos. Definir critérios fixos, talvez separar "checagem factual" de "polimento estilístico" em dois passes.

10. **Métrica de satisfação.** Botões 1-5 ou "usei como veio / editei pouco / editei muito / joguei fora" na UI, salvar no DB. Vira gráfico do pitch.

11. **Testes.** Pelo menos smoke test que roda o crew com input fixo e valida que retorna não-vazio. Idealmente eval com casos de ouro.

12. **Decidir sobre HubSpot.** Tem cliente pedindo integração direta. Vale priorizar agora ou depois do MVP?
