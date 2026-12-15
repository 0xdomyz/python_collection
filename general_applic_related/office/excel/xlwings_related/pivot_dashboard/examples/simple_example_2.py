# %%
import sys
from pathlib import Path

import pandas as pd
import seaborn as sns
import xlwings as xw
from loguru import logger

sys.path.append(Path().cwd().parents[0].as_posix())

from xlwings_pivot_dashboard import PivotDashboard

logger.add(sys.stdout, level="DEBUG")
# %% [markdown]
# ## 1. data
# ####################################################################################################

df = sns.load_dataset("titanic")

df["age_group"] = pd.cut(
    df["age"], bins=[0, 10, 20, 30, 40, 50, 60, 70, 80], labels=False
).astype("str")
df["fare_binned"] = pd.qcut(df["fare"], q=10, labels=False)
df["n"] = 1

print(df.shape)
print(df.head(3).T.to_string())

# %% [markdown]
# ## 2. run
# ####################################################################################################

wb = xw.Book()
dashboard = PivotDashboard(wb)
dashboard.write_table(df, code=f"SELECT * FROM df")

# %%
# ts_col =
bottom = xw.constants.LegendPosition.xlLegendPositionBottom
test_col = "who"
rate_col = "survived"
time_col = "fare_binned"

pivot_configs = [
    # fmt: off
    dict(data_field="n", xl_func='sum', row_field=test_col),
    dict(data_field=rate_col, xl_func='average', row_field=test_col, chart_type="line"),
    dict(data_field="n", xl_func='sum', row_field=time_col, col_field=test_col, chart_type="area_stacked"),
    dict(data_field=rate_col, xl_func='average', row_field=time_col, col_field=test_col, chart_type="line"),
    # fmt: on
]
dashboard.add_pivots(pivot_configs)
dashboard.add_slicers(
    fields=[
        "embark_town",
    ]
)
