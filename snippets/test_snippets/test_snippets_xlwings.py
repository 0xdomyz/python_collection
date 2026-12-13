# %%
import pandas as pd
import seaborn as sns

df = sns.load_dataset("titanic")
print(f"{df.shape = }")
print(df.head().to_string())

# %%
import xlwings as xw

# %%
qry = "select * from titanic where a = 3 and b =3 and c = 4"

# %%
xw.view(df)

# %%
ws = xw.books.active.sheets.add("new sheet")
lines = qry.split("\n")
ws["A6"].value = [[line or " "] for line in lines]
ws["B7"].value = df.head()
ws.tables.add(source=ws["B7"].expand())

# %%
ws = xw.sheets.active
lines = qry.split("\n")
if ws["A15"].value is not None:
    ws["A15"].expand().clear()
ws["A15"].value = [[line or " "] for line in lines]

if ws["B16"].value is not None:
    ws["B16"].expand().clear()
ws["B16"].value = df.head(20)
ws.tables.add(source=ws["B16"].expand())

# %%
ws = xw.sheets.active
if ws["b38"].value is not None:
    ws["b38"].expand().clear()
ws["b38"].value = df.head(1)
ws.tables.add(source=ws["b38"].expand())

# %%
ws = xw.sheets.active
lines = qry.split("\n")
if ws["A37"].value is not None:
    ws["A37"].expand().clear()
ws["A37"].value = [[line or " "] for line in lines]
