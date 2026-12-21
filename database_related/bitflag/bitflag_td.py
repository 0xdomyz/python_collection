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
              (CASE WHEN age < 15 THEN 1 ELSE 0 END) * cast(2**0 as bigint)
            + (CASE WHEN age < 15 THEN 1 ELSE 0 END) * cast(2**1 as bigint)
            + (CASE WHEN age < 15 THEN 1 ELSE 0 END) * cast(2**2 as bigint)
            + (CASE WHEN age < 15 THEN 1 ELSE 0 END) * cast(2**3 as bigint)
            + (CASE WHEN age < 15 THEN 1 ELSE 0 END) * cast(2**4 as bigint)
            + (CASE WHEN age < 15 THEN 1 ELSE 0 END) * cast(2**5 as bigint)
            + (CASE WHEN age < 15 THEN 1 ELSE 0 END) * cast(2**6 as bigint)
            + (CASE WHEN age < 15 THEN 1 ELSE 0 END) * cast(2**7 as bigint)
            + (CASE WHEN age < 15 THEN 1 ELSE 0 END) * cast(2**8 as bigint)
            + (CASE WHEN age < 15 THEN 1 ELSE 0 END) * cast(2**9 as bigint)
            + (CASE WHEN age < 15 THEN 1 ELSE 0 END) * cast(2**10 as bigint)
            + (CASE WHEN age < 15 THEN 1 ELSE 0 END) * cast(2**11 as bigint)
            + (CASE WHEN age < 15 THEN 1 ELSE 0 END) * cast(2**12 as bigint)
            + (CASE WHEN age < 15 THEN 1 ELSE 0 END) * cast(2**13 as bigint)
            + (CASE WHEN age < 15 THEN 1 ELSE 0 END) * cast(2**14 as bigint)
            + (CASE WHEN age < 15 THEN 1 ELSE 0 END) * cast(2**15 as bigint)
            + (CASE WHEN age < 15 THEN 1 ELSE 0 END) * cast(2**16 as bigint)
            + (CASE WHEN age < 15 THEN 1 ELSE 0 END) * cast(2**17 as bigint)
            + (CASE WHEN age < 15 THEN 1 ELSE 0 END) * cast(2**18 as bigint)
            + (CASE WHEN age < 15 THEN 1 ELSE 0 END) * cast(2**19 as bigint)

            + (CASE WHEN survived = 1 THEN 1 ELSE 0 END) * cast(2**30 as bigint)
            + (CASE WHEN COALESCE(adult_male, 0) <> 0 THEN 1 ELSE 0 END) * cast(2**31 as bigint)
            + (CASE WHEN sex = 'male' THEN 1 ELSE 0 END) * cast(2**32 as bigint)
        as bigint) AS flags
    FROM {tbl_in}
) with data;
"""

_ = eng.run(qry)
_ = eng.run(f"select count(*) from {tbl_out}").iloc[0, 0]
print(_)

# %%
df = eng.run(f"select top 20 * from {tbl_out}")
df

# %%
qry = f"""
update a
from {tbl_out} a, {tbl_out} b
set flags = case
    when b.age < 15 then bitor(a.flags, cast(2**33 as bigint))
    else bitand(a.flags, bitnot(cast(2**33 as bigint)))
end
where a.id = b.id
"""
_ = eng.run(qry)

# %%
try:
    eng.run(f"drop table {tbl_analysis}")
except Exception:
    pass

qry = f"""
create multiset table {tbl_analysis} as (
with x as (
    SELECT
        y.*,
        case when bitand(flags, cast(2**0 as bigint)) <> 0 then 1 else 0 end as flag_0,
        case when bitand(flags, cast(2**1 as bigint)) <> 0 then 1 else 0 end as flag_1,
        case when bitand(flags, cast(2**2 as bigint)) <> 0 then 1 else 0 end as flag_2,
        case when bitand(flags, cast(2**3 as bigint)) <> 0 then 1 else 0 end as flag_3,
        case when bitand(flags, cast(2**4 as bigint)) <> 0 then 1 else 0 end as flag_4,
        case when bitand(flags, cast(2**5 as bigint)) <> 0 then 1 else 0 end as flag_5,
        case when bitand(flags, cast(2**6 as bigint)) <> 0 then 1 else 0 end as flag_6,
        case when bitand(flags, cast(2**7 as bigint)) <> 0 then 1 else 0 end as flag_7,
        case when bitand(flags, cast(2**8 as bigint)) <> 0 then 1 else 0 end as flag_8,
        case when bitand(flags, cast(2**9 as bigint)) <> 0 then 1 else 0 end as flag_9,
        case when bitand(flags, cast(2**10 as bigint)) <> 0 then 1 else 0 end as flag_10,
        case when bitand(flags, cast(2**11 as bigint)) <> 0 then 1 else 0 end as flag_11,
        case when bitand(flags, cast(2**12 as bigint)) <> 0 then 1 else 0 end as flag_12,
        case when bitand(flags, cast(2**13 as bigint)) <> 0 then 1 else 0 end as flag_13,
        case when bitand(flags, cast(2**14 as bigint)) <> 0 then 1 else 0 end as flag_14,
        case when bitand(flags, cast(2**15 as bigint)) <> 0 then 1 else 0 end as flag_15,
        case when bitand(flags, cast(2**16 as bigint)) <> 0 then 1 else 0 end as flag_16,
        case when bitand(flags, cast(2**17 as bigint)) <> 0 then 1 else 0 end as flag_17,
        case when bitand(flags, cast(2**18 as bigint)) <> 0 then 1 else 0 end as flag_18,
        case when bitand(flags, cast(2**19 as bigint)) <> 0 then 1 else 0 end as flag_19,
        
        case when bitand(flags, cast(2**30 as bigint)) <> 0 then 1 else 0 end as survived_flag,
        case when bitand(flags, cast(2**31 as bigint)) <> 0 then 1 else 0 end as adult_male_flag,
        case when bitand(flags, cast(2**32 as bigint)) <> 0 then 1 else 0 end as male_flag,
        case when bitand(flags, cast(2**33 as bigint)) <> 0 then 1 else 0 end as minor_flag,

        case when 
            bitand(flags, cast(2**30 as bigint)) <> 0 and
            bitand(flags, cast(2**33 as bigint)) <> 0
            then 1 else 0 end as comb_v1,
        case when
            bitand(flags, cast(2**30 + 2**33 as bigint)) <> 0
            then 1 else 0 end as comb_v2
    FROM {tbl_out} y
)
select * from x
) with data;
"""
df = eng.run(qry)
df

# %%
qry = f"""
select
    count(*) as total_rows,

    sum(case when (case when age < 15 then 1 else 0 end) - flag_0 <> 0 then 1 else 0 end) as flag_0_mismatch,
    sum(case when (case when age < 15 then 1 else 0 end) - flag_1 <> 0 then 1 else 0 end) as flag_1_mismatch,
    sum(case when (case when age < 15 then 1 else 0 end) - flag_2 <> 0 then 1 else 0 end) as flag_2_mismatch,
    sum(case when (case when age < 15 then 1 else 0 end) - flag_3 <> 0 then 1 else 0 end) as flag_3_mismatch,
    sum(case when (case when age < 15 then 1 else 0 end) - flag_4 <> 0 then 1 else 0 end) as flag_4_mismatch,
    sum(case when (case when age < 15 then 1 else 0 end) - flag_5 <> 0 then 1 else 0 end) as flag_5_mismatch,
    sum(case when (case when age < 15 then 1 else 0 end) - flag_6 <> 0 then 1 else 0 end) as flag_6_mismatch,
    sum(case when (case when age < 15 then 1 else 0 end) - flag_7 <> 0 then 1 else 0 end) as flag_7_mismatch,
    sum(case when (case when age < 15 then 1 else 0 end) - flag_8 <> 0 then 1 else 0 end) as flag_8_mismatch,
    sum(case when (case when age < 15 then 1 else 0 end) - flag_9 <> 0 then 1 else 0 end) as flag_9_mismatch,
    sum(case when (case when age < 15 then 1 else 0 end) - flag_10 <> 0 then 1 else 0 end) as flag_10_mismatch,
    sum(case when (case when age < 15 then 1 else 0 end) - flag_11 <> 0 then 1 else 0 end) as flag_11_mismatch,
    sum(case when (case when age < 15 then 1 else 0 end) - flag_12 <> 0 then 1 else 0 end) as flag_12_mismatch,
    sum(case when (case when age < 15 then 1 else 0 end) - flag_13 <> 0 then 1 else 0 end) as flag_13_mismatch,
    sum(case when (case when age < 15 then 1 else 0 end) - flag_14 <> 0 then 1 else 0 end) as flag_14_mismatch,
    sum(case when (case when age < 15 then 1 else 0 end) - flag_15 <> 0 then 1 else 0 end) as flag_15_mismatch,
    sum(case when (case when age < 15 then 1 else 0 end) - flag_16 <> 0 then 1 else 0 end) as flag_16_mismatch,
    sum(case when (case when age < 15 then 1 else 0 end) - flag_17 <> 0 then 1 else 0 end) as flag_17_mismatch,
    sum(case when (case when age < 15 then 1 else 0 end) - flag_18 <> 0 then 1 else 0 end) as flag_18_mismatch,
    sum(case when (case when age < 15 then 1 else 0 end) - flag_19 <> 0 then 1 else 0 end) as flag_19_mismatch,

    sum(case when survived - survived_flag <> 0 then 1 else 0 end) as survived_mismatch,
    sum(case when adult_male - adult_male_flag <> 0 then 1 else 0 end) as adult_male_mismatch,
    sum(case when (case when sex = 'male' then 1 else 0 end) - male_flag <> 0 then 1 else 0 end) as male_mismatch,
    sum(case when (case when age < 15 then 1 else 0 end) - minor_flag <> 0 then 1 else 0 end) as minor_mismatch,

    sum(
        case when survived = 1 and age < 15 then 1 else 0 end
        - comb_v1
    ) as comb_v1_mismatch,
    sum(
        case when survived = 1 or age < 15 then 1 else 0 end
        - comb_v2
    ) as comb_v2_mismatch
from {tbl_analysis}
"""
df = eng.run(qry)
df.T

# %%
df = eng.run(f"""
    select 
        a.*
    from {tbl_analysis} a
""")
df

# %%
import xlwings as xw

xw.view(df)
