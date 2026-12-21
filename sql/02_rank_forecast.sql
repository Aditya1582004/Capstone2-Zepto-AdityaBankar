-- B3: Rank each SKU by its total four-week INR forecast value within category.
WITH sku_values AS (
    SELECT
        f.sku_id,
        s.category,
        SUM(f.value_inr) AS four_week_value_inr
    FROM forecast_next4w AS f
    INNER JOIN sku_master AS s ON f.sku_id = s.sku_id
    GROUP BY f.sku_id, s.category
), ranked AS (
    SELECT
        category,
        sku_id,
        four_week_value_inr,
        RANK() OVER (PARTITION BY category ORDER BY four_week_value_inr DESC) AS category_rank,
        SUM(four_week_value_inr) OVER (PARTITION BY category) AS category_value_inr
    FROM sku_values
)
SELECT
    category,
    sku_id,
    four_week_value_inr,
    category_rank,
    four_week_value_inr / NULLIF(category_value_inr, 0) AS category_value_share
FROM ranked
WHERE category_rank <= 3
ORDER BY category, category_rank, sku_id;
