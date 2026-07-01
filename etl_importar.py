"""
ETL - Importa os lançamentos da planilha para um banco SQLite.

ETL = Extract (extrair) -> Transform (transformar) -> Load (carregar).
É o caminho que todo dado percorre da origem (planilha) até um lugar
onde dá pra consultar e analisar com SQL (banco de dados).

Como usar:
1. No Google Sheets: Arquivo -> Fazer download -> Microsoft Excel (.xlsx)
2. Salve o arquivo na MESMA pasta deste script
3. No terminal:  pip install pandas openpyxl
4. Rode:         python etl_importar.py
"""

import pandas as pd
import sqlite3

# ----------------------------- CONFIGURAÇÃO -----------------------------
ARQUIVO_EXCEL = "Controle_Financeiro.xlsx"   # nome do arquivo baixado
ABA = "Lançamentos"                          # aba que tem os dados
BANCO = "financas.db"                        # banco que será criado
TABELA = "transacoes"                        # tabela dentro do banco


# ------------------------------- 1. EXTRACT -----------------------------
# Lê a aba "Lançamentos" da planilha e joga numa estrutura do pandas (DataFrame).
df = pd.read_excel(ARQUIVO_EXCEL, sheet_name=ABA)


# ------------------------------ 2. TRANSFORM ----------------------------
# Renomeia as colunas para nomes "limpos" (sem espaço, acento ou maiúscula).
# Isso é uma boa prática: nomes de coluna de banco devem ser simples.
df = df.rename(columns={
    "Data": "data",
    "Tipo": "tipo",
    "Valor": "valor",
    "Categoria": "categoria",
    "Forma de Pagamento": "forma_pagamento",
    "Descrição": "descricao",
    "Observação": "observacao",
})

# Remove as linhas vazias da planilha (que não têm data nem valor).
df = df.dropna(subset=["data", "valor"])

# Padroniza a data no formato ISO (AAAA-MM-DD), que é o padrão em bancos de dados.
df["data"] = pd.to_datetime(df["data"], dayfirst=True, errors="coerce").dt.strftime("%Y-%m-%d")

# Garante que o valor é número (se vier algo inválido, vira "nada" e é descartado).
df["valor"] = pd.to_numeric(df["valor"], errors="coerce")

# Descarta qualquer linha que tenha ficado sem data ou sem valor válido.
df = df.dropna(subset=["data", "valor"])

# Tira espaços sobrando nos textos e troca vazios por "".
for col in ["tipo", "categoria", "forma_pagamento", "descricao", "observacao"]:
    df[col] = df[col].astype(str).str.strip().replace("nan", "")


# -------------------------------- 3. LOAD -------------------------------
# Abre (ou cria, se não existir) o banco SQLite.
conn = sqlite3.connect(BANCO)
cur = conn.cursor()

# Cria a tabela, se ainda não existir. Este é o "esquema" - a fundação de tudo.
cur.execute(f"""
CREATE TABLE IF NOT EXISTS {TABELA} (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    data            TEXT NOT NULL,
    tipo            TEXT NOT NULL,
    valor           REAL NOT NULL,
    categoria       TEXT,
    forma_pagamento TEXT,
    descricao       TEXT,
    observacao      TEXT
)
""")

# Estratégia simples para começar: "recarga total".
# Limpa a tabela e importa tudo de novo a cada execução.
# Assim, rodar o script duas vezes nunca duplica os dados.
cur.execute(f"DELETE FROM {TABELA}")

# Insere o DataFrame inteiro na tabela.
df.to_sql(TABELA, conn, if_exists="append", index=False)
conn.commit()


# --------------------------- CONFERÊNCIA (SQL) --------------------------
# Aqui a mágica: os MESMOS números do seu Resumo, agora calculados com SQL.
total = cur.execute(f"SELECT COUNT(*) FROM {TABELA}").fetchone()[0]
receitas = cur.execute(f"SELECT SUM(valor) FROM {TABELA} WHERE tipo='Receita'").fetchone()[0] or 0
despesas = cur.execute(f"SELECT SUM(valor) FROM {TABELA} WHERE tipo='Despesa'").fetchone()[0] or 0

print(f"\n{total} transações importadas com sucesso!\n")
print(f"Total de Receitas: R$ {receitas:,.2f}")
print(f"Total de Despesas: R$ {despesas:,.2f}")
print(f"Saldo:             R$ {receitas - despesas:,.2f}\n")

print("Despesas por categoria:")
for categoria, soma in cur.execute(f"""
    SELECT categoria, SUM(valor) AS total
    FROM {TABELA}
    WHERE tipo = 'Despesa'
    GROUP BY categoria
    ORDER BY total DESC
"""):
    print(f"  {categoria:<25} R$ {soma:,.2f}")

conn.close()
