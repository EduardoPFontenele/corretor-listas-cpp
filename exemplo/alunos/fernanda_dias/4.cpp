#include <iostream>
#include <vector>

// ERRO GRAVE: recebe por valor, nao por referencia
// As modificacoes se perdem ao sair da funcao
void converterParaEuro(std::vector<double> vendas, double taxa) {
    for (int i = 0; i < static_cast<int>(vendas.size()); i++) {
        vendas.at(i) = vendas.at(i) * taxa;
    }
}

int main() {
    constexpr double TAXA_CONVERSAO = 0.93;
    std::vector<double> vendas = {100.0, 50.0, 200.0};

    std::cout << "Vendas antes:\n";
    for (const double& v : vendas) {
        std::cout << "  R$ " << v << "\n";
    }

    converterParaEuro(vendas, TAXA_CONVERSAO);

    // Imprime sem saber que nada mudou
    std::cout << "Vendas depois:\n";
    for (const double& v : vendas) {
        std::cout << "  EUR " << v << "\n";
    }

    return 0;
}
