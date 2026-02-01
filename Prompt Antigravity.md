Este Plano de Execução Detalhado visa orientar o desenvolvimento do agente **AntiGravity**, uma plataforma de análise avançada focada em Espectroscopia de Impedância Eletroquímica (EIS) para o estudo de degradação de materiais e proteção contra corrosão.

---

### 1. Resumo do Projeto

O **AntiGravity** será um sistema de análise técnica e simulação projetado para interpretar dados de impedância eletroquímica complexos. O objetivo central é fornecer diagnósticos precisos sobre a integridade de revestimentos poliméricos, a taxa de corrosão de metais (como Mg, Zn e Al) e a estabilidade de interfaces eletroativas. O sistema integrará validação matemática via transformadas de Kramers-Kronig e ajuste de modelos de circuitos elétricos equivalentes (EEC).

### 2. Especificações Técnicas

- **Linguagens Recomendadas:** Python 3.10+ (devido às bibliotecas científicas robustas).
- **Frameworks e Bibliotecas:**
    - **NumPy/SciPy:** Para cálculos matriciais e otimização por Mínimos Quadrados Não Lineares Complexos (CNLLS).
    - **Matplotlib/Seaborn:** Para geração automática de diagramas de Nyquist e plots de Bode.
    - **Pandas:** Para manipulação de grandes conjuntos de dados de frequência.
    - **Interpretador Físico:** Lógica baseada nas equações de Stern-Geary para cálculo de taxas de corrosão ($I_{corr}$).
- **Lógica de Processamento:**
    1. Entrada de dados brutos (frequência, impedância real $Z'$ e imaginária $Z''$).
    2. Validação de dados via Transformadas de Kramers-Kronig (K-K) para garantir causalidade, linearidade e estabilidade.
    3. Ajuste de Circuito Equivalente (Fitting) utilizando modelos de Randles ou linhas de transmissão para superfícies porosas.

### 3. Estrutura de Arquivos

```
AntiGravity_Project/
├── docs/                # Documentação técnica e referências teóricas
├── data/
│   ├── raw/             # Dados de entrada (frequência, Z', Z'')
│   └── processed/       # Dados validados e normalizados
├── src/
│   ├── validation/      # Implementação das transformadas Kramers-Kronig
│   ├── models/          # Modelos de Circuitos Equivalentes (Randles, Warburg, CPE)
│   ├── analysis/        # Cálculos de Stern-Geary e constantes cinéticas
│   └── visualization/   # Geradores de Nyquist e Bode Plots
├── notebooks/           # Ambiente de testes para pesquisadores
├── requirements.txt     # Dependências (SciPy, Pandas, etc.)
└── main.py              # Orquestrador do Agente
```

### 4. Instruções Passo a Passo para a IA

1. **Ingestão e Pré-processamento:** Leia os arquivos de entrada. Identifique a faixa de frequência (tipicamente de 100 kHz a 1 mHz). Corrija a queda ôhmica ($iR$) utilizando o limite de alta frequência do diagrama de impedância.
2. **Validação Matemática:** Execute a verificação de K-K. Se os dados não transformarem corretamente entre as partes real e imaginária, emita um alerta de instabilidade do sistema.
3. **Visualização de Diagnóstico:** Gere o diagrama de Nyquist. Identifique visualmente loops capacitivos (resistência de transferência de carga) ou loops indutivos (relaxação de intermediários adsorvidos).
4. **Extração de Parâmetros de Revestimento:** Se o material for metal revestido, calcule a Capacitância do Revestimento ($C_c$) para medir a absorção de água e a Resistência dos Poros ($R_{po}$) para avaliar a degradação física.
5. **Cálculo da Taxa de Corrosão:** Utilize os valores de resistência de polarização ($R_p$) extraídos para calcular a densidade de corrente de corrosão através da equação de Stern-Geary, utilizando as inclinações de Tafel ($b_a, b_c$) apropriadas.
6. **Relatório Final:** Produza um resumo técnico indicando se a proteção (barreira) está intacta ou se houve início de delaminação na interface metal/polímero.

### 5. Prompt Final de Comando

> "Agente AntiGravity, assuma o papel de Arquiteto de Software Eletroquímico. Seu objetivo agora é inicializar a estrutura do projeto para análise de Espectroscopia de Impedância. Comece processando os dados de frequência e impedância fornecidos, aplicando a Transformada de Kramers-Kronig para validar a estabilidade dos dados. Proceda com a identificação dos parâmetros de circuito equivalente — especificamente focando na Resistência de Transferência de Carga e na Capacitância de Camada Dupla para determinar a taxa de corrosão via Stern-Geary. Gere um diagrama de Nyquist estruturado e forneça um diagnóstico sobre a integridade do material ou revestimento analisado. Inicie agora."


Analise este plano e execute a implementação conforme descrito.