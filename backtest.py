"""Run Part C rolling-origin backtests and calculate MAPE and error bands."""
from pathlib import Path
import numpy as np
import pandas as pd
from forecast import load_inputs, make_forecast

OUTPUT_DIR = Path("outputs")
ORIGINS = (94, 113, 134)


def ape(actual, forecast):
    """Absolute percentage error, in percent."""
    return abs(actual - forecast) / actual * 100


def build_backtest(weekly: pd.DataFrame, sku: pd.DataFrame,
                   calendar: pd.DataFrame) -> pd.DataFrame:
    """Run the Part B forecast at each required origin and attach actuals and errors."""
    frames = []
    for origin in ORIGINS:
        predictions = make_forecast(origin, weekly, sku, calendar)
        actuals = weekly[["sku_id", "week_no", "weekly_units"]]
        merged = predictions.merge(actuals, on=["sku_id", "week_no"], how="inner")
        merged["origin"] = origin
        merged["actual_units"] = merged["weekly_units"]
        merged["no_uplift_forecast"] = merged["baseline_units"]
        merged["model_ape"] = [ape(a, f) for a, f in zip(merged["actual_units"], merged["forecast_units"])]
        merged["no_uplift_ape"] = [ape(a, f) for a, f in zip(merged["actual_units"], merged["no_uplift_forecast"])]
        merged["relative_error"] = (merged["actual_units"] - merged["forecast_units"]) / merged["forecast_units"]
        frames.append(merged[["origin", "sku_id", "week_no", "festival_label", "category",
                              "baseline_units", "multiplier", "forecast_units", "no_uplift_forecast",
                              "actual_units", "model_ape", "no_uplift_ape", "relative_error"]]
                      if "category" in merged.columns else
                      merged.assign(category=merged["sku_id"].map(sku.set_index("sku_id")["category"]))[
                          ["origin", "sku_id", "week_no", "festival_label", "category", "baseline_units",
                           "multiplier", "forecast_units", "no_uplift_forecast", "actual_units",
                           "model_ape", "no_uplift_ape", "relative_error"]])
    return pd.concat(frames, ignore_index=True)


def accuracy_tables(backtest: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Calculate overall, festive split and category MAPE for model and no-uplift."""
    overall = pd.DataFrame([{
        "scope": "Overall", "model_mape": backtest["model_ape"].mean(),
        "no_uplift_mape": backtest["no_uplift_ape"].mean(), "rows": len(backtest)}])
    festive = (backtest.assign(week_type=np.where(backtest["festival_label"].fillna("") == "", "Non-festive", "Festive"))
               .groupby("week_type", as_index=False)
               .agg(model_mape=("model_ape", "mean"), no_uplift_mape=("no_uplift_ape", "mean"), rows=("sku_id", "size")))
    category = (backtest.groupby("category", as_index=False)
                .agg(model_mape=("model_ape", "mean"), no_uplift_mape=("no_uplift_ape", "mean"), rows=("sku_id", "size")))
    return overall, festive, category


def calculate_band(backtest: pd.DataFrame, forecast_path: Path) -> dict:
    """Calculate the C3 empirical error band and append lower/upper units to the main forecast."""
    errors = backtest["relative_error"].dropna()
    mu = float(errors.mean())
    sd = float(errors.std(ddof=1))
    within_1 = float(((errors >= mu - sd) & (errors <= mu + sd)).mean() * 100)
    within_2 = float(((errors >= mu - 2 * sd) & (errors <= mu + 2 * sd)).mean() * 100)
    forecast = pd.read_csv(forecast_path)
    forecast["lower_units"] = forecast["forecast_units"] * (1 + mu - 1.96 * sd)
    forecast["upper_units"] = forecast["forecast_units"] * (1 + mu + 1.96 * sd)
    forecast.to_csv(forecast_path, index=False)
    backtest["band_lower"] = backtest["forecast_units"] * (1 + mu - 1.96 * sd)
    backtest["band_upper"] = backtest["forecast_units"] * (1 + mu + 1.96 * sd)
    coverage = float(((backtest["actual_units"] >= backtest["band_lower"]) &
                      (backtest["actual_units"] <= backtest["band_upper"])).mean() * 100)
    return {"mu": mu, "sd": sd, "within_1_sd_pct": within_1,
            "within_2_sd_pct": within_2, "backtest_actual_coverage_pct": coverage}


def main() -> None:
    """Generate backtest.csv, print C2 MAPE tables and calculate the C3 band."""
    OUTPUT_DIR.mkdir(exist_ok=True)
    weekly, sku, calendar = load_inputs()
    backtest = build_backtest(weekly, sku, calendar)
    backtest.to_csv(OUTPUT_DIR / "backtest.csv", index=False)
    overall, festive, category = accuracy_tables(backtest)
    print("C2 overall MAPE (percent):\n", overall.to_string(index=False))
    print("C2 festive/non-festive MAPE (percent):\n", festive.to_string(index=False))
    print("C2 category MAPE (percent):\n", category.to_string(index=False))
    band = calculate_band(backtest, OUTPUT_DIR / "forecast_next4w.csv")
    print("C3 error band (relative error units):", band)
    print("Backtest rows:", len(backtest))


if __name__ == "__main__":
    main()
