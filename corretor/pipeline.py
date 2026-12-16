"""Orquestra a correção de um aluno: lê as entradas, compila e avalia cada questão e gera o relatório.

A pasta do aluno deve ter um arquivo por questão, nomeado pelo número: 1.cpp, 2.cpp, ...
"""

from collections.abc import Callable
from pathlib import Path

from .avaliador_llm import AvaliadorLLM
from .compilador import compilar
from .enunciados import carregar_enunciados
from .gabarito import carregar_gabarito
from .modelos import NOTA_MAXIMA_QUESTAO, Avaliacao, CorrecaoQuestao, Questao, ResultadoAluno
from .nota import calcular_nota_final, gerar_feedback_geral, media_das_questoes
from .relatorio import salvar_relatorio

SEM_GABARITO = "(sem gabarito para esta questão)"


def corrigir_aluno(
    caminho_lista: Path,
    caminho_gabarito: Path,
    pasta_aluno: Path,
    pasta_saida: Path,
    avaliador: AvaliadorLLM,
    log: Callable[[str], None] = print,
) -> ResultadoAluno:
    """Corrige todas as questões de um aluno e salva o relatório em `pasta_saida`."""
    pasta_aluno = Path(pasta_aluno)
    nome_aluno = pasta_aluno.name

    questoes = carregar_enunciados(caminho_lista)
    solucoes = carregar_gabarito(caminho_gabarito)
    log(f"Corrigindo {nome_aluno}: {len(questoes)} questões na lista.")

    correcoes = [
        _corrigir_questao(questao, solucoes.get(questao.numero, SEM_GABARITO), pasta_aluno, avaliador, log)
        for questao in questoes
    ]

    avaliacoes = [correcao.avaliacao for correcao in correcoes]
    media = media_das_questoes(avaliacoes)
    resultado = ResultadoAluno(
        nome=nome_aluno,
        correcoes=correcoes,
        media=media,
        nota_final=calcular_nota_final(media),
        feedback_geral=gerar_feedback_geral(avaliacoes),
        caminho_relatorio=Path(pasta_saida) / f"relatorio_{nome_aluno}.txt",
    )

    salvar_relatorio(resultado)
    log(f"Relatório salvo em: {resultado.caminho_relatorio}")
    return resultado


def _corrigir_questao(
    questao: Questao,
    solucao_referencia: str,
    pasta_aluno: Path,
    avaliador: AvaliadorLLM,
    log: Callable[[str], None],
) -> CorrecaoQuestao:
    arquivo = pasta_aluno / f"{questao.numero}.cpp"

    if not arquivo.is_file():
        log(f"Questão {questao.numero}: {arquivo.name} não entregue, nota 0.")
        avaliacao = Avaliacao.zerada(f"O arquivo {arquivo.name} não foi entregue.")
        return CorrecaoQuestao(questao, compilacao=None, avaliacao=avaliacao)

    compilacao = compilar(arquivo)
    situacao = "compilou" if compilacao.sucesso else "NÃO compilou"
    log(f"Questão {questao.numero}: {situacao}. Avaliando com o LLM...")

    codigo_aluno = arquivo.read_text(encoding="utf-8", errors="replace")
    avaliacao = avaliador.avaliar(questao, solucao_referencia, codigo_aluno, compilacao)
    log(f"Questão {questao.numero}: {avaliacao.nota}/{NOTA_MAXIMA_QUESTAO}")

    return CorrecaoQuestao(questao, compilacao, avaliacao)
