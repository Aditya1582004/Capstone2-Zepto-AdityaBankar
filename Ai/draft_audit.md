# D2 — Audit of the supplied AI SQL draft

## Draft execution

The supplied draft was executed against the supplied `raw_daily_sales`, `sku_master` and `calendar` tables in SQLite. Its result labels week 95 as the 2024 Diwali week. The calendar shows that week 95 (21 Oct 2024) is **Diwali run-up**, week 96 (28 Oct 2024) is **Diwali**, and week 97 is Post-Diwali.

## Defects, evidence and fixes

| # | Defect | Evidence from the supplied data/query | Fix |
|---:|---|---|---|
| 1 | Wrong target week | `calendar` maps week 95 to `Diwali run-up` and week 96 to `Diwali`. | Select `week_no = 96` for 2024 Diwali. |
| 2 | Wrong 12-week window | For target week 96, the preceding 12 weeks are 84–95, not 83–94. | Use `week_no BETWEEN 84 AND 95`. |
| 3 | Festive weeks included in baseline | Weeks 86 (Raksha Bandhan), 88 (Ganesh Chaturthi), 92 and 93 (Navratri), and 95 (Diwali run-up) are festive within weeks 84–95. | Filter baseline rows with `is_festive_week = 0`. |
| 4 | Raw SKU identifiers are not normalized before the join | `raw_daily_sales` has 96 distinct raw SKU strings while `sku_master` has 33 canonical IDs. The exact-match join retains 28,225 of 30,374 raw rows, leaving 2,149 unmatched. | Use the cleaned dataset, where SKU IDs have been stripped and uppercased. |
| 5 | Duplicate and invalid raw records remain | The raw file contains 50 exact duplicate rows and 12 `units_sold` values above 1,000. | Use Part A's deduplicated and cleaned weekly table. |
| 6 | Daily units are summed rather than applying R1 | The draft uses `SUM(d.units_sold)`. R1 is `7 × AVG(non-blank daily units_sold)` at SKU-week level. | Use `weekly_demand.weekly_units`; aggregate those weekly SKU values to category-week totals only for the category-level comparison requested here. |

The raw file also contains 242 missing `units_sold` values before the 12 entry errors are blanked. The draft does not document or control those missing values; the corrected calculation uses Part A's weekly table, where missing daily values are excluded from the R1 average rather than filled with zero.

## Corrected query

The corrected query uses Part A's `weekly_demand` table and the supplied `sku_master` mapping. It reports the 2024 Diwali week (96) divided by the average category-week demand in the preceding 12 weeks, excluding festive weeks.

```sql
WITH category_week AS (
    SELECT
        s.category,
        w.week_no,
        SUM(w.weekly_units) AS category_week_units,
        MAX(w.is_festive_week) AS is_festive_week
    FROM weekly_demand AS w
    INNER JOIN sku_master AS s ON w.sku_id = s.sku_id
    GROUP BY s.category, w.week_no
), baseline AS (
    SELECT category, AVG(category_week_units) AS base_units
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
INNER JOIN baseline AS b ON cw.category = b.category
WHERE cw.week_no = 96
ORDER BY cw.category;
```

## Before-and-after uplift by category

The before column is the supplied draft's raw-table output (which actually selects week 95, Diwali run-up, and averages weeks 83–94 without excluding festive weeks). The after column is the corrected cleaned-table result for Diwali week 96 with weeks 84–95 as the baseline window and festive weeks excluded.

| Category | Draft uplift (week 95) | Corrected uplift (week 96) |
|---|---:|---:|
| Beverages | 1.12 | 1.1734 |
| Diyas & Decor | 1.49 | 3.2214 |
| Dry Fruits | 1.64 | 2.2711 |
| Snacks | 1.36 | 1.8498 |
| Staples | 1.02 | 1.2716 |
| Sweets | 1.48 | 2.4588 |

The values differ because the draft measures the Diwali run-up week using uncleaned daily sums and a baseline that includes festive weeks. The corrected result uses the actual Diwali calendar week, cleaned R1 weekly demand and only non-festive baseline weeks.
