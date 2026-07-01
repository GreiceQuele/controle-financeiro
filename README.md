# 💰 Sistema de Controle Financeiro Pessoal

Sistema de controle financeiro construído com **Python**, **SQL** e **Google Sheets**, que integra captura de dados via planilha com análise automatizada em banco de dados. Desenvolvido usando dados financeiros reais como base de aprendizado prático de ETL, integração de APIs e análise de dados.

> ⚠️ **Nota sobre privacidade:** este repositório usa um conjunto de dados **fictício** para demonstração. Os dados financeiros reais nunca são versionados (protegidos via `.gitignore`).

---

## 📋 Sobre o projeto

O objetivo é ter um retrato **fiel** da situação financeira, distribuído entre três contas (dois bancos + dinheiro em espécie), com controle de reservas, transferências e diferentes formas de pagamento — tudo conferido contra os extratos reais.

O sistema resolve um problema comum: aplicativos de banco mostram cada conta isolada, sem uma visão consolidada que inclua dinheiro vivo, reservas e receitas variáveis (como corridas de aplicativo).

---

## 🏗️ Arquitetura

O sistema é dividido em duas camadas que se comunicam:

```
┌─────────────────────┐         ┌──────────────────────────┐
│   GOOGLE SHEETS      │         │    PYTHON + SQLITE        │
│   (captura de dados) │  ──►    │    (ETL + análise)        │
│                      │   API   │                           │
│  - Lançamentos       │         │  - Limpeza de dados       │
│  - Caixinhas         │         │  - Cálculo de saldos      │
│  - Categorias        │         │  - Relatórios em SQL      │
└─────────────────────┘         └──────────────────────────┘
```

**Camada 1 — Google Sheets:** interface de entrada rápida, acessível pelo celular.

**Camada 2 — Python + SQLite:** lê a planilha via API, limpa os dados, calcula e gera relatórios.

---

## ⚙️ Funcionalidades

- **Importação automática** da planilha via Google Sheets API (sem downloads manuais)
- **Pipeline ETL** que limpa e padroniza os dados (formato monetário brasileiro, datas, espaços)
- **Cálculo de saldo** por conta, considerando receitas, despesas, saldo inicial e transferências
- **Controle de reservas** (caixinhas) separado do saldo disponível
- **Transferências entre contas** com registro de origem e destino
- **Suporte a dinheiro em espécie** como uma conta própria
- **Pagamentos divididos** (parte em espécie, parte digital)
- **Data de corte** para isolar dados históricos incompletos do cálculo de saldo
- **Análise por categoria** em SQL, que se atualiza automaticamente

---

## 🛠️ Tecnologias

| Tecnologia | Uso |
|---|---|
| Python | Linguagem principal do ETL e análise |
| gspread | Integração com a Google Sheets API |
| pandas | Manipulação e limpeza de dados |
| SQLite | Banco de dados local |
| Jupyter Notebook | Análises e visualizações |
| Google Cloud | Conta de serviço para acesso à planilha |

---

## 📂 Estrutura do repositório

```
controle-financeiro/
├── etl_importar_sheets.py     # Script principal (ETL)
├── explorar_dados.ipynb       # Notebook de análise
├── dados_exemplo.csv          # Dataset fictício de demonstração
├── cola_pandas_sql.md         # Referência de pandas + SQL
├── .gitignore                 # Protege dados reais e credenciais
└── README.md
```

---

## 🚀 Como executar

1. Clone o repositório:
   ```bash
   git clone https://github.com/SEU_USUARIO/controle-financeiro.git
   ```

2. Instale as dependências:
   ```bash
   pip install gspread pandas google-auth
   ```

3. Configure suas credenciais do Google Cloud (arquivo `credenciais.json`) e compartilhe sua planilha com a conta de serviço.

4. Execute o ETL:
   ```bash
   python etl_importar_sheets.py
   ```

---

## 💡 Conceitos aplicados

Este projeto demonstra, na prática:

- **ETL (Extract, Transform, Load):** o ciclo completo de extração, limpeza e carga de dados.
- **Integração de APIs:** autenticação segura via conta de serviço.
- **Modelagem de dados:** representação de contas, reservas e transferências.
- **SQL:** consultas com agregação (`GROUP BY`) e funções de janela (`window functions`) para saldos acumulados.
- **Qualidade de dados:** tratamento de inconsistências e validação contra fontes reais.

---

## 📈 Aprendizados

Durante o desenvolvimento, alguns aprendizados centrais:

- A importância de **validar resultados contra a realidade** (extratos bancários).
- Como pequenas inconsistências de dados (acentos, espaços, maiúsculas) afetam cálculos.
- Estratégias para lidar com **dados históricos incompletos** (a solução da data de corte).
- A vantagem de **código que se adapta aos dados** sobre configurações manuais fixas.

---

## 📌 Status

🚧 Em desenvolvimento contínuo — novas funcionalidades e melhorias são adicionadas conforme o uso real revela necessidades.

---

## 📄 Licença

Projeto pessoal de portfólio. Sinta-se à vontade para se inspirar.
