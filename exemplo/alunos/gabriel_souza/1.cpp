#include <iostream>
#include <array>

int main() {
    constexpr int    NUM_PRODUTOS = 5;
    constexpr double IMPOSTO      = 0.15;

    std::array<double, NUM_PRODUTOS> precosBase;

    for (int i = 0; i < NUM_PRODUTOS; i++) {
        precosBase.at(i) = 10.0 + i * 5.0;
    }

    std::cout << "Precos finais (com imposto de " << IMPOSTO * 100 << "%):\n";
    for (const double& preco : precosBase) {
        double precoFinal = preco * (1 + IMPOSTO);
        std::cout << "  Preco Base: " << preco
                  << " -> Preco Final: " << precoFinal << "\n";
    }

    return 0;
}
