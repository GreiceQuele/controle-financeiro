import gspread
from google.oauth2.service_account import Credentials

ESCOPOS = ["https://www.googleapis.com/auth/spreadsheets.readonly",
           "https://www.googleapis.com/auth/drive.readonly"]
cred = Credentials.from_service_account_file("credenciais.json", scopes=ESCOPOS)
cliente = gspread.authorize(cred)
planilha = cliente.open_by_key("1onxoa-clqWRokLtduQXPmkkF2VVRR6ERiA43qwzFixs")

aba = planilha.worksheet("Caixinhas")
print("Cabeçalhos da aba Caixinhas:", aba.row_values(1))
print("Primeira linha de dados:", aba.row_values(2))