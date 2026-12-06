"""
    This is to test if the argparse descripiton being pulled from the docstring of the python script
    And hopefully this formatting is also kept if we define formatter_class with argparse.RawDescriptionHelpFormatter 
    Like this 'formatter_class=argparse.RawDescriptionHelpFormatter'
    The End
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
# Add another subcommand without an argument
    sub.add_parser("special", help="This is a special sub command without  arguments")
# Add another sub command with a with an argument 
    d = sub.add_parser("duck", help="This is to run DuckDB with arguments")
    d.add_argument("--dubparm1", help="Duck param1 is required", required=True)
    d.add_argument("--dubparm2", help="Duck param2 is required", required=False)
    args = p.parse_args()

    if args.cmd == "local":
        # build_local()
        print(f"local: {args}")
    elif args.cmd == "sql":
        # run_local_sql(args.query)
        print(f"sql: {args}")
    elif args.cmd == "special":
        # run_local_sql(args.query)
        print(f"special: {args}")
    else:
        # build_aws(args.bucket, args.region)
        print(f"other: {args}")
