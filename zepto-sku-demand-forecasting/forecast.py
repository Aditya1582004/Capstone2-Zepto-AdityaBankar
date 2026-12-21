"""Implement R2, R4 and R5 forecasting plus the E3 cold-start extension."""
from pathlib import Path
from typing import Optional, Tuple
import pandas as pd
import numpy as np

DATA_DIR = Path("data")
OUTPUT_DIR = Path("outputs")
WEEKLY_PATH = DATA_DIR / "weekly_demand.csv"
SKU_PATH = DATA_DIR / "sku_master.csv"
CALENDAR_PATH = DATA_DIR / "calendar.csv"


def load_inputs() -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Load weekly demand, SKU master and calendar tables."""
    weekly = pd.read_csv(WEEKLY_PATH)
    sku = pd.read_csv(SKU_PATH)
    calendar = pd.read_csv(CALENDAR_PATH)
    weekly["festival_label"] = weekly["festival_label"].fillna("")
    calendar["festival_label"] = calendar["festival_label"].fillna("")
    return weekly, sku, calendar


def baseline(weekly: pd.DataFrame, sku_id: str, week_no: int) -> Optional[float]:
    """Return R2 baseline for a SKU/week, or None when fewer than four eligible weeks exist."""
    history = weekly[
        (weekly["sku_id"] == sku_id)
        & weekly["week_no"].between(week_no - 12, week_no - 1)
        & (weekly["is_festive_week"] == 0)
    ]
    if len(history) < 4:
        return None
    return float(history["weekly_units"].mean())


def _historical_ratios(weekly: pd.DataFrame, sku: pd.DataFrame, origin: int) -> pd.DataFrame:
    """Build qualifying SKU festive ratios using only weeks at or before origin."""
    rows = []
    categories = sku.set_index("sku_id")["category"].to_dict()
    for row in weekly[(weekly["week_no"] <= origin) & (weekly["is_festive_week"] == 1)].itertuples(index=False):
        base = baseline(weekly, row.sku_id, int(row.week_no))
        if base is not None and base != 0:
            rows.append({"sku_id": row.sku_id, "category": categories[row.sku_id],
                         "festival_label": row.festival_label, "week_no": int(row.week_no),
                         "ratio": float(row.weekly_units) / base})
    return pd.DataFrame(rows, columns=["sku_id", "category", "festival_label", "week_no", "ratio"])


def festive_multipliers(weekly: pd.DataFrame, sku: pd.DataFrame, origin: int) -> pd.DataFrame:
    """Return R4 mean festive ratios by category and festival label through origin."""
    ratios = _historical_ratios(weekly, sku, origin)
    if ratios.empty:
        return pd.DataFrame(columns=["category", "festival_label", "multiplier"])
    return (ratios.groupby(["category", "festival_label"], as_index=False)["ratio"]
            .mean().rename(columns={"ratio": "multiplier"}))


def make_forecast(origin: int, weekly: pd.DataFrame | None = None,
                  sku: pd.DataFrame | None = None,
                  calendar: pd.DataFrame | None = None) -> pd.DataFrame:
    """Apply R5 for four weeks after origin; all model inputs are restricted to origin history."""
    if weekly is None or sku is None or calendar is None:
        weekly, sku, calendar = load_inputs()
    history = weekly[weekly["week_no"] <= origin].copy()
    multipliers = festive_multipliers(history, sku, origin)
    future_calendar = (calendar[calendar["week_no"].between(origin + 1, origin + 4)]
                       .drop_duplicates("week_no").sort_values("week_no"))
    if len(future_calendar) != 4:
        raise ValueError(f"Calendar must contain four forecast weeks after origin {origin}.")
    sku_categories = sku.set_index("sku_id")["category"].to_dict()
    price_lookup = (weekly[weekly["week_no"] <= origin].sort_values("week_no")
                    .groupby("sku_id")["price_inr"].last().to_dict())
    rows = []
    for sku_id, category in sku_categories.items():
        base = baseline(history, sku_id, origin + 1)
        if base is None:
            continue
        for week in future_calendar.itertuples(index=False):
            label = week.festival_label if week.festival_label else ""
            match = multipliers[(multipliers["category"] == category) &
                                (multipliers["festival_label"] == label)] if label else pd.DataFrame()
            multiplier = float(match["multiplier"].iloc[0]) if not match.empty else 1.0
            forecast_units = base * multiplier
            price = int(price_lookup[sku_id])
            rows.append({"sku_id": sku_id, "week_no": int(week.week_no),
                         "week_start": week.week_start, "festival_label": label,
                         "baseline_units": base, "multiplier": multiplier,
                         "forecast_units": forecast_units, "price_inr": price,
                         "value_inr": forecast_units * price})
    return pd.DataFrame(rows)


def make_cold_start_forecast(weekly: pd.DataFrame, sku: pd.DataFrame,
                             calendar: pd.DataFrame, origin: int = 144) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Create E3 forecasts and Navratri reality-check rows for SKUs failing R2."""
    multipliers = festive_multipliers(weekly[weekly["week_no"] <= origin], sku, origin)
    future_calendar = (calendar[calendar["week_no"].between(origin + 1, origin + 4)]
                       .drop_duplicates("week_no").sort_values("week_no"))
    counts = (weekly[weekly["week_no"].between(133, 144)]
              .assign(non_festive=lambda x: (x["is_festive_week"] == 0).astype(int))
              .groupby("sku_id", as_index=False)["non_festive"].sum()
              .rename(columns={"non_festive": "n_weeks"}))
    cold_ids = counts.loc[counts["n_weeks"] < 4, "sku_id"].tolist()
    category_map = sku.set_index("sku_id")["category"].to_dict()
    price_map = sku.set_index("sku_id")["sku_name"].to_dict()
    price_lookup = weekly.groupby("sku_id")["price_inr"].last().to_dict()
    forecast_rows, check_rows = [], []
    for sku_id in cold_ids:
        category = category_map[sku_id]
        hist = weekly[(weekly["sku_id"] == sku_id) & weekly["week_no"].between(133, 144)
                      & (weekly["is_festive_week"] == 0)]
        n = len(hist)
        own_base = float(hist["weekly_units"].mean()) if n else np.nan
        sample_sd = float(hist["weekly_units"].std(ddof=1)) if n > 1 else np.nan
        se_margin = 1.96 * sample_sd / np.sqrt(n) if n > 1 else np.nan
        for week in future_calendar.itertuples(index=False):
            label = week.festival_label if week.festival_label else ""
            match = multipliers[(multipliers["category"] == category) &
                                (multipliers["festival_label"] == label)] if label else pd.DataFrame()
            mult = float(match["multiplier"].iloc[0]) if not match.empty else 1.0
            pred = own_base * mult
            forecast_rows.append({"sku_id": sku_id, "week_no": int(week.week_no),
                                  "festival_label": label, "n_weeks": n,
                                  "baseline_units": own_base, "multiplier": mult,
                                  "forecast_units": pred, "price_inr": int(price_lookup[sku_id]),
                                  "value_inr": pred * int(price_lookup[sku_id])})
        for actual_row in weekly[(weekly["sku_id"] == sku_id) & weekly["week_no"].isin([143, 144])].itertuples(index=False):
            nav = multipliers[(multipliers["category"] == category) &
                              (multipliers["festival_label"] == "Navratri")]
            nav_mult = float(nav["multiplier"].iloc[0]) if not nav.empty else np.nan
            predicted = own_base * nav_mult
            ape = abs(float(actual_row.weekly_units) - predicted) / float(actual_row.weekly_units) * 100
            check_rows.append({"sku_id": sku_id, "week_no": int(actual_row.week_no),
                               "actual_units": float(actual_row.weekly_units),
                               "baseline_units": own_base, "navratri_multiplier": nav_mult,
                               "predicted_units": predicted, "ape": ape,
                               "n_weeks": n, "sample_sd": sample_sd,
                               "lower_baseline": own_base - se_margin if n > 1 else np.nan,
                               "upper_baseline": own_base + se_margin if n > 1 else np.nan})
    return pd.DataFrame(forecast_rows), pd.DataFrame(check_rows)


def main() -> None:
    """Generate the origin-144 forecast and E3 cold-start outputs and print summaries."""
    OUTPUT_DIR.mkdir(exist_ok=True)
    weekly, sku, calendar = load_inputs()
    forecast = make_forecast(144, weekly, sku, calendar)
    forecast.to_csv(OUTPUT_DIR / "forecast_next4w.csv", index=False)
    cold, checks = make_cold_start_forecast(weekly, sku, calendar, 144)
    cold.to_csv(OUTPUT_DIR / "forecast_cold_start.csv", index=False)
    print("Forecast rows:", len(forecast))
    print(forecast.groupby("week_no", as_index=False).agg(
        cluster_units=("forecast_units", "sum"), cluster_value_inr=("value_inr", "sum")).to_string(index=False))
    print("Cold-start SKUs:", ", ".join(cold["sku_id"].drop_duplicates().tolist()))
    print("Cold-start forecast rows:", len(cold))
    print("Navratri reality check and baseline intervals:")
    print(checks.to_string(index=False))
    cold_total = cold.groupby("sku_id", as_index=False)["value_inr"].sum()
    print("Cold-start four-week INR total:", cold_total["value_inr"].sum())


if __name__ == "__main__":
    main()
