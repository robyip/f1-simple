-- Finishing statuses: 'Finished', '+1 Lap', 'Engine', 'Accident' ...
SELECT
    TRY_CAST(statusid AS INTEGER) AS status_id,
    status
FROM bronze.status
