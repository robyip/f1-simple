-- One row per Grand Prix. Columns named year/round/date are renamed:
-- they clash with SQL keywords.
SELECT
    TRY_CAST(raceid AS INTEGER)    AS race_id,
    TRY_CAST("year" AS INTEGER)    AS season,
    TRY_CAST("round" AS INTEGER)   AS race_round,
    TRY_CAST(circuitid AS INTEGER) AS circuit_id,
    name                           AS race_name,
    TRY_CAST("date" AS DATE)       AS race_date
FROM bronze.races
