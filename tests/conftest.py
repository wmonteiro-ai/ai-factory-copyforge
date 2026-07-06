"""Config compartilhada dos testes.

Garante que a raiz do projeto esteja no sys.path pra importar `copyforge`
sem precisar instalar o pacote. Todos os testes são OFFLINE: nunca chamam a
OpenAI nem dependem do crewai instalado.
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))
