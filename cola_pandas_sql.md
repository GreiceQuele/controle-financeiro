# 📌 Cola rápida — Projeto Controle Financeiro

Referência das funções e comandos que você usa para consultar seus dados.

---

## 🐍 Python / pandas

| Comando | Para que serve |
|---|---|
| `sqlite3.connect('financas.db')` | Abre a conexão com o banco (a "linha telefônica"). |
| `pd.read_sql('SQL aqui', conn)` | Envia um comando SQL e traz o resultado como tabela. |
| `print(...)` | Mostra algo na tela (texto, número, resultado). |
| `.to_string(index=False)` | Mostra a tabela sem a coluna de índice (0,1,2...) na lateral. |
| `.sum()` | Soma os valores de uma coluna. Ex.: `df['total'].sum()` |
| `round(numero, 2)` | Arredonda para 2 casas decimais. |
| `conn.close()` | Fecha a conexão com o banco. |
| `\n` | "Pula-linha" dentro de um texto (dá espaço na saída). |
| `f''' ... {variavel} ... '''` | f-string: encaixa o valor de uma variável dentro do texto. |

---

## 🗃️ SQL (vai dentro do `pd.read_sql`)

| Comando | Para que serve |
|---|---|
| `SELECT` | Escolhe quais colunas mostrar (`*` = todas). |
| `FROM transacoes` | De qual tabela vêm os dados. |
| `WHERE` | Filtra as linhas (ex.: só despesas). |
| `AND` | Junta dois filtros no WHERE ("isto E aquilo"). |
| `SUM(valor)` | Soma a coluna valor. |
| `COUNT(*)` | Conta quantas linhas. |
| `GROUP BY` | Agrupa as linhas (ex.: junta tudo por categoria). |
| `ORDER BY ... DESC` | Ordena o resultado (`DESC` = maior→menor; `ASC` = menor→maior). |
| `LIMIT` | Limita quantas linhas aparecem. |
| `AS` | Dá um apelido a uma coluna. Ex.: `SUM(valor) AS total` |

---

## 🔢 A ordem certa das peças do SQL

As peças **precisam** vir nesta ordem (senão dá erro ou resultado errado):

```
SELECT  →  FROM  →  WHERE  →  GROUP BY  →  ORDER BY  →  LIMIT
```

Lembre: **todos os filtros (WHERE e AND) vêm ANTES do GROUP BY.**

---

## 🍳 Receita para criar qualquer consulta

1. Escreva a pergunta em português. Ex.: *"quanto gastei em cada categoria?"*
2. Traduza em peças do SQL.
3. Na última linha, escreva o nome da variável (ou um `print`) para a tabela aparecer.

---

## 💡 Dicas que salvam tempo

- **Conexão:** toda consulta precisa de uma conexão aberta. Na dúvida, coloque `conn = sqlite3.connect('financas.db')` no começo da célula — reabrir não causa problema.
- **Aspas e parênteses andam em par:** toda aspa/parêntese que abre tem que fechar. É o erro mais comum.
- **Código rodar ≠ resposta certa:** sempre confira se o número faz sentido. Esse é o olhar de analista.
- **Datas:** vão entre aspas e no formato `'AAAA-MM-DD'`. Ex.: `'2026-06-15'`.
- **Textos com acento:** devem ser idênticos ao que está na tabela. Ex.: `'Alimentação'`.

---

## 📋 Modelo pronto para copiar

```python
conn = sqlite3.connect('financas.db')

resultado = pd.read_sql('''
    SELECT categoria, SUM(valor) AS total
    FROM transacoes
    WHERE tipo = 'Despesa'
    GROUP BY categoria
    ORDER BY total DESC
''', conn)
resultado
```
