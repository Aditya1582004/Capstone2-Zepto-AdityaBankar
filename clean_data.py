"""Clean the supplied daily sales file according to Part A1."""
from pathlib import Path
import pandas as pd

DATA_DIR = Path("data")
INPUT_PATH = DATA_DIR / "raw_daily_sales.csv"
OUTPUT_PATH = DATA_DIR / "clean_daily_sales.csv"


def report_step(label: str, frame: pd.DataFrame) -> None:
    """Print row count and distinct SKU count for a cleaning checkpoint."""
    print(f"{label}: rows={len(frame):,}; distinct_sku_id={frame['sku_id'].nunique(dropna=True):,}")


def main() -> None:
    """Apply A1 rules in the required order and save the clean daily table."""
    df = pd.read_csv(INPUT_PATH)
    report_step("Before cleaning", df)

    before = len(df)
    df = df.drop_duplicates().copy()
    print(f"Rule 1 — exact duplicates removed: {before - len(df):,}")
    report_step("After rule 1", df)

    df["sku_id"] = df["sku_id"].astype("string").str.strip().str.upper()
    report_step("After rule 2", df)

    price_text = df["selling_price"].astype("string").str.replace(r"[^0-9]", "", regex=True)
    df["price_inr"] = pd.to_numeric(price_text, errors="coerce").astype("Int64")
    df = df.drop(columns=["selling_price"])
    report_step("After rule 3", df)

    units = pd.to_numeric(df["units_sold"], errors="coerce")
    entry_error_count = int((units > 1000).sum())
    df.loc[units > 1000, "units_sold"] = pd.NA
    df["units_sold"] = pd.to_numeric(df["units_sold"], errors="coerce")
    print(f"Rule 4 — units_sold above 1,000 blanked: {entry_error_count:,}")
    report_step("After rule 4", df)

    # Rule 5: existing missing values remain missing; they are never replaced with zero.
    df = df[["sale_date", "sku_id", "units_sold", "price_inr"]]
    df.to_csv(OUTPUT_PATH, index=False)
    print(f"Rule 5 — blank units_sold retained: {int(df['units_sold'].isna().sum()):,}")
    print(f"Saved {OUTPUT_PATH}; final rows={len(df):,}; distinct SKUs={df['sku_id'].nunique():,}")


if __name__ == "__main__":
    main()
