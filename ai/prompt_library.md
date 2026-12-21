Prompt Library
D1. Weekly Demand and Festive Multiplier
Task: Calculate weekly demand, baselines and festive multipliers for the Zepto forecasting project.

Prompt:

I am working on the Zepto SKU-Level Demand-Forecasting Model. Use the project brief and supplied data only. Calculate weekly demand, the 12-week non-festive baseline, festive ratios and festive multipliers using the definitions in the brief. Use only the available columns. Do not invent values or assumptions. Do not use data after the forecast origin. If something cannot be calculated, say so. Show the results in clear tables with the required column names.

Inputs: {weekly_demand}, {sku_master}, {forecast_origin}
D3. Simple Reusable Prompts
1. Understand a Requirement
Use When: I need help understanding a project task.

Inputs: {project_requirement}

Prompt:
Explain this project requirement in simple words. Follow the project brief only. Do not add extra requirements.

Check Before Sending: Confirm that the explanation matches the project brief.


2. Create Python Code
Use When: I need Python code for a project task.

Inputs: {task}, {available_columns}

Prompt:
Write complete runnable Python code for this task. Use only the supplied data and available columns. Follow the project brief. Do not invent data or calculations. Include simple comments and docstrings.

Check Before Sending: Check that the code uses the correct columns and follows the required calculation.


3. Create SQL Query
Use When: I need an SQL query.

Inputs: {task}, {table_names}, {column_names}

Prompt:
Write a complete SQLite-compatible SQL query for this task. Use only the listed tables and columns. Follow the project brief. Do not invent values or rules.

Check Before Sending: Check table names, column names, joins and calculations.


4. Check Code and Explain Errors
Use When: I need to check code or fix an error.

Inputs: {code}, {error_message}

Prompt:
Check this code against the project brief. Explain the error in simple words and show the required correction. Do not change the project rules or add extra features.

Check Before Sending: Confirm that the correction follows the project brief.

5. Check Forecast Results
Use When: I need to review forecast or backtest results.

Inputs: {output_file}, {required_checks}

Prompt:
Check these results against the project acceptance criteria. Use only the supplied outputs. Report any mismatch clearly. Do not make up missing results.



