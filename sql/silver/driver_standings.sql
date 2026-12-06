-- Championship table after every race, per driver.
SELECT
    TRY_CAST(raceid AS INTEGER)      AS race_id,
    TRY_CAST(driverid AS INTEGER)    AS driver_id,
    TRY_CAST(points AS DOUBLE)       AS points,
    TRY_CAST("position" AS INTEGER)  AS standing_position,
    TRY_CAST(wins AS INTEGER)        AS wins
FROM bronze.driver_standings
