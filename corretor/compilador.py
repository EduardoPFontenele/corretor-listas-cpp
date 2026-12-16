"""Compila uma resposta do aluno com g++ para saber se o código é válido."""

import subprocess
import tempfile
from pathlib import Path

from .modelos import ResultadoCompilacao

OPCOES_GPP = ["-std=c++17", "-Wall"]
TEMPO_LIMITE_SEGUNDOS = 15


def compilar(arquivo_cpp: Path) -> ResultadoCompilacao:
    """Compila um único arquivo .cpp. O executável gerado é descartado.

    O g++ roda dentro da pasta do arquivo, para que as mensagens citem apenas
    o nome dele (ex.: "3.cpp:12:5: error: ...").
    """
    arquivo_cpp = Path(arquivo_cpp)

    with tempfile.TemporaryDirectory() as pasta_temporaria:
        executavel = Path(pasta_temporaria) / "programa"
        comando = ["g++", *OPCOES_GPP, arquivo_cpp.name, "-o", str(executavel)]

        try:
            processo = subprocess.run(
                comando,
                cwd=arquivo_cpp.parent,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=TEMPO_LIMITE_SEGUNDOS,
            )
        except FileNotFoundError:
            return ResultadoCompilacao(False, "Compilador g++ não encontrado. Instale-o e coloque-o no PATH.")
        except subprocess.TimeoutExpired:
            return ResultadoCompilacao(False, f"A compilação passou do limite de {TEMPO_LIMITE_SEGUNDOS}s.")

    return ResultadoCompilacao(sucesso=processo.returncode == 0, mensagens=processo.stderr.strip())
