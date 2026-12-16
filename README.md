# Corretor Automático de Listas de C++ com LLM

Ferramenta que corrige listas de exercícios de C++ combinando **compilação real** do código do aluno com **avaliação por um modelo de linguagem** (Llama 3.1 via API da Groq). Cada questão recebe uma nota por rubrica e um comentário; no fim, o professor vê o resultado no navegador e pode baixar um relatório do aluno.

O objetivo é reduzir o tempo de correção de listas em disciplinas de programação sem abrir mão de um critério consistente e explicável para cada nota.

## Como funciona

```mermaid
flowchart TD
    L["Lista de exercícios<br/>PDF ou TXT"] --> E["enunciados.py<br/>separa as questões"]
    G["gabarito.cpp"] --> S["gabarito.py<br/>separa as soluções"]
    E --> Q{{"Para cada questão N"}}
    S --> Q
    Q --> A{"Entregou N.cpp?"}
    A -- não --> Z["Nota 0<br/>sem consultar o LLM"]
    A -- sim --> C["compilador.py<br/>g++ -std=c++17 -Wall"]
    C --> LLM["avaliador_llm.py<br/>Llama 3.1 via Groq"]
    LLM -- "falha ou JSON inválido<br/>até 3 tentativas" --> LLM
    LLM --> J["JSON validado<br/>pontos limitados à rubrica"]
    J --> N["nota.py<br/>média, nota final e feedback geral"]
    Z --> N
    N --> W["Página de resultado"]
    N --> R["relatorio.py<br/>relatório .txt"]
```

1. **Enunciados** (`corretor/enunciados.py`): lê a lista com `pdfplumber` (ou um `.txt`), recompõe os acentos que o PDF separa das letras e divide o texto nas questões.
2. **Gabarito** (`corretor/gabarito.py`): separa o `gabarito.cpp` em uma solução de referência por questão.
3. **Compilação** (`corretor/compilador.py`): compila cada arquivo do aluno separadamente com `g++`, com tempo limite. Erros e avisos entram no prompt e no resultado.
4. **Avaliação** (`corretor/avaliador_llm.py` + `corretor/prompts/avaliacao_questao.txt`): envia enunciado, gabarito, código do aluno e resultado da compilação. O prompt define a rubrica, o que aceitar e o que penalizar, e exige resposta **somente em JSON**.
5. **Validação e robustez**: cada critério do JSON é limitado à sua faixa de pontos e a nota da questão é recalculada. Falhas de conexão, limite de requisições ou respostas inválidas geram novas tentativas com espera progressiva; uma chave de API inválida interrompe a correção com uma mensagem clara.
6. **Nota e relatório** (`corretor/nota.py`, `corretor/relatorio.py`): calcula a média, a classificação e um feedback geral com pontos fortes e pontos a melhorar.

Tudo é orquestrado por `corretor/pipeline.py`. A rubrica e as estruturas de dados trocadas entre as etapas ficam em `corretor/modelos.py`.

## Rubrica

Cada questão vale de 0 a 10 pontos:

| Critério | Pontos | O que avalia |
|---|---|---|
| Lógica | 0–4 | Todos os passos do enunciado implementados corretamente |
| STL / C++ moderno | 0–3 | Uso dos recursos pedidos (`constexpr`, `std::array`, `std::vector`, `.at()`, range-based for, algoritmos STL) |
| Estrutura | 0–2 | Organização e legibilidade |
| Boas práticas | 0–1 | Nomes descritivos, variáveis inicializadas, sem *magic numbers* |

A nota final vai de 0 a 100 (média das questões × 10) e recebe uma classificação: **Excelente** (90 ou mais), **Bom** (70 a 89), **Regular** (50 a 69) ou **Insuficiente** (abaixo de 50).

## Interface web

O site é feito só com HTML e CSS, servido por um pequeno servidor Flask (`app.py`) que recebe os arquivos e chama o mesmo pacote `corretor` usado pela linha de comando.

```mermaid
sequenceDiagram
    actor P as Professor
    participant N as Navegador
    participant F as app.py (Flask)
    participant C as pacote corretor
    participant G as g++
    participant L as API da Groq

    P->>N: escolhe a lista, o gabarito e a pasta do aluno
    N->>F: POST /corrigir com os arquivos
    F->>C: corrigir_aluno()
    loop para cada questão
        C->>G: compila N.cpp
        G-->>C: sucesso, avisos ou erros
        C->>L: prompt com enunciado, gabarito, código e compilação
        L-->>C: pontuação em JSON
    end
    C-->>F: resultado do aluno e relatório salvo em saida/
    F-->>N: página de resultado
    P->>N: clica em Baixar relatório
    N->>F: GET /relatorios/relatorio_aluno.txt
```

- **Página inicial:** três passos para enviar os arquivos; cada número vira ✓ quando o arquivo é escolhido.
- **Resultado:** a nota final circulada em vermelho, como numa prova corrigida, e a lista de questões com o título de cada exercício. Ao abrir uma questão aparecem a pontuação por critério, o comentário, os erros de compilação e o enunciado.
- **Segurança:** a chave da API fica só no servidor (variável `GROQ_API_KEY`) e nunca vai para o navegador. Os arquivos enviados ficam numa pasta temporária, apagada ao fim da correção, e o envio é limitado a 20 MB. O servidor atende apenas a própria máquina; não o exponha na internet sem autenticação, pois qualquer pessoa poderia gastar sua cota da Groq.

## Como executar

Pré-requisitos: Python 3.10+, `g++` no PATH e uma chave de API da Groq (gratuita em https://console.groq.com).

**Windows (PowerShell)**

```powershell
git clone https://github.com/EduardoPFontenele/corretor-listas-cpp
cd corretor-listas-cpp
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
$env:GROQ_API_KEY="sua-chave-aqui"
.\.venv\Scripts\python app.py
```

**Linux / macOS**

```bash
git clone https://github.com/EduardoPFontenele/corretor-listas-cpp
cd corretor-listas-cpp
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export GROQ_API_KEY="sua-chave-aqui"
python app.py
```

Abra **http://127.0.0.1:5000** no navegador e mantenha o terminal aberto enquanto usa o site (para encerrar, **Ctrl + C**). Para testar, use os arquivos da pasta `exemplo/`.

> Nunca coloque a chave da API no código ou no README. Use a variável de ambiente `GROQ_API_KEY`.

**Linha de comando** (alternativa ao site, útil para scripts):

```bash
python main.py --lista exemplo/lista-4-prog2.pdf --gabarito exemplo/gabarito.cpp --aluno exemplo/alunos/fernanda_dias
```

O relatório é salvo em `saida/relatorio_<aluno>.txt` (outra pasta pode ser escolhida com `--saida`).

## Formato das entradas

**Lista de exercícios** (PDF ou TXT): cada questão começa com um cabeçalho `Exercício N:` ou `Questão N`. O texto antes da primeira questão (título, introdução) é ignorado. Para conferir o que foi extraído de um PDF:

```bash
python -m corretor.enunciados exemplo/lista-4-prog2.pdf
```

**Gabarito**: um único `.cpp` em que cada solução começa com um marcador. O `main()` no fim do arquivo é ignorado.

```cpp
// ==================== QUESTAO 1 ====================
void questao1() {
    // solução de referência
}
```

**Pasta do aluno**: um arquivo por questão, nomeado pelo número. O nome da pasta vira o nome do aluno no resultado.

```
fernanda_dias/
├── 1.cpp
├── 2.cpp
├── 3.cpp
└── 5.cpp   <- questão 4 ausente = nota 0 automaticamente
```

A pasta `exemplo/` traz uma lista real, o gabarito e entregas de três alunos fictícios.

## Testes

Os testes cobrem tudo o que não depende da API: extração da lista e correção de acentos, gabarito, compilação, leitura do JSON, nota, o pipeline completo e a interface web, com um avaliador falso no lugar do LLM.

```bash
pip install pytest
python -m pytest
```

## Estrutura do projeto

```
corretor-listas-cpp/
├── app.py                   # interface web (servidor Flask)
├── main.py                  # interface de linha de comando
├── requirements.txt
├── templates/               # páginas HTML: base, formulário e resultado
├── static/estilo.css        # estilo das páginas
├── corretor/                # lógica da correção, usada pelas duas interfaces
│   ├── pipeline.py          # orquestra a correção de um aluno
│   ├── modelos.py           # rubrica e estruturas de dados compartilhadas
│   ├── enunciados.py        # lê a lista (PDF/TXT) e separa as questões
│   ├── gabarito.py          # separa as soluções de referência
│   ├── compilador.py        # compila cada resposta com g++
│   ├── avaliador_llm.py     # avaliação via LLM (Groq)
│   ├── nota.py              # nota final, classificação e feedback geral
│   ├── relatorio.py         # gera e salva o relatório .txt
│   └── prompts/
│       └── avaliacao_questao.txt
├── tests/
│   ├── conftest.py          # avaliador falso compartilhado pelos testes
│   ├── test_corretor.py     # etapas da correção
│   └── test_web.py          # interface web
└── exemplo/                 # lista, gabarito e alunos fictícios para testar
```

## Tecnologias

Python · Flask · HTML/CSS · API da Groq (`llama-3.1-8b-instant`) · pdfplumber · g++ · pytest
