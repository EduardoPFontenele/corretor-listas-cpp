"""Testes da interface web (app.py), com o LLM substituído por um avaliador falso."""

import io

import pytest

import app as aplicacao
from conftest import EXEMPLO, TEM_GPP


@pytest.fixture
def cliente(tmp_path, monkeypatch, avaliador_falso):
    monkeypatch.setattr(aplicacao, "criar_avaliador", lambda: avaliador_falso)
    monkeypatch.setattr(aplicacao, "PASTA_SAIDA", tmp_path / "saida")
    aplicacao.app.config["TESTING"] = True
    return aplicacao.app.test_client()


def _envio_completo(pasta_aluno="fernanda_dias"):
    """Monta os dados do formulário como o navegador envia, incluindo a pasta do aluno."""
    pasta = EXEMPLO / "alunos" / pasta_aluno
    respostas = [(io.BytesIO(arquivo.read_bytes()), f"{pasta_aluno}/{arquivo.name}") for arquivo in sorted(pasta.glob("*.cpp"))]
    respostas.append((io.BytesIO(b"lixo"), f"{pasta_aluno}/anotacoes.txt"))  # deve ser ignorado
    return {
        "lista": (io.BytesIO((EXEMPLO / "lista-4-prog2.pdf").read_bytes()), "lista.pdf"),
        "gabarito": (io.BytesIO((EXEMPLO / "gabarito.cpp").read_bytes()), "gabarito.cpp"),
        "respostas": respostas,
    }


def test_pagina_inicial_mostra_o_formulario(cliente):
    resposta = cliente.get("/")
    assert resposta.status_code == 200
    assert 'name="respostas"' in resposta.get_data(as_text=True)


@pytest.mark.skipif(not TEM_GPP, reason="g++ não instalado")
def test_correcao_completa_e_download_do_relatorio(cliente):
    resposta = cliente.post("/corrigir", data=_envio_completo(), content_type="multipart/form-data")
    pagina = resposta.get_data(as_text=True)

    assert resposta.status_code == 200
    assert "fernanda_dias" in pagina
    assert "Matriz de Coordenadas 3D" in pagina  # título da questão 5
    assert '<span class="nota-numero">100<small>/100</small></span>' in pagina

    download = cliente.get("/relatorios/relatorio_fernanda_dias.txt")
    assert download.status_code == 200
    assert "Nota final: 100/100" in download.get_data(as_text=True)


def test_envio_sem_gabarito_mostra_erro(cliente):
    dados = _envio_completo()
    del dados["gabarito"]
    resposta = cliente.post("/corrigir", data=dados, content_type="multipart/form-data")
    assert resposta.status_code == 400
    assert "Envie o gabarito" in resposta.get_data(as_text=True)


def test_pasta_sem_respostas_mostra_erro(cliente):
    dados = _envio_completo()
    dados["respostas"] = [(io.BytesIO(b"x"), "aluno/leia-me.txt")]
    resposta = cliente.post("/corrigir", data=dados, content_type="multipart/form-data")
    assert resposta.status_code == 400
    assert "não tem arquivos de resposta" in resposta.get_data(as_text=True)


def test_pdf_invalido_mostra_erro(cliente):
    dados = _envio_completo()
    dados["lista"] = (io.BytesIO(b"isto nao e um pdf"), "lista.pdf")
    resposta = cliente.post("/corrigir", data=dados, content_type="multipart/form-data")
    assert resposta.status_code == 400
    assert "Não foi possível ler o PDF" in resposta.get_data(as_text=True)


def test_download_nao_sai_da_pasta_de_saida(cliente):
    assert cliente.get("/relatorios/..%2Fapp.py").status_code == 404
