-- One row per driver per season: wins, podiums, points and final title position.
WITH last_round AS (
    SELECT season, MAX(race_round) AS race_round
    FROM silver.races
    GROUP BY season
),
final_standings AS (            -- the standings table after the last race of each season
    SELECT ra.season, ds.driver_id, ds.standing_position, ds.points
    FROM silver.driver_standings ds
    JOIN silver.races ra    ON ds.race_id = ra.race_id
    JOIN last_round lr      ON ra.season = lr.season AND ra.race_round = lr.race_round
)
SELECT
    ra.season,
    d.full_name,
    d.nationality,
    COUNT(*)                                        AS races,
    COUNT(*) FILTER (WHERE r.finish_position = 1)   AS wins,
    COUNT(*) FILTER (WHERE r.finish_position <= 3)  AS podiums,
    COUNT(*) FILTER (WHERE s.status <> 'Finished' AND s.status NOT LIKE '+%Lap%')
                                                    AS dnfs,   -- did not finish
    SUM(r.points)                                   AS race_points,
    fs.standing_position                            AS championship_position,
    fs.points                                       AS championship_points
FROM silver.results r
JOIN silver.races ra          ON r.race_id = ra.race_id
JOIN silver.drivers d         ON r.driver_id = d.driver_id
LEFT JOIN silver.status s     ON r.status_id = s.status_id
LEFT JOIN final_standings fs  ON fs.season = ra.season AND fs.driver_id = r.driver_id
GROUP BY ra.season, r.driver_id, d.full_name, d.nationality,
         fs.standing_position, fs.points
