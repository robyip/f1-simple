-- One row per team per season.
WITH last_round AS (
    SELECT season, MAX(race_round) AS race_round
    FROM silver.races
    GROUP BY season
),
final_standings AS (
    SELECT ra.season, cs.constructor_id, cs.standing_position, cs.points
    FROM silver.constructor_standings cs
    JOIN silver.races ra    ON cs.race_id = ra.race_id
    JOIN last_round lr      ON ra.season = lr.season AND ra.race_round = lr.race_round
)
SELECT
    ra.season,
    c.constructor_name,
    c.nationality,
    COUNT(*) FILTER (WHERE r.finish_position = 1)   AS wins,
    COUNT(*) FILTER (WHERE r.finish_position <= 3)  AS podiums,
    COUNT(DISTINCT r.driver_id)                     AS drivers_used,
    fs.standing_position                            AS championship_position,
    fs.points                                       AS championship_points
FROM silver.results r
JOIN silver.races ra          ON r.race_id = ra.race_id
JOIN silver.constructors c    ON r.constructor_id = c.constructor_id
LEFT JOIN final_standings fs  ON fs.season = ra.season AND fs.constructor_id = r.constructor_id
GROUP BY ra.season, r.constructor_id, c.constructor_name, c.nationality,
         fs.standing_position, fs.points
