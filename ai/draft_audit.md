# D2 - Draft Audit

## 1. Main problems found

The supplied draft was checked against the project data and calendar.

| No. | Problem | Evidence | Correction |
|---:|---|---|---|
| 1 | Wrong Diwali week | Week 95 is Diwali run-up. Week 96 is Diwali. | Use week 96. |
| 2 | Wrong baseline weeks | For week 96, the previous 12 weeks are weeks 84-95. | Use weeks 84-95. |
| 3 | Festive weeks included in baseline | The baseline period contains festive weeks. | Keep only `is_festive_week = 0`. |
| 4 | Raw SKU IDs are not cleaned | Raw data has 96 distinct SKU ID formats; the master has 33 SKU IDs. | Use cleaned SKU IDs from the Part A output. |
| 5 | Duplicate and invalid rows are included | Raw data has 50 exact duplicate rows and 12 `units_sold` values above 1,000. | Use the cleaned weekly data. |
| 6 | Wrong demand calculation | The draft uses `SUM(units_sold)`. R1 requires 7 times the average of non-blank daily units. | Use `weekly_demand.weekly_units`. |

## 2. Corrected SQL query

This query calculates category uplift for Diwali week 96. It uses the previous 12 weeks and excludes festive weeks from the baseline.

```sql
WITH category_week AS (
    SELECT
        s.category,
        w.week_no,
        SUM(w.weekly_units) AS category_week_units,
        MAX(w.is_festive_week) AS is_festive_week
    FROM weekly_demand AS w
    INNER JOIN sku_master AS s
        ON w.sku_id = s.sku_id
    GROUP BY s.category, w.week_no
),
baseline AS (
    SELECT
        category,
        AVG(category_week_units) AS base_units
    FROM category_week
    WHERE week_no BETWEEN 84 AND 95
      AND is_festive_week = 0
    GROUP BY category
)
SELECT
    cw.category,
    ROUND(cw.category_week_units, 2) AS diwali_week_units,
    ROUND(b.base_units, 2) AS base_units,
    ROUND(cw.category_week_units / b.base_units, 4) AS uplift
FROM category_week AS cw
INNER JOIN baseline AS b
    ON cw.category = b.category
WHERE cw.week_no = 96
ORDER BY cw.category;
```

## 3. Before-and-after uplift

| Category | Draft uplift | Corrected uplift |
|---|---:|---:|
| Beverages | 1.12 | 1.1734 |
| Diyas & Decor | 1.49 | 3.2214 |
| Dry Fruits | 1.64 | 2.2711 |
| Snacks | 1.36 | 1.8498 |
| Staples | 1.02 | 1.2716 |
| Sweets | 1.48 | 2.4588 |

## 4. Summary

The draft used the Diwali run-up week instead of the actual Diwali week. It also used uncleaned daily data and included festive weeks in the baseline. The corrected query uses cleaned weekly demand, the correct 12-week period and non-festive weeks only.
