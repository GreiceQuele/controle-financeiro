"""
ETL - Importa do Google Sheets para o SQLite e calcula a situação real.

Lê duas abas:
  - "Lançamentos" (coluna Banco; tipos: Saldo inicial, Receita, Despesa, Transferencia)
  - "Caixinhas" (reservas)

CONCEITO DE DATA DE CORTE:
  - O SALDO de cada banco considera só o saldo inicial + lançamentos
    a partir de DATA_CORTE. (Antes disso o histórico de bancos estava
    incompleto - faltavam transferências - então não entra no saldo.)
  - As ANÁLISES (receitas, despesas, categorias) usam TODO o histórico.

Mostra, por banco e no total: Saldo livre, Reservado e Total.
"""

import gspread
import pandas as pd
import sqlite3
from google.oauth2.service_account import Credentials

# ----------------------------- CONFIGURAÇÃO -----------------------------
CREDENCIAIS = "credenciais.json"
ID_PLANILHA = "1onxoa-clqWRokLtduQXPmkkF2VVRR6ERiA43qwzFixs"  # confira se é a sua ID
ABA_LANCAMENTOS = "Lançamentos"
ABA_CAIXINHAS = "Caixinhas"
BANCO = "financas.db"
DATA_CORTE = "2026-06-23"   # saldo conta a partir desta data (formato AAAA-MM-DD)


# ------------------------- FUNCAO DE LIMPEZA ----------------------------
def limpar_valor(v):
    """Tira 'R$' e espacos e converte o formato brasileiro (1.234,56) em numero."""
    s = str(v).replace("R$", "").replace(" ", "").strip()
    if s == "":
        return None
    if "," in s:
        s = s.replace(".", "").replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


# ------------------------------- 1. EXTRACT -----------------------------
ESCOPOS = [
    "https://www.googleapis.com/auth/spreadsheets.readonly",
    "https://www.googleapis.com/auth/drive.readonly",
]
credenciais = Credentials.from_service_account_file(CREDENCIAIS, scopes=ESCOPOS)
cliente = gspread.authorize(credenciais)
planilha = cliente.open_by_key(ID_PLANILHA)

df = pd.DataFrame(planilha.worksheet(ABA_LANCAMENTOS).get_all_records())
caix = pd.DataFrame(planilha.worksheet(ABA_CAIXINHAS).get_all_records())
df.columns = df.columns.str.strip()
caix.columns = caix.columns.str.strip()


# --------------------- 2. TRANSFORM (lancamentos) -----------------------
df = df.rename(columns={
    "Data": "data", "Tipo": "tipo", "Valor": "valor", "Categoria": "categoria",
    "Forma de Pagamento": "forma_pagamento", "Descrição": "descricao",
    "Observação": "observacao", "Banco": "banco",
})
df["data"] = df["data"].replace("", pd.NA)
df["valor"] = df["valor"].apply(limpar_valor)
df = df.dropna(subset=["data", "valor"])
df["data"] = pd.to_datetime(df["data"], dayfirst=True, errors="coerce").dt.strftime("%Y-%m-%d")
df = df.dropna(subset=["data"])
for col in ["tipo", "categoria", "forma_pagamento", "descricao", "observacao", "banco"]:
    df[col] = df[col].astype(str).str.strip().replace("nan", "")


# --------------------- 2b. TRANSFORM (caixinhas) ------------------------
caix = caix.rename(columns={"Banco": "banco", "Caixinha": "caixinha", "Valor": "valor"})
caix["caixinha"] = caix["caixinha"].astype(str).str.strip()
caix = caix[caix["caixinha"] != ""]
caix["valor"] = caix["valor"].apply(limpar_valor)
caix = caix.dropna(subset=["valor"])
caix["banco"] = caix["banco"].astype(str).str.strip()


# -------------------------------- 3. LOAD -------------------------------
conn = sqlite3.connect(BANCO)
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS transacoes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    data TEXT NOT NULL, tipo TEXT NOT NULL, valor REAL NOT NULL,
    categoria TEXT, forma_pagamento TEXT, descricao TEXT, observacao TEXT, banco TEXT
)""")
cur.execute("""
CREATE TABLE IF NOT EXISTS caixinhas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    banco TEXT, caixinha TEXT, valor REAL
)""")

cur.execute("DELETE FROM transacoes")
cur.execute("DELETE FROM caixinhas")
df.to_sql("transacoes", conn, if_exists="append", index=False)
caix.to_sql("caixinhas", conn, if_exists="append", index=False)
conn.commit()


# ----------------------- CONFERENCIA: SITUACAO REAL --------------------
# SALDO: só a partir da DATA_CORTE
relatorio = pd.read_sql(f"""
WITH livre AS (
    SELECT banco,
           SUM(CASE
                 WHEN tipo IN ('Receita','Saldo inicial') THEN valor
                 WHEN tipo='Despesa' THEN -valor
                 WHEN tipo='Transferencia' AND descricao LIKE 'Saída%'   THEN -valor
                 WHEN tipo='Transferencia' AND descricao LIKE 'Entrada%' THEN  valor
                 ELSE 0 END) AS saldo_livre
    FROM transacoes
    WHERE data >= '{DATA_CORTE}'
    GROUP BY banco
),
reserva AS (
    SELECT banco, SUM(valor) AS reservado FROM caixinhas GROUP BY banco
)
SELECT l.banco,
       l.saldo_livre,
       COALESCE(r.reservado, 0) AS reservado,
       l.saldo_livre + COALESCE(r.reservado, 0) AS total
FROM livre l
LEFT JOIN reserva r ON l.banco = r.banco
ORDER BY l.banco
""", conn)

# ANALISE: usa TODO o historico
rd = pd.read_sql("""
SELECT
  SUM(CASE WHEN tipo='Receita' THEN valor ELSE 0 END) AS receitas,
  SUM(CASE WHEN tipo='Despesa' THEN valor ELSE 0 END) AS despesas
FROM transacoes
""", conn)

print(f"\n{len(df)} lancamentos e {len(caix)} caixinhas importados.")
print(f"(Saldo calculado a partir de {DATA_CORTE})\n")
print("=== POR BANCO ===")
for _, l in relatorio.iterrows():
    nome = l['banco'] if l['banco'] else "(sem banco)"
    print(f"\n{nome}")
    print(f"  Saldo livre: R$ {l['saldo_livre']:,.2f}")
    print(f"  Reservado:   R$ {l['reservado']:,.2f}")
    print(f"  Total:       R$ {l['total']:,.2f}")

print("\n=== TOTAL GERAL (todos os bancos) ===")
print(f"  Saldo livre: R$ {relatorio['saldo_livre'].sum():,.2f}")
print(f"  Reservado:   R$ {relatorio['reservado'].sum():,.2f}")
print(f"  Total:       R$ {relatorio['total'].sum():,.2f}")

print("\n=== RECEITAS E DESPESAS (TODO o historico, sem transferencias/saldo inicial) ===")
print(f"  Receitas: R$ {(rd['receitas'][0] or 0):,.2f}")
print(f"  Despesas: R$ {(rd['despesas'][0] or 0):,.2f}")

conn.close()
