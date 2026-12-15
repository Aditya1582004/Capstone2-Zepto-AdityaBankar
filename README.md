# Capstone2-Zepto-AdityaBankar
Zepto – SKU-Level Demand Forecasting
Project Overview

This project builds a 4-week SKU-level demand forecasting model for a synthetic Mumbai dark-store cluster.

The model predicts product demand for 30 SKUs for weeks 145–148 (6 October–2 November 2025). It also considers festive demand patterns such as Diwali.

Note: All sales data is synthetic and is not actual Zepto data.

Tech Stack
Python
Pandas
NumPy
SQL
SQLite
Project Workflow
Generate synthetic sales data.
Clean and validate the data.
Calculate weekly SKU-level demand using SQL.
Build a 4-week demand forecast.
Backtest the forecasting model.
Rank top SKUs by category.
Identify and forecast cold-start SKUs.
How to Run

Run the following commands from the project root:

bash
python generate_data.py
python clean_data.py
python run_sql.py sql/01_weekly_demand.sql data/weekly_demand.csv
python forecast.py
python backtest.py
python run_sql.py sql/02_rank_forecast.sql
python run_sql.py sql/03_cold_start.sql

Key Results
Forecast period: 6 October – 2 November 2025
SKUs forecasted: 30
Total forecast demand: 87,707 units
Total forecast value: ₹3.50 Crore
Overall MAPE: 8.81%
Baseline MAPE: 16.22%
Cold-start SKUs: 3

The model achieved better forecasting accuracy than the no-festive-uplift baseline.

Repository Outputs
weekly_demand.csv – Weekly SKU demand
forecast_next4w.csv – Four-week demand forecast
backtest.csv – Model backtesting results
forecast_cold_start.csv – Cold-start SKU forecasts
Limitations
Data is synthetic, not actual Zepto sales data.
Festive multipliers are based on limited historical festival occurrences.
Cold-start forecasts have limited historical data.
Conclusion

This project demonstrates how Python and SQL can be used to clean sales data, forecast SKU-level demand, measure model accuracy, and identify high-demand products during festive periods.
