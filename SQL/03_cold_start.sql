-- E3(a): Count non-festive weeks in the specified 133-144 window.
SELECT
    w.sku_id,
    SUM(CASE WHEN w.is_festive_week = 0 THEN 1 ELSE 0 END) AS non_festive_weeks
FROM weekly_demand AS w
WHERE w.week_no BETWEEN 133 AND 144
GROUP BY w.sku_id
HAVING SUM(CASE WHEN w.is_festive_week = 0 THEN 1 ELSE 0 END) < 4
ORDER BY w.sku_id;
