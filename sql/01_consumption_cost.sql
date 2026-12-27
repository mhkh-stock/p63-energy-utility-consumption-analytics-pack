-- Monthly consumption and variable cost by site and utility (SAMPLE).
-- Fixed monthly meter charges are added in Python (see docs/method.md).
SELECT r.site_id,
       substr(r.reading_date, 1, 7) AS month,
       r.utility,
       COUNT(*) AS reading_days,
       ROUND(SUM(r.peak_kwh), 2) AS peak_kwh,
       ROUND(SUM(r.offpeak_kwh), 2) AS offpeak_kwh,
       ROUND(SUM(r.peak_kwh + r.offpeak_kwh), 2) AS total_kwh,
       ROUND(SUM(r.volume_m3), 2) AS volume_m3,
       ROUND(SUM(c.variable_cost_pkr), 2) AS variable_cost_pkr
FROM readings r
JOIN reading_costs c ON c.reading_key = r.meter_id || '|' || r.reading_date
GROUP BY r.site_id, month, r.utility
ORDER BY r.site_id, month, r.utility;
