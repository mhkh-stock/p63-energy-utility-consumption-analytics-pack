-- Department cost allocation (site cost x allocation share) and
-- electricity baseline-vs-actual by site/month (SAMPLE).
SELECT sd.department,
       ROUND(SUM(c.variable_cost_pkr * sd.allocation_share), 2)
         AS allocated_variable_cost_pkr
FROM readings r
JOIN reading_costs c ON c.reading_key = r.meter_id || '|' || r.reading_date
JOIN site_departments sd ON sd.site_id = r.site_id
GROUP BY sd.department
ORDER BY allocated_variable_cost_pkr DESC;

SELECT site_id, substr(reading_date, 1, 7) AS month,
       ROUND(SUM(peak_kwh + offpeak_kwh), 2) AS actual_kwh,
       ROUND(SUM(baseline_units), 2) AS baseline_kwh,
       ROUND(100.0 * (SUM(peak_kwh + offpeak_kwh) - SUM(baseline_units))
             / SUM(baseline_units), 2) AS variance_pct
FROM readings
WHERE utility = 'electricity'
GROUP BY site_id, month
ORDER BY site_id, month;
