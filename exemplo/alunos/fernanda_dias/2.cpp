#include <iostream>
#include <vector>

int main() {
    std::vector<int> leiturasTemp;

    leiturasTemp.push_back(65);
    leiturasTemp.push_back(70);
    leiturasTemp.push_back(72);

    std::cout << "Tamanho atual: " << leiturasTemp.size() << "\n";

    leiturasTemp.push_back(85);

    // ERRO: deveria usar .back(), usa indice manual
    std::cout << "Ultima leitura: " << leiturasTemp[leiturasTemp.size()-1] << "\n";

    leiturasTemp.pop_back();

    // Range-based for correto
    std::cout << "Leituras finais:\n";
    for (const int& t : leiturasTemp) {
        std::cout << "  " << t << "\n";
    }

    return 0;
}
