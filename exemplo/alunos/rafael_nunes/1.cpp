#include <iostream>

int main() {
    // ERROS: array C-style, sem constexpr, sem std::array, sem .at()
    int N = 5;
    double imposto = 0.15;
    double precosBase[5] = {10.0, 15.0, 20.0, 25.0, 30.0};

    for (int i = 0; i < N; i++) {
        std::cout << precosBase[i] * (1 + imposto) << "\n";
    }

    return 0;
}
