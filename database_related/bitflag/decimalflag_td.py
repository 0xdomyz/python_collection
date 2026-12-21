# %% [markdown]
# ## setup
# ####################################################################################################


# %%
import os

import pandas as pd
import sqlalchemy as sa


# add run method to engine
def run(
    self: sa.engine.Engine, sql: str, ops_error_lines: int = 2
) -> pd.DataFrame | None:
    with self.begin() as conn:
        try:
            res = conn.execute(sa.text(sql))
        except sa.exc.OperationalError as e:
            useful_lines = str(e).split("\n")[0:ops_error_lines]
            cln_lines = []
            for line in useful_lines:
                cln_line = "\n".join(line[i : i + 80] for i in range(0, len(line), 80))
                cln_lines.append(cln_line)
            report = "\n".join(cln_lines)
            raise Exception(f"SQL execution failed:\n{report}") from None

        if res.returns_rows:
            return pd.DataFrame(res.all(), columns=res.keys())


sa.engine.Engine.run = run

# connection_string = f"teradatasql://{'dbc'}:{'dbc'}@{'192.168.195.128:1025'}"
connection_string = f"teradatasql://{os.environ['TERADATA_USER']}:{os.environ['TERADATA_PASSWORD']}@{os.environ['TERADATA_HOST']}"
eng = sa.create_engine(connection_string)
eng.run(f"select * from dbc.dbcinfo where infokey = 'Version'")
# %%
import seaborn as sns

df = sns.load_dataset("titanic")
df = df[["survived", "sex", "age", "adult_male"]]
df["id"] = range(1, len(df) + 1)
print(f"{df.shape = }")
print(df.head().to_string())

# %%
tbl = "db1.titanic"

try:
    eng.run(f"drop table {tbl}")
except Exception as e:
    pass

qry = f"""
create table {tbl}(
    id INT,
    survived INT,
    sex VARCHAR(10),
    age FLOAT,
    adult_male BYTEINT
);
"""
_ = eng.run(qry)

sch, tbl2 = tbl.split(".")
df.to_sql(tbl2, eng, if_exists="append", index=False, schema=sch)
eng.run(f"select count(*) from {tbl}").iloc[0, 0]


# %%
tbl_in = "db1.titanic"
tbl_out = "db1.titanic_flagged"
tbl_analysis = "db1.titanic_analysis"

try:
    eng.run(f"drop table {tbl_out}")
except Exception:
    pass

qry = f"""
create multiset table {tbl_out} as (
    SELECT
        id,
        survived,
        adult_male,
        sex,
        age,
        cast(
            (CASE WHEN survived = 1 THEN 1 ELSE 0 END) * cast(10**0 + 0.01 as integer)
            + (CASE WHEN COALESCE(adult_male, 0) <> 0 THEN 1 ELSE 0 END) * cast(10**1 + 0.01 as integer)
            + (CASE WHEN sex = 'male' THEN 1 ELSE 0 END) * cast(10**2 + 0.01 as integer)
        as bigint) AS flags
    FROM {tbl_in}
) with data;
"""

_ = eng.run(qry)
_ = eng.run(f"select count(*) from {tbl_out}").iloc[0, 0]
print(_)

# %%
qry = f"""
select top 20 *
from {tbl_analysis}
"""
df = eng.run(qry)
df

# %%
qry = f"""
update {tbl_out}
set flags = flags - cast(10**3 as integer)
where MOD(flags / cast(10**3 as integer), 10) <> 0
"""
_ = eng.run(qry)

qry = f"""
update a
from {tbl_out} a, {tbl_out} b
set flags = b.flags + cast(10**3 as integer)
where b.age < 30 and MOD(a.flags / cast(10**3 as integer), 10) = 0 and a.id = b.id
"""
_ = eng.run(qry)

# %%
try:
    eng.run(f"drop table {tbl_analysis}")
except Exception as e:
    pass

qry = f"""
create table {tbl_analysis} as (
    SELECT
        y.*,
        case when MOD(flags / cast(10**0 as integer), 10) <> 0 then 1 else 0 end as survived_flag,
        case when MOD(flags / cast(10**1 as integer), 10) <> 0 then 1 else 0 end as adult_male_flag,
        case when MOD(flags / cast(10**2 as integer), 10) <> 0 then 1 else 0 end as male_flag,
        case when MOD(flags / cast(10**3 as integer), 10) <> 0 then 1 else 0 end as minor_flag,

        case when MOD(flags / cast(10**1 as integer), 10) <> 0 and MOD(flags / cast(10**3 as integer), 10) <> 0 then 1 else 0 end as comb_flag_v1,
        case when MOD(flags / cast(10**1 as integer), 10) * MOD(flags / cast(10**3 as integer), 10) <> 0 then 1 else 0 end as comb_flag_v2
    FROM {tbl_out} y
) with data;
"""

_ = eng.run(qry)
_ = eng.run(f"select count(*) from {tbl_analysis}").iloc[0, 0]
print(_)
# %%
qry = f"""
with x as (
    select * from {tbl_analysis}
)
select
    count(*) as total_rows,
    sum(case when survived - survived_flag <> 0 then 1 else 0 end) as survived_mismatch,
    sum(case when adult_male - adult_male_flag <> 0 then 1 else 0 end) as adult_male_mismatch,
    sum(case when (case when sex = 'male' then 1 else 0 end) - male_flag <> 0 then 1 else 0 end) as male_mismatch,
    sum(case when (case when age < 30 then 1 else 0 end) - minor_flag <> 0 then 1 else 0 end) as minor_mismatch,
    sum(case when (case when adult_male <> 0 then 1 else 0 end) * (case when age < 30 then 1 else 0 end) - comb_flag_v1 <> 0 then 1 else 0 end) as comb_mismatch_v1,
    sum(case when (case when adult_male <> 0 then 1 else 0 end) * (case when age < 30 then 1 else 0 end) - comb_flag_v2 <> 0 then 1 else 0 end) as comb_mismatch_v2
from x
"""
df = eng.run(qry)
df.T

# %%
df = eng.run(f"""
    select * from {tbl_analysis} a
""")
df

# %%
import xlwings as xw

xw.view(df)

# %%
ws = xw.sheets.active
if ws["A1"].value is not None:
    ws["A1"].expand().clear()
ws["A1"].value = df
ws.tables.add(source=ws["A1"].expand())
