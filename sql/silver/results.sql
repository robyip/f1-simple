-- One row per driver per race. finish_position is empty for non-finishers;
-- TRY_CAST turns '\N' (or anything that isn't a number) into NULL.
SELECT
    TRY_CAST(resultid AS INTEGER)       AS result_id,
    TRY_CAST(raceid AS INTEGER)         AS race_id,
    TRY_CAST(driverid AS INTEGER)       AS driver_id,
    TRY_CAST(constructorid AS INTEGER)  AS constructor_id,
    TRY_CAST(grid AS INTEGER)           AS grid,
    TRY_CAST("position" AS INTEGER)     AS finish_position,
    TRY_CAST(positionorder AS INTEGER)  AS position_order,
    TRY_CAST(points AS DOUBLE)          AS points,
    TRY_CAST(laps AS INTEGER)           AS laps,
    TRY_CAST(statusid AS INTEGER)       AS status_id
FROM bronze.results
