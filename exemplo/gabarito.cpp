// gabarito.cpp — Solucoes de referencia — Lista 4 (2025/2)
// Universidade Federal de Mato Grosso — Programacao 2

#include <iostream>
#include <array>
#include <vector>
#include <string>
#include <algorithm>
#include <cmath>

// ==================== QUESTAO 1 ====================

void questao1() {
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
}

// ==================== QUESTAO 2 ====================

void questao2() {
    std::vector<int> leiturasTemp;

    leiturasTemp.push_back(65);
    leiturasTemp.push_back(70);
    leiturasTemp.push_back(72);

    std::cout << "Tamanho atual: " << leiturasTemp.size() << "\n";

    leiturasTemp.push_back(85);

    std::cout << "Ultima leitura (critica): " << leiturasTemp.back() << "\n";

    leiturasTemp.pop_back();

    std::cout << "Leituras finais de temperatura:\n";
    for (const int& temp : leiturasTemp) {
        std::cout << "  " << temp << "\n";
    }
}

// ==================== QUESTAO 3 ====================

void questao3() {
    std::array<int, 6> pontuacoes = {520, 780, 610, 430, 900, 310};
    int pontuacaoAlvo = 610;

    std::sort(begin(pontuacoes), end(pontuacoes));

    std::cout << "Pontuacoes ordenadas:\n";
    for (const int& p : pontuacoes) {
        std::cout << "  " << p << "\n";
    }

    bool encontrado = std::binary_search(begin(pontuacoes), end(pontuacoes), pontuacaoAlvo);
    if (encontrado) {
        std::cout << "Pontuacao " << pontuacaoAlvo << " foi alcancada!\n";
    } else {
        std::cout << "Pontuacao " << pontuacaoAlvo << " nao foi alcancada.\n";
    }
}

// ==================== QUESTAO 4 ====================

void converterParaEuro(std::vector<double>& vendas, double taxa) {
    for (int i = 0; i < static_cast<int>(vendas.size()); i++) {
        vendas.at(i) = vendas.at(i) * taxa;
    }
}

void questao4() {
    constexpr double TAXA_CONVERSAO = 0.93;
    std::vector<double> vendas = {100.0, 50.0, 200.0};

    std::cout << "Vendas em Reais (antes):\n";
    for (const double& v : vendas) {
        std::cout << "  R$ " << v << "\n";
    }

    converterParaEuro(vendas, TAXA_CONVERSAO);

    std::cout << "Vendas em Euros (depois):\n";
    for (const double& v : vendas) {
        std::cout << "  EUR " << v << "\n";
    }
}

// ==================== QUESTAO 5 ====================

void questao5() {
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
}

// ==================== MAIN ====================

int main() {
    std::cout << "--- Q1 ---\n"; questao1();
    std::cout << "--- Q2 ---\n"; questao2();
    std::cout << "--- Q3 ---\n"; questao3();
    std::cout << "--- Q4 ---\n"; questao4();
    std::cout << "--- Q5 ---\n"; questao5();
    return 0;
}
