# Changelog

## [v0.2.0] (Bruno — primeiro dev)
- Migração do notebook Colab + Slack para um pacote Python (`copyforge/`)
- `config.py`: segmentos (3 personas) e templates (5) tirados do Notion
- `agents.py`: 3 agentes import-safe (rodam com ou sem crewai instalado)
- `crew.py`: montagem de inputs, parsing de saída {subject, body, cta} e
  orquestração com runner injetável (mockável)
- `app.py`: UI Streamlit pra o Lucas (CS) parar de usar o Colab
- `tests/`: 9 testes offline (pytest), LLM mockado — passam sem crewai
- Pinagem de dependências em requirements.txt; .env.example e .gitignore
- Documentada a dívida técnica herdada (sem DB, sem auth, sem custo, etc.)
- Caveat: crewai não compila em Python 3.14 (numpy) — usar 3.11/3.12 p/ gerar

## [v0.1-mariana]
- 3 agentes CrewAI básicos funcionando no Colab
- Reviewer ainda inconsistente

## [v0-ideacao]
- Primeira ideia: gerar copy de email com IA
