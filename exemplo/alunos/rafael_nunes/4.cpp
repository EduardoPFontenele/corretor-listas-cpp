#include <iostream>
#include <vector>

// ERRO: sem referencia, sem constexpr, usa [] em vez de .at()
void converter(std::vector<double> v) {
    double taxa = 0.93;
    for (int i = 0; i < v.size(); i++) {
        v[i] = v[i] * taxa;
    }
}

int main() {
    std::vector<double> vendas = {100.0, 50.0, 200.0};
    converter(vendas);

    // Nao imprime antes nem depois corretamente
    // Nao percebe que os valores nao mudaram
    for (int i = 0; i < vendas.size(); i++) {
        std::cout << vendas[i] << "\n";
    }

    return 0;
}
