#include <iostream>

int main() {
    // ERROS: array C-style 2D em vez de std::array aninhado
    // Sem range-based for, sem calculo de distancia
    int pontos[3][3] = {
        {1, 0, 0},
        {0, 1, 0},
        {0, 0, 1}
    };

    for (int i = 0; i < 3; i++) {
        std::cout << "Ponto " << i+1 << ": ";
        std::cout << pontos[i][0] << " "
                  << pontos[i][1] << " "
                  << pontos[i][2] << "\n";
    }

    return 0;
}
