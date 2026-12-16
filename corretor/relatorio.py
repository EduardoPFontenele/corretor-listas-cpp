"""Gera o relatório de correção de um aluno em texto e o salva em arquivo."""

import textwrap
from datetime import datetime

from .modelos import CRITERIOS, NOTA_MAXIMA_QUESTAO, CorrecaoQuestao, ResultadoAluno
from .nota import classificar

LARGURA = 60
LINHA_DUPLA = "=" * LARGURA
LINHA_SIMPLES = "-" * LARGURA
MAX_LINHAS_DE_ERRO = 8  # quantas linhas da saída do g++ entram no relatório


def salvar_relatorio(resultado: ResultadoAluno) -> None:
    resultado.caminho_relatorio.parent.mkdir(parents=True, exist_ok=True)
    resultado.caminho_relatorio.write_text(gerar_relatorio(resultado), encoding="utf-8")


def gerar_relatorio(resultado: ResultadoAluno) -> str:
    secoes = [
        _cabecalho(resultado.nome),
        *(_secao_questao(correcao) for correcao in resultado.correcoes),
        _resultado_final(resultado),
    ]
    return "\n\n".join(secoes) + "\n"


def _cabecalho(nome_aluno: str) -> str:
    gerado_em = datetime.now().strftime("%d/%m/%Y às %H:%M")
    return "\n".join([
        LINHA_DUPLA,
        f"  CORRETOR AUTOMÁTICO DE C++ - {nome_aluno.upper()}",
        f"  Gerado em: {gerado_em}",
        LINHA_DUPLA,
    ])


def _secao_questao(correcao: CorrecaoQuestao) -> str:
    avaliacao = correcao.avaliacao
    largura_rotulo = max(len(criterio.nome) for criterio in CRITERIOS) + 1

    linhas = [f"QUESTÃO {correcao.questao.numero}", LINHA_SIMPLES]
    linhas += _linhas_compilacao(correcao)
    linhas.append("")
    for criterio in CRITERIOS:
        rotulo = f"{criterio.nome}:".ljust(largura_rotulo)
        linhas.append(f"  {rotulo} {_barra(avaliacao.pontos[criterio.campo], criterio.maximo)}")
    linhas += [
        "",
        f"  Nota da questão: {avaliacao.nota}/{NOTA_MAXIMA_QUESTAO}",
        "",
        "  Feedback:",
        _paragrafo(avaliacao.feedback),
    ]
    return "\n".join(linhas)


def _linhas_compilacao(correcao: CorrecaoQuestao) -> list[str]:
    compilacao = correcao.compilacao
    if compilacao is None:
        return ["  Compilação: arquivo não entregue"]
    if compilacao.sucesso:
        return ["  Compilação: OK" + (" (com avisos)" if compilacao.mensagens else "")]

    erros = compilacao.mensagens.splitlines()[:MAX_LINHAS_DE_ERRO]
    return ["  Compilação: FALHOU"] + [f"    {linha}" for linha in erros]


def _resultado_final(resultado: ResultadoAluno) -> str:
    return "\n".join([
        LINHA_DUPLA,
        "  RESULTADO FINAL",
        LINHA_DUPLA,
        "",
        f"  Média das questões: {resultado.media:.2f}/{NOTA_MAXIMA_QUESTAO}",
        f"  Nota final: {resultado.nota_final}/100  [{classificar(resultado.nota_final)}]",
        "",
        "  Feedback geral:",
        _paragrafo(resultado.feedback_geral),
        "",
        LINHA_DUPLA,
    ])


def _barra(pontos: int, maximo: int, largura: int = 20) -> str:
    """Ex.: [###############.....] 3/4"""
    preenchido = int(largura * pontos / maximo) if maximo else 0
    return f"[{'#' * preenchido}{'.' * (largura - preenchido)}] {pontos}/{maximo}"


def _paragrafo(texto: str) -> str:
    return textwrap.fill(texto, width=LARGURA, initial_indent="    ", subsequent_indent="    ")
