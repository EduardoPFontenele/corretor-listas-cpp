"""Interface web do corretor (Flask + páginas HTML/CSS).

Execute com:   python app.py
e abra no navegador:   http://127.0.0.1:5000

A chave da API é lida da variável de ambiente GROQ_API_KEY, no servidor;
ela nunca é enviada ao navegador.
"""

import os
import re
import tempfile
from pathlib import Path

from flask import Flask, render_template, request, send_from_directory
from werkzeug.datastructures import FileStorage
from werkzeug.utils import secure_filename

from corretor.avaliador_llm import AvaliadorLLM
from corretor.modelos import CRITERIOS, NOTA_MAXIMA_QUESTAO
from corretor.nota import classificar
from corretor.pipeline import corrigir_aluno

PASTA_SAIDA = Path(__file__).parent / "saida"
TAMANHO_MAXIMO_UPLOAD_MB = 20
ARQUIVO_DE_RESPOSTA = re.compile(r"^\d+\.cpp$")  # 1.cpp, 2.cpp, ...

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = TAMANHO_MAXIMO_UPLOAD_MB * 1024 * 1024


class ErroNoEnvio(Exception):
    """Problema nos dados enviados; a mensagem é mostrada ao usuário no formulário."""


def criar_avaliador() -> AvaliadorLLM:
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        raise ErroNoEnvio("A variável de ambiente GROQ_API_KEY não está definida no servidor.")
    return AvaliadorLLM(api_key)


# ------------------------------------------------------------------- páginas

@app.get("/")
def pagina_inicial():
    return _formulario()


@app.post("/corrigir")
def corrigir():
    try:
        avaliador = criar_avaliador()
        # Os arquivos enviados ficam numa pasta temporária, apagada ao fim da correção.
        with tempfile.TemporaryDirectory() as pasta_temporaria:
            pasta = Path(pasta_temporaria)
            resultado = corrigir_aluno(
                caminho_lista=_salvar_lista(pasta),
                caminho_gabarito=_salvar_gabarito(pasta),
                pasta_aluno=_salvar_respostas_do_aluno(pasta),
                pasta_saida=PASTA_SAIDA,
                avaliador=avaliador,
            )
    except (ErroNoEnvio, ValueError, RuntimeError) as erro:
        return _formulario(erro=str(erro)), 400

    return render_template(
        "resultado.html",
        resultado=resultado,
        classificacao=classificar(resultado.nota_final),
        criterios=CRITERIOS,
        nota_maxima=NOTA_MAXIMA_QUESTAO,
        arquivo_relatorio=resultado.caminho_relatorio.name,
    )


@app.get("/relatorios/<nome_arquivo>")
def baixar_relatorio(nome_arquivo: str):
    # send_from_directory impede acesso a arquivos fora da pasta de saída.
    return send_from_directory(PASTA_SAIDA, nome_arquivo, as_attachment=True)


@app.errorhandler(413)
def envio_grande_demais(_erro):
    return _formulario(erro=f"Os arquivos enviados passam de {TAMANHO_MAXIMO_UPLOAD_MB} MB."), 413


def _formulario(erro: str | None = None) -> str:
    return render_template(
        "index.html",
        erro=erro,
        sem_chave_api=not os.environ.get("GROQ_API_KEY"),
        criterios=CRITERIOS,
        nota_maxima=NOTA_MAXIMA_QUESTAO,
    )


# ------------------------------------------------------ arquivos enviados

def _salvar_lista(pasta: Path) -> Path:
    arquivo = _arquivo_enviado("lista", {".pdf", ".txt"}, "Envie a lista de exercícios (.pdf ou .txt).")
    destino = pasta / f"lista{_extensao(arquivo)}"
    arquivo.save(destino)
    return destino


def _salvar_gabarito(pasta: Path) -> Path:
    arquivo = _arquivo_enviado("gabarito", {".cpp"}, "Envie o gabarito (.cpp).")
    destino = pasta / "gabarito.cpp"
    arquivo.save(destino)
    return destino


def _salvar_respostas_do_aluno(pasta: Path) -> Path:
    """Salva os arquivos 1.cpp, 2.cpp, ... da pasta enviada e ignora o resto.

    Ao enviar uma pasta, o navegador manda cada arquivo com o caminho relativo
    (ex.: "fernanda_dias/1.cpp"); o nome do aluno vem dessa pasta.
    """
    arquivos = [a for a in request.files.getlist("respostas") if a.filename]
    respostas = [a for a in arquivos if ARQUIVO_DE_RESPOSTA.match(_partes_do_caminho(a)[-1])]
    if not respostas:
        raise ErroNoEnvio("A pasta do aluno não tem arquivos de resposta (1.cpp, 2.cpp, ...).")

    pasta_aluno = pasta / _nome_do_aluno(respostas[0])
    pasta_aluno.mkdir()
    for arquivo in respostas:
        arquivo.save(pasta_aluno / _partes_do_caminho(arquivo)[-1])
    return pasta_aluno


def _arquivo_enviado(campo: str, extensoes: set[str], mensagem_se_faltar: str) -> FileStorage:
    arquivo = request.files.get(campo)
    if not arquivo or not arquivo.filename or _extensao(arquivo) not in extensoes:
        raise ErroNoEnvio(mensagem_se_faltar)
    return arquivo


def _nome_do_aluno(arquivo: FileStorage) -> str:
    partes = _partes_do_caminho(arquivo)
    pasta = partes[-2] if len(partes) >= 2 else ""
    return secure_filename(pasta) or "aluno"  # remove caracteres perigosos para nome de arquivo


def _partes_do_caminho(arquivo: FileStorage) -> list[str]:
    return re.split(r"[\\/]", arquivo.filename or "")


def _extensao(arquivo: FileStorage) -> str:
    return Path(arquivo.filename or "").suffix.lower()


if __name__ == "__main__":
    if not os.environ.get("GROQ_API_KEY"):
        print("Aviso: defina a variável de ambiente GROQ_API_KEY antes de corrigir.")
    app.run()  # http://127.0.0.1:5000 (acessível só nesta máquina)
