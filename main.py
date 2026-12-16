"""Interface de linha de comando do corretor.

Exemplo:
    python main.py --lista exemplo/lista-4-prog2.pdf --gabarito exemplo/gabarito.cpp \
                   --aluno exemplo/alunos/fernanda_dias

A chave da API é lida de --api-key ou, de preferência, da variável de ambiente GROQ_API_KEY.
"""

import argparse
import os
import sys
from pathlib import Path

from corretor.avaliador_llm import AvaliadorLLM
from corretor.nota import classificar
from corretor.pipeline import corrigir_aluno


def ler_argumentos() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Corrige a lista de C++ de um aluno.")
    parser.add_argument("--lista", required=True, type=Path, help="lista de exercícios (.pdf ou .txt)")
    parser.add_argument("--gabarito", required=True, type=Path, help="gabarito.cpp com as soluções")
    parser.add_argument("--aluno", required=True, type=Path, help="pasta do aluno (1.cpp, 2.cpp, ...)")
    parser.add_argument("--saida", default=Path("saida"), type=Path, help="pasta dos relatórios (padrão: saida)")
    parser.add_argument("--api-key", help="chave da API da Groq (padrão: variável GROQ_API_KEY)")
    return parser.parse_args()


def main() -> None:
    # Evita que um caractere que o console do Windows não suporte derrube o programa.
    sys.stdout.reconfigure(errors="replace")

    args = ler_argumentos()
    api_key = args.api_key or os.environ.get("GROQ_API_KEY")
    if not api_key:
        sys.exit("ERRO: informe --api-key ou defina a variável de ambiente GROQ_API_KEY.")
    if not args.aluno.is_dir():
        sys.exit(f"ERRO: a pasta do aluno não existe: {args.aluno}")

    try:
        resultado = corrigir_aluno(
            caminho_lista=args.lista,
            caminho_gabarito=args.gabarito,
            pasta_aluno=args.aluno,
            pasta_saida=args.saida,
            avaliador=AvaliadorLLM(api_key),
        )
    except (OSError, ValueError, RuntimeError) as erro:
        sys.exit(f"ERRO: {erro}")

    print(f"\nNota final: {resultado.nota_final}/100 [{classificar(resultado.nota_final)}]")


if __name__ == "__main__":
    main()
