-- One row per driver. '\N' is the dataset's "no value" marker
-- (Athena's CSV reader may turn it into 'N', so we treat both as empty).
SELECT
    TRY_CAST(driverid AS INTEGER)                           AS driver_id,
    CASE WHEN code IN ('\N', 'N') THEN NULL ELSE code END   AS driver_code,
    forename,
    surname,
    forename || ' ' || surname                              AS full_name,
    TRY_CAST(dob AS DATE)                                   AS date_of_birth,
    nationality
FROM bronze.drivers
