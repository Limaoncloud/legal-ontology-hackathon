"""Shared helpers for writing Fabric notebooks (.ipynb) from cell sources."""
import json, os

def nb(cells, path):
    out = []
    for i, (kind, src) in enumerate(cells):
        src = src.strip("\n") + "\n"
        lines = src.splitlines(keepends=True)
        c = {"cell_type": kind, "id": f"c{i:02d}", "metadata": {}, "source": lines}
        if kind == "code":
            c["execution_count"] = None; c["outputs"] = []
        out.append(c)
    doc = {"cells": out, "metadata": {"kernelspec": {"display_name": "Synapse PySpark", "language": "Python", "name": "synapse_pyspark"},
                                      "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:            # same layout as Jupyter and VS Code: sorted keys, UTF-8
        f.write(json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False) + "\n")

RUNTIME = r'''
# Runtime context: resolve the two Lakehouses and build OneLake table paths (schema-enabled Lakehouses, dbo schema)
import notebookutils
ctx = notebookutils.runtime.context
if ctx.get("defaultLakehouseName") != KNOWLEDGE_LAKEHOUSE:
    raise ValueError(f"Attach {KNOWLEDGE_LAKEHOUSE} as the notebook's default Lakehouse, then rerun.")
WORKSPACE_ID = ctx["currentWorkspaceId"]
LAKEHOUSE_IDS = {
    KNOWLEDGE_LAKEHOUSE: ctx["defaultLakehouseId"],
    FINANCE_LAKEHOUSE: str(notebookutils.lakehouse.get(FINANCE_LAKEHOUSE, workspaceId=WORKSPACE_ID).id),
}

def table_path(lakehouse, table):
    return f"abfss://{WORKSPACE_ID}@onelake.dfs.fabric.microsoft.com/{LAKEHOUSE_IDS[lakehouse]}/Tables/dbo/{table}"

def read_table(lakehouse, table):
    """Read a Delta table into pandas."""
    return spark.read.format("delta").load(table_path(lakehouse, table)).toPandas()

print("Workspace:", WORKSPACE_ID)
print("Lakehouses:", LAKEHOUSE_IDS)
'''

SPARK_WRITE = r'''
# Write pandas frames as Delta tables with explicit types
from pyspark.sql.types import StructType, StructField, StringType, DoubleType, LongType, BooleanType, DateType
_SPARK = {"string": StringType(), "double": DoubleType(), "long": LongType(), "bool": BooleanType(), "date": DateType()}

def _clean(v, t):
    if v is None or (isinstance(v, float) and v != v):
        return None
    if t == "long":
        return int(v)
    if t == "double":
        return float(v)
    if t == "bool":
        return bool(v)
    return v

def to_spark(df, types):
    cols = list(df.columns)
    schema = StructType([StructField(c, _SPARK[types.get(c, "string")], True) for c in cols])
    rows = [tuple(_clean(v, types.get(c, "string")) for v, c in zip(rec, cols)) for rec in df.itertuples(index=False, name=None)]
    return spark.createDataFrame(rows, schema)

def write_tables(plan, allow_overwrite):
    """plan = list of (lakehouse, table, pandas_df, types). Checks every target first, then writes."""
    existing = [f"{lh}.{t}" for lh, t, _, _ in plan if notebookutils.fs.exists(table_path(lh, t))]
    if existing and not allow_overwrite:
        raise RuntimeError(f"These tables already exist and ALLOW_OVERWRITE is False; nothing was written: {existing}")
    for lh, t, df, types in plan:
        sdf = to_spark(df, types)
        (sdf.write.format("delta").mode("overwrite").option("overwriteSchema", "true").save(table_path(lh, t)))
        n = spark.read.format("delta").load(table_path(lh, t)).count()
        if n != len(df):
            raise RuntimeError(f"{lh}.{t}: expected {len(df)} rows after write, found {n}")
        print(f"{lh}.{t}: {n} rows")
'''
