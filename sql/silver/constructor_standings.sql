-- Championship table after every race, per team.
SELECT
    TRY_CAST(raceid AS INTEGER)         AS race_id,
    TRY_CAST(constructorid AS INTEGER)  AS constructor_id,
    TRY_CAST(points AS DOUBLE)          AS points,
    TRY_CAST("position" AS INTEGER)     AS standing_position,
    TRY_CAST(wins AS INTEGER)           AS wins
FROM bronze.constructor_standings
