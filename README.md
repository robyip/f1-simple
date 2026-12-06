# F1 medallion, the simple version

Kaggle F1 CSVs -> bronze -> silver -> gold, using one Python script and plain SQL.
The same SQL files run locally (DuckDB) and on AWS (S3 + Athena).

```
f1.py              the only script
sql/silver/*.sql   cleaning: one SELECT per table
sql/gold/*.sql     answers:  one SELECT per table
data/raw/          put the Kaggle CSVs here
```

## Local (WSL)
```bash
cd ~/projects/f1-simple
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
mkdir -p data/raw && cp /mnt/c/Users/<you>/Downloads/archive/*.csv data/raw/
python f1.py local
python f1.py sql "SHOW ALL TABLES"
python f1.py sql "SELECT * FROM gold.race_winners ORDER BY race_date DESC LIMIT 10"
```

## AWS (S3 + Athena)
```bash
aws configure            # or: aws sso login --profile <name>; export AWS_PROFILE=<name>
aws s3 mb s3://f1-medallion-<your-initials> --region eu-west-2
python f1.py aws --bucket f1-medallion-<your-initials>
```
Then query in the Athena console (region eu-west-2), e.g.
`SELECT * FROM gold.driver_season_summary WHERE championship_position = 1 ORDER BY season DESC`.

Clean up:
```bash
for db in gold silver bronze; do
  aws athena start-query-execution --query-string "DROP DATABASE IF EXISTS $db CASCADE" \
    --result-configuration OutputLocation=s3://f1-medallion-<your-initials>/athena-results/
done
aws s3 rb s3://f1-medallion-<your-initials> --force
```
