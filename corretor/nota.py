"""Calcula a nota final do aluno e monta o feedback geral a partir das avaliações das questões."""

from .modelos import CRITERIOS, Avaliacao

# Para cada critério: (média abaixo da qual é ponto a melhorar, descrição do problema,
#                      média a partir da qual é ponto forte, descrição do ponto forte)
_LIMIARES_FEEDBACK = {
    "logica": (2.0, "lógica dos algoritmos", 3.0, "boa lógica de programação"),
    "stl": (1.5, "uso de STL e C++ moderno", 2.5, "bom domínio de STL e C++ moderno"),
    "estrutura": (1.0, "organização e estrutura do código", 1.5, "boa organização de código"),
    "boas_praticas": (0.5, "boas práticas de programação", 0.8, "boas práticas bem aplicadas"),
}


def media_das_questoes(avaliacoes: list[Avaliacao]) -> float:
    """Média das notas das questões, de 0 a 10."""
    if not avaliacoes:
        return 0.0
    return sum(avaliacao.nota for avaliacao in avaliacoes) / len(avaliacoes)


def calcular_nota_final(media: float) -> int:
    """Converte a média das questões (0 a 10) em nota final (0 a 100)."""
    return round(media * 10)


def classificar(nota_final: int) -> str:
    if nota_final >= 90:
        return "EXCELENTE"
    if nota_final >= 70:
        return "BOM"
    if nota_final >= 50:
        return "REGULAR"
    return "INSUFICIENTE"


def gerar_feedback_geral(avaliacoes: list[Avaliacao]) -> str:
    """Resume pontos fortes e pontos a melhorar com base na média de cada critério."""
    if not avaliacoes:
        return "Sem avaliações."

    pontos_fortes = []
    pontos_a_melhorar = []

    for criterio in CRITERIOS:
        media = sum(avaliacao.pontos[criterio.campo] for avaliacao in avaliacoes) / len(avaliacoes)
        limite_fraco, problema, limite_forte, ponto_forte = _LIMIARES_FEEDBACK[criterio.campo]

        if media < limite_fraco:
            pontos_a_melhorar.append(f"{problema} (média abaixo de {limite_fraco:g}/{criterio.maximo})")
        if media >= limite_forte:
            pontos_fortes.append(ponto_forte)

    partes = []
    if pontos_fortes:
        partes.append(f"Pontos positivos: {', '.join(pontos_fortes)}.")
    if pontos_a_melhorar:
        partes.append(f"Áreas para melhoria: {', '.join(pontos_a_melhorar)}.")
    partes.append(_recomendacao(media_das_questoes(avaliacoes)))

    return " ".join(partes)


def _recomendacao(media: float) -> str:
    if media < 5:
        return "Recomendação: revise std::array, std::vector, constexpr e range-based for."
    if media < 7:
        return (
            "Recomendação: bom progresso! Foque no uso correto de .at(), "
            "begin()/end() e passagem por referência."
        )
    return "Ótimo desempenho! Continue explorando algoritmos STL como std::sort, std::find e std::transform."
