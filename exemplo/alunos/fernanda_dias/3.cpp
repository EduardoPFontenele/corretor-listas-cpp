#include <iostream>
#include <array>
#include <algorithm>

int main() {
    std::array<int, 6> pontuacoes = {520, 780, 610, 430, 900, 310};
    int pontuacaoAlvo = 610;

    std::sort(begin(pontuacoes), end(pontuacoes));

    std::cout << "Pontuacoes ordenadas:\n";
    for (const int& p : pontuacoes) {
        std::cout << "  " << p << "\n";
    }

    // ERRO: usa std::find em vez de std::binary_search (pedido no enunciado)
    auto it = std::find(begin(pontuacoes), end(pontuacoes), pontuacaoAlvo);
    if (it != end(pontuacoes)) {
        std::cout << "Pontuacao " << pontuacaoAlvo << " foi alcancada!\n";
    } else {
        std::cout << "Pontuacao " << pontuacaoAlvo << " nao foi alcancada.\n";
    }

    return 0;
}
