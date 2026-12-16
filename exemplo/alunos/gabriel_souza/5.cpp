#include <iostream>
#include <array>
#include <cmath>

int main() {
    std::array<std::array<int, 3>, 3> pontos3D = {{
        {1, 0, 0},
        {0, 1, 0},
        {0, 0, 1}
    }};

    std::cout << "Coordenadas dos pontos:\n";
    int idx = 1;
    for (const auto& ponto : pontos3D) {
        std::cout << "  Ponto " << idx++ << ": (";
        bool primeiro = true;
        for (const int& coord : ponto) {
            if (!primeiro) std::cout << ", ";
            std::cout << coord;
            primeiro = false;
        }
        std::cout << ")\n";
    }

    auto distancia = [](const std::array<int,3>& a, const std::array<int,3>& b) {
        return std::sqrt(
            std::pow(b[0]-a[0], 2) +
            std::pow(b[1]-a[1], 2) +
            std::pow(b[2]-a[2], 2)
        );
    };

    std::cout << "\nDistancia Ponto 1 -> Ponto 2: " << distancia(pontos3D[0], pontos3D[1]) << "\n";
    std::cout << "Distancia Ponto 2 -> Ponto 3: " << distancia(pontos3D[1], pontos3D[2]) << "\n";

    return 0;
}
