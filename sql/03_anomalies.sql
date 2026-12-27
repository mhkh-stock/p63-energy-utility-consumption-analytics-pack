-- Spike days: consumption at least 1.6x the modelled baseline for
-- that meter-day (baseline carries season/weekend shape, SAMPLE).
SELECT meter_id, reading_date, utility,
       CASE WHEN utility = 'electricity'
            THEN ROUND(peak_kwh + offpeak_kwh, 2)
            ELSE ROUND(volume_m3, 2) END AS units,
       baseline_units
FROM readings
WHERE baseline_units > 0
  AND (CASE WHEN utility = 'electricity'
            THEN peak_kwh + offpeak_kwh ELSE volume_m3 END)
      >= 1.6 * baseline_units
ORDER BY meter_id, reading_date;
