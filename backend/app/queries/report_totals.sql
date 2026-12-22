-- ScopeLedger report totals (stack audit 4.19: DuckDB SQL lives in
-- versioned .sql files). Runs against the Parquet snapshot, never the
-- transactional store. Imported and user-entered figures are totalled
-- separately so a report can never present a typed-in number as a
-- measured one.
SELECT
    metric,
    period,
    unit,
    SUM(value) FILTER (WHERE origin = 'imported')     AS imported_total,
    COUNT(*)     FILTER (WHERE origin = 'imported')   AS imported_points,
    SUM(value) FILTER (WHERE origin = 'user_entered') AS user_entered_total,
    COUNT(*)     FILTER (WHERE origin = 'user_entered') AS user_entered_points
FROM read_parquet('{snapshot_path}')
WHERE organisation_id = {organisation_id}
GROUP BY metric, period, unit
ORDER BY metric, period
