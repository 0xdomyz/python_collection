# %% [markdown]
# ## set up
# ####################################################################################################


# %%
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

connection_string = "sqlite:///db.sqlite3"
eng = sa.create_engine(connection_string)
eng.run("select sqlite_version() as sqlite_version")
# %%
import seaborn as sns

df = sns.load_dataset("titanic")
df = df[["survived", "sex", "age", "adult_male"]]
df["id"] = range(1, len(df) + 1)
print(f"{df.shape = }")
print(df.head().to_string())
# %%
tbl = "main.titanic"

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
df = eng.run(f"select * from main.titanic")
df

# %% [markdown]
# ## flags v1
# ####################################################################################################

# %%
tbl = "main.titanic2"

try:
    eng.run(f"drop table {tbl}")
except Exception as e:
    pass

qry = """
create table main.titanic2 as
with x as (
    SELECT
        id,
        survived,
        adult_male,
        sex,
        age,
        (
            (CASE WHEN survived = 1 THEN 1 ELSE 0 END) * 1
            + (CASE WHEN COALESCE(adult_male, 0) <> 0 THEN 1 ELSE 0 END) * 2
            + (CASE WHEN sex = 'male' THEN 1 ELSE 0 END) * 4
        ) AS flags
    FROM main.titanic
)
select * from x
"""
_ = eng.run(qry)
eng.run(f"select count(*) as n from {tbl}").iloc[0, 0]

# %%
tbl = "main.titanic2"

qry = f"""
update {tbl}
set flags = flags - 8
where mod(flags / 8, 2) <> 0
"""

_ = eng.run(qry)
_ = eng.run(f"select count(*) from {tbl}").iloc[0, 0]
print(_)

qry = f"""
update {tbl} as a
set flags = b.flags + 8
from {tbl} as b
where 
    a.id = b.id
    and b.age < 15 and mod(b.flags / 8, 2) = 0
"""

_ = eng.run(qry)
_ = eng.run(f"select count(*) from {tbl}").iloc[0, 0]
print(_)

# %%
qry = f"""
with x as (
    SELECT 
        y.*,
        case when mod(flags / 1, 2) <> 0 then 1 else 0 end as survived_flag,
        case when mod(flags / 2, 2) <> 0 then 1 else 0 end as adult_male_flag,
        case when mod(flags / 4, 2) <> 0 then 1 else 0 end as male_flag,
        case when flags & 8 <> 0 then 1 else 0 end as minor_flag -- diff syntax

    FROM main.titanic2 y
)
select
    count(*) as total_rows,
    sum(case when survived - survived_flag <> 0 then 1 else 0 end) as survived_mismatch,
    sum(case when adult_male - adult_male_flag <> 0 then 1 else 0 end) as adult_male_mismatch,
    sum(case when (sex = 'male') - male_flag <> 0 then 1 else 0 end) as male_mismatch,
    sum(case when (age < 15) - minor_flag <> 0 then 1 else 0 end) as minor_mismatch
from x
"""
df = eng.run(qry)
df

# %% [markdown]
# ## manual checks
# ####################################################################################################
# %%
qry = f"""
with x as (
    SELECT 
        y.*,
        case when mod(flags / 1, 2) <> 0 then 1 else 0 end as survived_flag,
        case when mod(flags / 2, 2) <> 0 then 1 else 0 end as adult_male_flag,
        case when mod(flags / 4, 2) <> 0 then 1 else 0 end as male_flag,
        case when flags & 8 <> 0 then 1 else 0 end as minor_flag -- diff syntax

    FROM main.titanic2 y
)
select * from x
"""
df = eng.run(qry)
df

# %%
import xlwings as xw

xw.view(df)

# %%
df2 = eng.run(
    f"select 3 / 2 as c1, floor(3 / 2) as c2, mod(3, 2) as c3, mod(2+4, 2) as c4"
)
df2
