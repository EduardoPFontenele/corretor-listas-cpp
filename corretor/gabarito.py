"""Separa o gabarito (um único .cpp com todas as soluções) em uma solução por questão.

Cada solução no gabarito começa com um marcador como:
    // ==================== QUESTAO 3 ====================
"""

import re
from pathlib import Path

_MARCADOR_QUESTAO = re.compile(r"//\s*={10,}\s*QUESTAO\s+(\d+)\s*={10,}")

# O main() do gabarito só chama questao1(), questao2(), ...; não serve de referência para o aluno.
_FUNCAO_MAIN = re.compile(r"\nint main\(\).*", re.DOTALL)


def carregar_gabarito(caminho: Path) -> dict[int, str]:
    """Retorna as soluções de referência indexadas pelo número da questão."""
    return separar_solucoes(Path(caminho).read_text(encoding="utf-8"))


def separar_solucoes(codigo: str) -> dict[int, str]:
    # Como o marcador tem um grupo de captura, o split devolve:
    # [texto antes da 1ª questão, número 1, solução 1, número 2, solução 2, ...]
    partes = _MARCADOR_QUESTAO.split(codigo)
    numeros, solucoes = partes[1::2], partes[2::2]

    return {
        int(numero): _FUNCAO_MAIN.sub("", solucao).strip()
        for numero, solucao in zip(numeros, solucoes)
    }
