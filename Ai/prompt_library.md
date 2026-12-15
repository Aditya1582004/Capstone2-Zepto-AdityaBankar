Prompt Library
D1. Prompt for the festive-multiplier step
Task: Calculate the baseline and festive multipliers required for the Zepto SKU-level demand forecast.

Context: Use the project's weekly demand data to apply the definitions R2, R3 and R4 from the project brief.

Inputs and columns:
- weekly_demand: sku_id, week_no, week_start, is_festive_week, festival_label, weekly_units, price_inr.
- sku_master: sku_id, sku_name, category, launch_date.
Constraints:
- Use only the columns listed above.
- For a SKU and forecast week W, calculate its baseline as the mean weekly_units from non-festive weeks W-12 through W-1.
- A SKU qualifies only when it has at least 4 such non-festive weeks.
- For a festive week, calculate the ratio as weekly_units / baseline_units.
- For each (category, festival_label) pair, calculate the mean festive ratio using qualifying SKUs and festive weeks no later than the specified origin.
- Do not use data after the origin.
- List assumptions instead of guessing. If something cannot be calculated from the supplied columns, state that it cannot be calculated.
Format: Explain the calculation briefly and return the results in clearly labelled tables with the SKU/category, week or festival label, baseline, and multiplier.
D3. Reusable prompt entry
Name: Basic project code and error-checking prompt

Use When: Working on this project and needing help understanding a requirement, checking Python or SQL code, or explaining an error.

Inputs: {task_requirement}, {code_or_query}, {error_message}

Prompt:

I am working on the Zepto SKU-Level Demand-Forecasting Model project. Help me with the task described in {task_requirement}. Use only the project requirements and the supplied data columns. Review {code_or_query} and, if provided, explain {error_message}. Do not invent columns, values, calculations or business rules. If information is missing, say "Not specified in the project brief". Keep the explanation simple and provide only the changes needed for the task.

