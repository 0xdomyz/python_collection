# %%
import os

import pandas as pd
import sqlalchemy as alc


# add run method to engine
def run(self: alc.engine.Engine, sql: str) -> pd.DataFrame | None:
    with self.begin() as conn:
        res = conn.execute(alc.text(sql))
        if res.returns_rows:
            return pd.DataFrame(res.all(), columns=res.keys())


alc.engine.Engine.run = run

connection_string = f"teradatasql://xxx:{os.environ['password']}@xxx"
eng = alc.create_engine(connection_string)

# %%
