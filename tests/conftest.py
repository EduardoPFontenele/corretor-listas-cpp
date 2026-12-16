"""Recursos compartilhados pelos testes."""

import shutil
from pathlib import Path

import pytest

from corretor.avaliador_llm import interpretar_resposta
from corretor.modelos import Avaliacao

EXEMPLO = Path(__file__).resolve().parent.parent / "exemplo"
TEM_GPP = shutil.which("g++") is not None


class AvaliadorFalso:
    """Substitui o LLM nos testes: dá nota máxima a toda resposta que compilou."""

    def __init__(self):
        self.questoes_avaliadas = []

    def avaliar(self, questao, solucao_referencia, codigo_aluno, compilacao):
        self.questoes_avaliadas.append(questao.numero)
        if compilacao.sucesso:
            return interpretar_resposta('{"logica": 4, "stl": 3, "estrutura": 2, "boas_praticas": 1, "feedback": "Ok."}')
        return Avaliacao.zerada("Não compilou.")


@pytest.fixture
def avaliador_falso():
    return AvaliadorFalso()
