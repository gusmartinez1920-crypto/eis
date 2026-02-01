# AntiGravity-EIS: Sistema Avançado de Caracterização Eletroquímica 🧪⚡

O **AntiGravity-EIS** é um framework de análise de alto desempenho projetado para interpretar dados de **Espectroscopia de Impedância Eletroquímica (EIS)**. Ele foca no diagnóstico de corrosão metálica e na avaliação da integridade de revestimentos poliméricos com rigor científico de nível laboratorial.

---

## 🚀 Funcionalidades Científicas Avançadas

Diferente de ferramentas de análise básica, este sistema implementa protocolos avançados de validação e modelagem:

### 1. Validação por Consistência Linear (Lin-KK)

Implementação do método **Lin-KK** (baseado em série de Voigt) para validação de dados.

- **Rigor:** Verifica se os dados obedecem aos critérios de causalidade, linearidade e estabilidade.
- **Análise de Resíduos:** Gera erros percentuais por ponto de frequência, permitindo identificar artefatos experimentais ou instabilidade do sistema.

### 2. Seleção Inteligente de Modelo (AIC Selection)

Uso do **Akaike Information Criterion (AIC)** para seleção automática de circuitos equivalentes.

- **Decisão Autônoma:** O sistema avalia se os dados pedem um modelo simples (**Randles**) ou um modelo de duas constantes de tempo (**Dual Randles** para metais revestidos).
- **Prevenção de Overfitting:** Escolhe o modelo fisicamente mais robusto com o menor número de parâmetros necessários.

### 3. Análise de Corrosão e Revestimentos

- **Cinética:** Cálculo de taxa de corrosão (mm/ano) via equação de **Stern-Geary**.
- **Coatings:** Extração de resistência de poros ($R_{po}$) e capacitância do revestimento ($C_c$) via modelo de Poros de Brasher-Kingsbury.
- **Materiais Suportados:** Mg, Zn, Al, Fe (Aço 1020), Cu.

---

## 🛠️ Como Utilizar

### 1. Preparação dos Dados

Seus dados devem estar em CSV com as colunas: `Frequency_Hz`, `Z_real_ohm`, `Z_imag_ohm`.

### 2. Execução

```powershell
python main.py
```

### 3. Fluxo de Processamento

1. **Load:** Leitura e normalização.
2. **Lin-KK:** Checagem de integridade dos dados (Tolerância < 8%).
3. **AIC Fit:** Ajuste e seleção do melhor circuito equivalente.
4. **Analysis:** Cálculo de $i_{corr}$, $CR$ (Taxa de Corrosão) e absorção de água no coating.
5. **Output:** Geração de Nyquist/Bode e exportação para **Origin**.

---

## 📂 Estrutura de Arquivos

```
├── main.py              # Orquestrador do pipeline
├── src/
│   ├── validation/      # Algoritmo Lin-KK (RC Voigt)
│   ├── models/          # Circuitos (Randles, Dual, CPE, Warburg)
│   ├── analysis/        # Stern-Geary e cinética de corrosão
│   └── visualization/   # Plots profissionais e exportação CSV
└── data/
    ├── raw/             # Dados experimentais (.csv)
    └── processed/       # Gráficos e resultados para publicação
```

---

## 🎓 Didática e Base Teórica

O sistema automatiza a lógica de um especialista em eletroquímica:

- **Rp (Resistência de Polarização):** Extraída diretamente do ajuste do circuito, descontando a queda ôhmica ($R_s$).
- **CPE (Elemento de Fase Constante):** Utilizado para modelar a não-idealidade da interface (efeitos de rugosidade e heterogeneidade).
- **Protective Efficiency:** Cálculo percentual da capacidade do revestimento em retardar o transporte de massa.

---
**Protocolo:** AntiGravity-EIS v2.1 (Lin-KK & AIC Support)  
**Desenvolvido para:** Fortalecer a Pesquisa em Corrosão e Sustentabilidade de Materiais.
