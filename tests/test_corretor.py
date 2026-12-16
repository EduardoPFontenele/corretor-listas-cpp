"""Testes das etapas do corretor que não dependem da API do LLM.

Execute a partir da pasta do projeto:  python -m pytest
"""

import shutil

import pytest

from conftest import EXEMPLO, TEM_GPP
from corretor.avaliador_llm import interpretar_resposta
from corretor.compilador import compilar
from corretor.enunciados import carregar_enunciados, corrigir_acentos, separar_questoes
from corretor.gabarito import carregar_gabarito
from corretor.modelos import Avaliacao
from corretor.nota import calcular_nota_final, classificar, gerar_feedback_geral, media_das_questoes
from corretor.pipeline import corrigir_aluno


# ------------------------------------------------------------------ enunciados

def test_separa_questoes_no_formato_texto():
    texto = "QUESTAO 1\nFaça A.\n\nQUESTAO 2\nFaça B.\nE depois C."
    questoes = separar_questoes(texto)
    assert [(q.numero, q.enunciado) for q in questoes] == [(1, "Faça A."), (2, "Faça B.\nE depois C.")]


def test_separa_questoes_no_formato_do_pdf():
    texto = (
        "Universidade Federal\nLista 4\nIntrodução ignorada\n"
        "Exercício 1: Estoque (std::array)\nCrie um array.\n"
        "Exercício 2: Sensores\nCrie um vector."
    )
    questoes = separar_questoes(texto)
    assert [(q.numero, q.enunciado) for q in questoes] == [
        (1, "Estoque (std::array)\nCrie um array."),
        (2, "Sensores\nCrie um vector."),
    ]


def test_corrige_acentos_soltos_do_pdf():
    texto = "Exerc´ıcio, Gest˜ao, nu´mero, Fun¸c˜ao, Computac¸˜ao, Dinˆamico, Relat´orio"
    assert corrigir_acentos(texto) == "Exercício, Gestão, número, Função, Computação, Dinâmico, Relatório"


def test_extrai_as_cinco_questoes_do_pdf_de_exemplo():
    questoes = carregar_enunciados(EXEMPLO / "lista-4-prog2.pdf")
    assert [q.numero for q in questoes] == [1, 2, 3, 4, 5]
    assert "constexpr" in questoes[0].enunciado
    assert questoes[2].titulo == "Gestão de Pontuações de um Jogo (std::begin e std::end com Algoritmos)"


def test_lista_sem_questoes_gera_erro(tmp_path):
    lista = tmp_path / "lista.txt"
    lista.write_text("só um texto qualquer", encoding="utf-8")
    with pytest.raises(ValueError):
        carregar_enunciados(lista)


# -------------------------------------------------------------------- gabarito

def test_gabarito_separado_por_questao_e_sem_main():
    solucoes = carregar_gabarito(EXEMPLO / "gabarito.cpp")
    assert sorted(solucoes) == [1, 2, 3, 4, 5]
    assert "void questao1()" in solucoes[1]
    assert all("int main()" not in solucao for solucao in solucoes.values())


# ----------------------------------------------------------- resposta do LLM

def test_interpreta_json_e_recalcula_a_nota():
    texto = '```json\n{"logica": 3, "stl": 2, "estrutura": 2, "boas_praticas": 1, "nota_questao": 99, "feedback": "Bom."}\n```'
    avaliacao = interpretar_resposta(texto)
    assert avaliacao.pontos == {"logica": 3, "stl": 2, "estrutura": 2, "boas_praticas": 1}
    assert avaliacao.nota == 8
    assert avaliacao.feedback == "Bom."


def test_limita_pontos_a_faixa_de_cada_criterio():
    avaliacao = interpretar_resposta('{"logica": 9, "stl": -1, "estrutura": "x", "boas_praticas": "1"}')
    assert avaliacao.pontos == {"logica": 4, "stl": 0, "estrutura": 0, "boas_praticas": 1}


def test_resposta_sem_json_gera_erro():
    with pytest.raises(ValueError):
        interpretar_resposta("Não sei avaliar.")


# ------------------------------------------------------------------------ nota

def test_nota_final_e_classificacao():
    avaliacoes = [Avaliacao.zerada("-"), interpretar_resposta('{"logica": 4, "stl": 3, "estrutura": 2, "boas_praticas": 1}')]
    media = media_das_questoes(avaliacoes)
    assert media == 5.0
    assert calcular_nota_final(media) == 50
    assert classificar(50) == "REGULAR"
    assert classificar(95) == "EXCELENTE"
    assert classificar(10) == "INSUFICIENTE"


def test_feedback_geral_aponta_pontos_a_melhorar():
    feedback = gerar_feedback_geral([Avaliacao.zerada("-")])
    assert "lógica dos algoritmos" in feedback
    assert "Recomendação" in feedback


# ------------------------------------------------------------------ compilação

@pytest.mark.skipif(not TEM_GPP, reason="g++ não instalado")
def test_compila_cada_resposta_do_exemplo_separadamente():
    for arquivo in sorted((EXEMPLO / "alunos" / "fernanda_dias").glob("*.cpp")):
        assert compilar(arquivo).sucesso, arquivo.name


@pytest.mark.skipif(not TEM_GPP, reason="g++ não instalado")
def test_erro_de_compilacao_cita_o_arquivo(tmp_path):
    arquivo = tmp_path / "1.cpp"
    arquivo.write_text("int main() { return x; }", encoding="utf-8")
    resultado = compilar(arquivo)
    assert not resultado.sucesso
    assert "1.cpp" in resultado.mensagens


# -------------------------------------------------------------------- pipeline

@pytest.mark.skipif(not TEM_GPP, reason="g++ não instalado")
def test_pipeline_completo_com_questao_nao_entregue(tmp_path, avaliador_falso):
    pasta_aluno = tmp_path / "aluno_teste"
    shutil.copytree(EXEMPLO / "alunos" / "fernanda_dias", pasta_aluno)
    (pasta_aluno / "4.cpp").unlink()
    avaliador = avaliador_falso

    resultado = corrigir_aluno(
        caminho_lista=EXEMPLO / "lista-4-prog2.pdf",
        caminho_gabarito=EXEMPLO / "gabarito.cpp",
        pasta_aluno=pasta_aluno,
        pasta_saida=tmp_path / "saida",
        avaliador=avaliador,
        log=lambda mensagem: None,
    )

    assert avaliador.questoes_avaliadas == [1, 2, 3, 5]  # a questão 4 não vai para o LLM
    assert [c.avaliacao.nota for c in resultado.correcoes] == [10, 10, 10, 0, 10]
    assert resultado.nota_final == 80

    relatorio = resultado.caminho_relatorio.read_text(encoding="utf-8")
    assert "QUESTÃO 4" in relatorio
    assert "arquivo não entregue" in relatorio
    assert "Nota final: 80/100" in relatorio
