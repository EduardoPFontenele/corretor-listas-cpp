#include <iostream>
#include <array>

int main() {
    std::array<std::array<int, 3>, 3> pontos3D = {{
        {1, 0, 0},
        {0, 1, 0},
        {0, 0, 1}
    }};

    // Range-based for aninhado correto
    int idx = 1;
    for (const auto& ponto : pontos3D) {
        std::cout << "Ponto " << idx++ << ": (";
        bool primeiro = true;
        for (const int& coord : ponto) {
            if (!primeiro) std::cout << ", ";
            std::cout << coord;
            primeiro = false;
        }
        std::cout << ")\n";
    }

    // FALTOU: calcular e imprimir as distancias entre os pontos

    return 0;
}
