"""Estruturas de dados compartilhadas pelas etapas da correção."""

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Criterio:
    """Um critério da rubrica de avaliação."""

    campo: str  # chave usada no JSON devolvido pelo LLM
    nome: str  # nome exibido no relatório
    maximo: int  # pontuação máxima do critério


# Rubrica aplicada a cada questão. A soma dos máximos dá a nota máxima da questão (10).
CRITERIOS = (
    Criterio("logica", "Lógica", 4),
    Criterio("stl", "STL/C++ moderno", 3),
    Criterio("estrutura", "Estrutura", 2),
    Criterio("boas_praticas", "Boas práticas", 1),
)
NOTA_MAXIMA_QUESTAO = sum(criterio.maximo for criterio in CRITERIOS)


@dataclass(frozen=True)
class Questao:
    numero: int
    enunciado: str

    @property
    def titulo(self) -> str:
        """Primeira linha do enunciado, que costuma ser o nome do exercício."""
        return self.enunciado.splitlines()[0]


@dataclass(frozen=True)
class ResultadoCompilacao:
    sucesso: bool
    mensagens: str = ""  # erros (se falhou) ou avisos (se compilou) do g++


@dataclass(frozen=True)
class Avaliacao:
    """Pontuação de uma questão em cada critério da rubrica, mais o comentário do avaliador."""

    pontos: dict[str, int]  # campo do critério -> pontos obtidos
    feedback: str

    @property
    def nota(self) -> int:
        return sum(self.pontos.values())

    @classmethod
    def zerada(cls, motivo: str) -> "Avaliacao":
        return cls({criterio.campo: 0 for criterio in CRITERIOS}, motivo)


@dataclass(frozen=True)
class CorrecaoQuestao:
    questao: Questao
    compilacao: ResultadoCompilacao | None  # None quando o aluno não entregou o arquivo
    avaliacao: Avaliacao

    @property
    def entregue(self) -> bool:
        return self.compilacao is not None


@dataclass(frozen=True)
class ResultadoAluno:
    nome: str
    correcoes: list[CorrecaoQuestao]
    media: float  # média das notas das questões, de 0 a 10
    nota_final: int  # de 0 a 100
    feedback_geral: str
    caminho_relatorio: Path
