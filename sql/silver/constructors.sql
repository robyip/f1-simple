-- One row per team.
SELECT
    TRY_CAST(constructorid AS INTEGER) AS constructor_id,
    name                               AS constructor_name,
    nationality
FROM bronze.constructors
