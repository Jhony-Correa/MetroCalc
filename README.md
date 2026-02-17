## MetroCalc - Cálculo de Incerteza Metrológica

Sistema web para automação de cálculos de incerteza de medição conforme o GUM 
(Guia para a Expressão da Incerteza de Medição). O sistema processa dados de 
repetitividade (Tipo A) e fontes externas (Tipo B), gerando um relatório detalhado 
em PDF com as memórias de cálculo.

## Tecnologias utilizadas

- Python (Lógica de backend)
- Flask (Framework web)
- SciPy (Cálculos estatísticos e distribuição t-Student)
- FPDF (Geração dinâmica de relatórios em PDF)
- HTML / CSS (Interface responsiva e moderna)
- JavaScript (Validação de dados e manipulação dinâmica do DOM)

## Funcionalidades

- Cálculo de Incerteza Tipo A: Suporte para análise de repetitividade simples ou comparativa (Padrão vs. Objeto).
- Incerteza Tipo B Dinâmica: Adição de múltiplas fontes com distribuições Normal, Retangular, Triangular ou Digital.
- Cálculos Automáticos: - Desvio padrão e média.
- - Graus de liberdade efetivos (Welch-Satterthwaite).
- - Fator de cobertura ($k$) automático baseado na tabela t-Student.
- Exportação em PDF: Relatório completo contendo o passo a passo matemático das fórmulas aplicadas.
- Interface Inteligente: Adição dinâmica de campos e validação de consistência numérica (mínimo de leituras, divisores válidos).

## Preview

### Interface Principal
<p align="center">
  <img src="images/principal.png" width="600">
</p>

### Configuração de Fontes de Incerteza
<p align="center">
  <img src="images/preenchido.png" width="600">
</p>

### Relatório Gerado (PDF)
<p align="center">
  <img src="images/pdf1.png" width="600">
  <img src="images/pdf2.png" width="600">
</p>


## Como rodar o projeto

1. Clone o repositório:

```bash
git clone https://github.com/Jhony-Correa/MetroCalc.git
```

2. Entre na pasta:

```bash
cd MetroCalc
```

3. Instale as dependências:

```bash
pip install -r requirements.txt
```

4. Execute:
```bash
python app.py
```

## Estrutura Matemática Aplicada
O sistema automatiza o cálculo de incerteza seguindo o fluxo analítico abaixo:

### 1. Incerteza Tipo A (Repetitividade)
#### Calculada individualmente para o Padrão ($u_{a1}$) e para o Objeto ($u_{a2}$) através do desvio padrão da média:
<p align="center">
  <img src="images/ua.png" width="300">
</p>

### 2. Incerteza Tipo B (Fontes Externas)
#### Normalização das fontes indicadas ($u_{bi}$) de acordo com seus respectivos divisores de distribuição (Normal, Retangular, etc.):
<p align="center">
  <img src="images/ubt.png" width="300">
</p>

### 3. Incerteza Combinada ($u_c$)
#### Soma quadrática dos componentes de incerteza do tipo A (Padrão e Objeto) e do tipo B total:
<p align="center">
  <img src="images/uc.png" width="300">
</p>

### 4. Graus de Liberdade Efetivos ($\nu_{eff}$)
#### Aplicação da fórmula de Welch-Satterthwaite para determinar a confiabilidade do sistema e o fator de cobertura:

<p align="center">
  <img src="images/veff.png" width="300">
</p>

##### Nota: Se o denominador for zero, o sistema assume $\nu_{eff} = \infty$.

### 5. Incerteza Expandida ($U_{ce}$)
#### Resultado final da medição, onde $k$ é derivado da distribuição t-Student com base em $\nu_{eff}$ (ou definido manualmente pelo usuário para casos de infinitude):
<p align="center">
  <img src="images/uce.png" width="300">
</p>

## Autor
Jhony Luis Ozório Corrêa
