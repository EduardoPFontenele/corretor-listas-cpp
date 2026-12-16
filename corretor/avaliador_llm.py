"""Avalia a resposta do aluno a uma questão usando um LLM (Llama 3.1 via API da Groq)."""

import json
import re
import time
from collections.abc import Callable
from pathlib import Path

from groq import APIConnectionError, APIStatusError, AuthenticationError, Groq, RateLimitError

from .modelos import CRITERIOS, Avaliacao, Questao, ResultadoCompilacao

MODELO = "llama-3.1-8b-instant"
ARQUIVO_PROMPT = Path(__file__).parent / "prompts" / "avaliacao_questao.txt"
MAX_TENTATIVAS = 3

MENSAGEM_DE_SISTEMA = (
    "Você é um professor especialista em C++ moderno e STL. "
    "Sempre responda APENAS com um objeto JSON válido, "
    "sem texto adicional, sem blocos de código markdown."
)


class AvaliadorLLM:
    def __init__(self, api_key: str, log: Callable[[str], None] = print):
        self._cliente = Groq(api_key=api_key)
        self._template = ARQUIVO_PROMPT.read_text(encoding="utf-8")
        self._log = log

    def avaliar(
        self,
        questao: Questao,
        solucao_referencia: str,
        codigo_aluno: str,
        compilacao: ResultadoCompilacao,
    ) -> Avaliacao:
        """Pede a avaliação ao LLM, tentando de novo em caso de falha.

        Se todas as tentativas falharem, a questão recebe nota zero.
        """
        prompt = self._montar_prompt(questao, solucao_referencia, codigo_aluno, compilacao)

        for tentativa in range(1, MAX_TENTATIVAS + 1):
            try:
                return interpretar_resposta(self._consultar(prompt))
            except AuthenticationError as erro:
                raise RuntimeError("A chave da API da Groq é inválida.") from erro
            except (APIStatusError, APIConnectionError, ValueError) as erro:
                self._log(f"  Tentativa {tentativa}/{MAX_TENTATIVAS} falhou: {erro}")
                if tentativa < MAX_TENTATIVAS:
                    time.sleep(_segundos_de_espera(erro, tentativa))

        self._log(f"  Sem resposta válida do LLM para a questão {questao.numero}: nota 0.")
        return Avaliacao.zerada("Erro ao consultar o LLM (Groq). Avaliação não disponível.")

    def _montar_prompt(
        self,
        questao: Questao,
        solucao_referencia: str,
        codigo_aluno: str,
        compilacao: ResultadoCompilacao,
    ) -> str:
        # O template contém o exemplo de JSON (com chaves), por isso não dá para usar str.format.
        valores = {
            "{enunciado}": questao.enunciado,
            "{gabarito}": solucao_referencia,
            "{resposta_aluno}": codigo_aluno,
            "{status_compilacao}": _descrever_compilacao(compilacao),
        }
        prompt = self._template
        for marcador, valor in valores.items():
            prompt = prompt.replace(marcador, valor)
        return prompt

    def _consultar(self, prompt: str) -> str:
        resposta = self._cliente.chat.completions.create(
            model=MODELO,
            max_tokens=1000,
            temperature=0.2,
            messages=[
                {"role": "system", "content": MENSAGEM_DE_SISTEMA},
                {"role": "user", "content": prompt},
            ],
        )
        return resposta.choices[0].message.content or ""


def interpretar_resposta(texto: str) -> Avaliacao:
    """Extrai o JSON da resposta do LLM e limita cada critério à sua faixa de pontos.

    A nota da questão é recalculada a partir dos critérios; a soma informada pelo LLM é ignorada.
    """
    trecho_json = re.search(r"\{.*\}", texto, re.DOTALL)
    if not trecho_json:
        raise ValueError(f"Nenhum JSON encontrado na resposta: {texto[:300]}")

    try:
        dados = json.loads(trecho_json.group())
    except json.JSONDecodeError as erro:
        raise ValueError(f"JSON inválido na resposta: {erro}") from erro

    pontos = {
        criterio.campo: _limitar(dados.get(criterio.campo), criterio.maximo)
        for criterio in CRITERIOS
    }
    feedback = str(dados.get("feedback") or "Sem feedback fornecido.")
    return Avaliacao(pontos, feedback)


def _limitar(valor, maximo: int) -> int:
    """Converte para inteiro entre 0 e `maximo`; valores inválidos valem 0."""
    try:
        return max(0, min(maximo, int(valor)))
    except (TypeError, ValueError):
        return 0


def _descrever_compilacao(compilacao: ResultadoCompilacao) -> str:
    if not compilacao.sucesso:
        return f"COMPILAÇÃO: FALHOU\n{compilacao.mensagens}"
    if compilacao.mensagens:
        return f"COMPILAÇÃO: OK\nAvisos do compilador:\n{compilacao.mensagens}"
    return "COMPILAÇÃO: OK"


def _segundos_de_espera(erro: Exception, tentativa: int) -> int:
    """Espera cada vez maior a cada tentativa; mais longa quando a API limita as requisições."""
    if isinstance(erro, RateLimitError):
        return 10 * tentativa
    if isinstance(erro, APIConnectionError):
        return 3 * tentativa
    return 2 * tentativa
