"""F1 medallion: CSV -> bronze -> silver -> gold, with the same SQL locally and on AWS.

  python f1.py local                      build everything in data/ with DuckDB
  python f1.py sql "SELECT ..."           query the local tables (try: "SHOW ALL TABLES")
  python f1.py aws --bucket NAME          build everything in S3 with Athena

Layers
  raw     the Kaggle CSVs, untouched                     data/raw/*.csv
  bronze  the same data as tables, every column text     bronze.<table>
  silver  cleaned and typed: one SQL file per table      sql/silver/*.sql
  gold    answers to questions: one SQL file per table   sql/gold/*.sql
"""
import argparse
import csv
import glob
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
RAW = os.path.join(DATA, "raw")
LAYERS = ["silver", "gold"]  # built from SQL files, in this order

# Debug

def sql_files(layer):
    """{table_name: sql} for sql/<layer>/*.sql, sorted by name."""
    out = {}
    for path in sorted(glob.glob(os.path.join(HERE, "sql", layer, "*.sql"))):
        with open(path) as f:
            out[os.path.basename(path)[:-4]] = f.read().strip().rstrip(";")
    return out


def raw_csvs():
    files = sorted(glob.glob(os.path.join(RAW, "*.csv")))
    if not files:
        sys.exit(f"No CSVs in {RAW}. Copy the Kaggle files there first.")
    return {os.path.basename(p)[:-4]: p for p in files}


# ----------------------------------------------------------------- local ----
def local_connect():
    """In-memory DuckDB with a view for every Parquet file in data/<layer>/."""
    import duckdb
    con = duckdb.connect()
    for layer in ["bronze"] + LAYERS:
        con.execute(f"CREATE SCHEMA IF NOT EXISTS {layer}")
        for path in sorted(glob.glob(os.path.join(DATA, layer, "*.parquet"))):
            name = os.path.basename(path)[:-8]
            con.execute(f"CREATE OR REPLACE VIEW {layer}.{name} AS SELECT * FROM '{path}'")
    return con


def local_save(con, layer, name, select_sql):
    """Run a SELECT, save the result as data/<layer>/<name>.parquet, expose it as a view."""
    os.makedirs(os.path.join(DATA, layer), exist_ok=True)
    path = os.path.join(DATA, layer, f"{name}.parquet")
    con.execute(f"COPY ({select_sql}) TO '{path}' (FORMAT parquet)")
    con.execute(f"CREATE OR REPLACE VIEW {layer}.{name} AS SELECT * FROM '{path}'")
    rows = con.execute(f"SELECT COUNT(*) FROM {layer}.{name}").fetchone()[0]
    print(f"  {layer}.{name:<28} {rows:>8} rows")


def build_local():
    con = local_connect()

    print("bronze: CSV -> Parquet, every column as text, names in lower case")
    for name, path in raw_csvs().items():
        cols = con.execute(
            f"DESCRIBE SELECT * FROM read_csv('{path}', header=true, all_varchar=true)").fetchall()
        select = ", ".join(f'"{c[0]}" AS "{c[0].lower()}"' for c in cols)
        local_save(con, "bronze", name,
                   f"SELECT {select} FROM read_csv('{path}', header=true, all_varchar=true)")

    for layer in LAYERS:
        print(f"{layer}: sql/{layer}/*.sql")
        for name, sql in sql_files(layer).items():
            local_save(con, layer, name, sql)

    print("\ndone. try:  python f1.py sql \"SELECT * FROM gold.race_winners "
          "ORDER BY race_date DESC LIMIT 10\"")


def run_local_sql(query):
    con = local_connect()
    con.sql(query).show(max_rows=50, max_width=200)


# ------------------------------------------------------------------- aws ----
class Athena:
    def __init__(self, bucket, region):
        import boto3
        self.bucket = bucket
        self.s3 = boto3.client("s3", region_name=region)
        self.athena = boto3.client("athena", region_name=region)

    def run(self, sql):
        qid = self.athena.start_query_execution(
            QueryString=sql,
            ResultConfiguration={"OutputLocation": f"s3://{self.bucket}/athena-results/"},
        )["QueryExecutionId"]
        while True:
            status = self.athena.get_query_execution(QueryExecutionId=qid)["QueryExecution"]["Status"]
            if status["State"] in ("SUCCEEDED", "FAILED", "CANCELLED"):
                break
            time.sleep(1)
        if status["State"] != "SUCCEEDED":
            sys.exit(f"Athena query failed: {status.get('StateChangeReason')}\n--- SQL ---\n{sql}")
        return qid

    def count(self, table):
        qid = self.run(f"SELECT COUNT(*) FROM {table}")
        rows = self.athena.get_query_results(QueryExecutionId=qid)["ResultSet"]["Rows"]
        return rows[1]["Data"][0]["VarCharValue"]

    def empty_prefix(self, prefix):
        """Athena won't write a table into a folder that already has files in it."""
        pages = self.s3.get_paginator("list_objects_v2").paginate(Bucket=self.bucket, Prefix=prefix)
        for page in pages:
            keys = [{"Key": o["Key"]} for o in page.get("Contents", [])]
            if keys:
                self.s3.delete_objects(Bucket=self.bucket, Delete={"Objects": keys})


def csv_header(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return [c.strip().lower() for c in next(csv.reader(f))]


def build_aws(bucket, region):
    aws = Athena(bucket, region)
    for layer in ["bronze"] + LAYERS:
        aws.run(f"CREATE DATABASE IF NOT EXISTS {layer}")

    print(f"raw: upload CSVs to s3://{bucket}/raw/<table>/")
    print("bronze: an Athena table over each CSV, every column as text")
    for name, path in raw_csvs().items():
        aws.s3.upload_file(path, bucket, f"raw/{name}/{name}.csv")
        cols = ",\n  ".join(f"`{c}` string" for c in csv_header(path))
        aws.run(f"DROP TABLE IF EXISTS bronze.{name}")
        aws.run(f"""CREATE EXTERNAL TABLE bronze.{name} (
  {cols})
ROW FORMAT SERDE 'org.apache.hadoop.hive.serde2.OpenCSVSerde'
WITH SERDEPROPERTIES ('separatorChar' = ',', 'quoteChar' = '"', 'escapeChar' = '\\\\')
LOCATION 's3://{bucket}/raw/{name}/'
TBLPROPERTIES ('skip.header.line.count' = '1')""")
        print(f"  bronze.{name:<28} {aws.count('bronze.' + name):>8} rows")

    for layer in LAYERS:
        print(f"{layer}: sql/{layer}/*.sql -> Parquet in s3://{bucket}/{layer}/")
        for name, sql in sql_files(layer).items():
            aws.run(f"DROP TABLE IF EXISTS {layer}.{name}")
            aws.empty_prefix(f"{layer}/{name}/")
            aws.run(f"""CREATE TABLE {layer}.{name}
WITH (format = 'PARQUET', external_location = 's3://{bucket}/{layer}/{name}/')
AS {sql}""")
            print(f"  {layer}.{name:<28} {aws.count(f'{layer}.{name}'):>8} rows")

    print("\ndone. open the Athena console and try:\n"
          "  SELECT * FROM gold.race_winners ORDER BY race_date DESC LIMIT 10")


# ------------------------------------------------------------------ main ----
if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("local", help="build bronze/silver/gold in data/ with DuckDB")
    q = sub.add_parser("sql", help="run a query against the local tables")
    q.add_argument("query")
    a = sub.add_parser("aws", help="build bronze/silver/gold in S3 with Athena")
    a.add_argument("--bucket", required=True)
    a.add_argument("--region", default="eu-west-2")
    args = p.parse_args()

    if args.cmd == "local":
        build_local()
    elif args.cmd == "sql":
        run_local_sql(args.query)
    else:
        build_aws(args.bucket, args.region)
