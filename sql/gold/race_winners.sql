-- Who won every Grand Prix.
SELECT
    ra.season,
    ra.race_round,
    ra.race_name,
    ra.race_date,
    d.full_name         AS winner,
    c.constructor_name  AS team
FROM silver.results r
JOIN silver.races ra       ON r.race_id = ra.race_id
JOIN silver.drivers d      ON r.driver_id = d.driver_id
JOIN silver.constructors c ON r.constructor_id = c.constructor_id
WHERE r.finish_position = 1
