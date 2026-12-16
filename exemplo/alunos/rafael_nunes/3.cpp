#include <iostream>
#include <array>
// FALTOU: #include <algorithm>

int main() {
    int pontuacoes[6] = {520, 780, 610, 430, 900, 310};
    int pontuacaoAlvo = 610;

    // ERRO DE COMPILACAO: sort nao definido (sem #include <algorithm>)
    // ERRO: usa array C-style em vez de std::array
    std::sort(pontuacoes, pontuacoes + 6);

    for (int i = 0; i < 6; i++) {
        std::cout << pontuacoes[i] << "\n";
    }

    return 0;
}
