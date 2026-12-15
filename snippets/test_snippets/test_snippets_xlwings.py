# %%
import pandas as pd
import seaborn as sns

qry = "select * from titanic where a = 3 and b =3 and c = 4"
df = sns.load_dataset("titanic")
print(f"{df.shape = }")
print(df.head().to_string())


# %%
