-- A2: R1 weekly demand = 7 * average of non-blank daily units_sold.
SELECT
    d.sku_id,
    c.week_no,
    c.week_start,
    c.is_festive_week,
    c.festival_label,
    7.0 * AVG(d.units_sold) AS weekly_units,
    CAST(ROUND(AVG(d.price_inr), 0) AS INTEGER) AS price_inr
FROM clean_daily_sales AS d
INNER JOIN calendar AS c
    ON d.sale_date = c.date
GROUP BY
    d.sku_id, c.week_no, c.week_start, c.is_festive_week, c.festival_label
ORDER BY d.sku_id, c.week_no;
