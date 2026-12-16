#include <iostream>
#include <vector>

int main() {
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

    return 0;
}
