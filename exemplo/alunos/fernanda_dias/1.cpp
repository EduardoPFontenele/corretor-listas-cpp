#include <iostream>
#include <array>

// ERRO: usa #define em vez de constexpr
#define NUM_PRODUTOS 5
#define IMPOSTO 0.15

int main() {
    std::array<double, NUM_PRODUTOS> precosBase;

    // ERRO: preenche com [] em vez de .at()
    for (int i = 0; i < NUM_PRODUTOS; i++) {
        precosBase[i] = 10.0 + i * 5.0;
    }

    // Range-based for correto
    for (const double& preco : precosBase) {
        double precoFinal = preco * (1 + IMPOSTO);
        std::cout << "Preco Final: " << precoFinal << "\n";
    }

    return 0;
}
