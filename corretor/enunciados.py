"""Lê a lista de exercícios (PDF ou texto) e separa o enunciado de cada questão."""

import re
import unicodedata
from pathlib import Path

import pdfplumber

from .modelos import Questao

# Linhas que abrem uma questão. O número da questão fica no grupo 1.
_PADROES_CABECALHO = (
    re.compile(r"Exerc[ií]cio\s+(\d+)\s*:", re.IGNORECASE),  # "Exercício 1: Título"
    re.compile(r"Quest[aã]o\s+(\d+)", re.IGNORECASE),  # "Questão 1" ou "QUESTAO 1"
)

# Cabeçalho da universidade/disciplina que pode se repetir no meio das questões.
_PADROES_CABECALHO_INSTITUCIONAL = (
    re.compile(r"Universidade", re.IGNORECASE),
    re.compile(r"Bacharelado", re.IGNORECASE),
    re.compile(r"Programa[çc][aã]o\s+\d", re.IGNORECASE),
    re.compile(r"Lista\s+\d", re.IGNORECASE),
    re.compile(r"Semestre", re.IGNORECASE),
    re.compile(r"Introdu[çc][aã]o", re.IGNORECASE),
)

# Em PDFs gerados pelo LaTeX, o pdfplumber extrai os acentos como caracteres soltos,
# antes ou depois da vogal: "Exerc´ıcio", "Gest˜ao", "nu´mero", "Fun¸c˜ao".
_ACENTOS_SOLTOS = {"´": "\u0301", "`": "\u0300", "ˆ": "\u0302", "˜": "\u0303"}
_CLASSE_ACENTOS = "[" + re.escape("".join(_ACENTOS_SOLTOS)) + "]"
_CLASSE_VOGAIS = "[aeiouAEIOUı]"  # "ı" é o "i" sem ponto que vem junto com o acento
_ACENTO_ANTES_DA_VOGAL = re.compile(f"({_CLASSE_ACENTOS})({_CLASSE_VOGAIS})")
_ACENTO_DEPOIS_DA_VOGAL = re.compile(f"({_CLASSE_VOGAIS})({_CLASSE_ACENTOS})")
_CEDILHA_SOLTA = re.compile("c¸|¸c")


def carregar_enunciados(caminho: Path) -> list[Questao]:
    """Lê a lista de exercícios de um PDF ou de um arquivo de texto."""
    caminho = Path(caminho)
    if caminho.suffix.lower() == ".pdf":
        texto = _extrair_texto_do_pdf(caminho)
    else:
        texto = caminho.read_text(encoding="utf-8")

    questoes = separar_questoes(texto)
    if not questoes:
        raise ValueError(
            f"Nenhuma questão encontrada em {caminho.name}. "
            "A lista deve conter cabeçalhos como 'Exercício N:' ou 'Questão N'."
        )
    return questoes


def separar_questoes(texto: str) -> list[Questao]:
    """Divide o texto da lista em questões, usando os cabeçalhos como separadores.

    Tudo o que vem antes da primeira questão (título da lista, introdução) é descartado.
    """
    blocos: list[tuple[int, list[str]]] = []  # (número da questão, linhas do enunciado)

    for linha in texto.splitlines():
        linha = " ".join(linha.split())  # junta espaços repetidos
        cabecalho = _encontrar_cabecalho(linha)

        if cabecalho:
            titulo = linha[cabecalho.end():].strip()
            blocos.append((int(cabecalho.group(1)), [titulo]))
        elif blocos and not _eh_cabecalho_institucional(linha):
            blocos[-1][1].append(linha)

    questoes = [Questao(numero, "\n".join(linhas).strip()) for numero, linhas in blocos]
    return [questao for questao in questoes if questao.enunciado]


def corrigir_acentos(texto: str) -> str:
    """Junta acentos soltos às suas letras: "Fun¸c˜ao" vira "Função"."""
    texto = _CEDILHA_SOLTA.sub("ç", texto)
    texto = _ACENTO_ANTES_DA_VOGAL.sub(lambda m: _acentuar(m[2], m[1]), texto)
    return _ACENTO_DEPOIS_DA_VOGAL.sub(lambda m: _acentuar(m[1], m[2]), texto)


def _acentuar(vogal: str, acento: str) -> str:
    if vogal == "ı":
        vogal = "i"
    return unicodedata.normalize("NFC", vogal + _ACENTOS_SOLTOS[acento])


def _extrair_texto_do_pdf(caminho: Path) -> str:
    try:
        with pdfplumber.open(caminho) as pdf:
            paginas = [pagina.extract_text() or "" for pagina in pdf.pages]
    except Exception as erro:  # o pdfplumber lança tipos variados para PDFs inválidos
        raise ValueError(f"Não foi possível ler o PDF {caminho.name}: {erro}") from erro
    return corrigir_acentos("\n".join(paginas))


def _encontrar_cabecalho(linha: str) -> re.Match | None:
    for padrao in _PADROES_CABECALHO:
        cabecalho = padrao.match(linha)
        if cabecalho:
            return cabecalho
    return None


def _eh_cabecalho_institucional(linha: str) -> bool:
    return any(padrao.match(linha) for padrao in _PADROES_CABECALHO_INSTITUCIONAL)


if __name__ == "__main__":
    # Permite conferir a extração de uma lista: python -m corretor.enunciados lista.pdf
    import sys

    if len(sys.argv) != 2:
        sys.exit("Uso: python -m corretor.enunciados <lista.pdf|lista.txt>")

    for questao in carregar_enunciados(Path(sys.argv[1])):
        print(f"===== QUESTÃO {questao.numero} =====\n{questao.enunciado}\n")
