"""Load daily step counts, compute weekly totals/averages, and plot a bar chart."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


def load_steps(csv_path: Path) -> pd.DataFrame:
    df = pd.read_csv(csv_path)
    required = {"date", "steps"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"CSV must contain columns {sorted(required)}; missing {sorted(missing)}")

    df = df.copy()
    df["date"] = pd.to_datetime(df["date"], errors="raise")
    df["steps"] = pd.to_numeric(df["steps"], errors="raise")
    if df["steps"].isna().any():
        raise ValueError("steps column contains non-numeric values")
    return df.sort_values("date")


def weekly_summary(df: pd.DataFrame) -> pd.DataFrame:
    grouped = df.copy()
    iso = grouped["date"].dt.isocalendar()
    grouped["iso_year"] = iso.year.astype(int)
    grouped["iso_week"] = iso.week.astype(int)
    grouped["week_start"] = grouped["date"] - pd.to_timedelta(grouped["date"].dt.day_of_week, unit="D")

    summary = (
        grouped.groupby(["iso_year", "iso_week", "week_start"], as_index=False)
        .agg(
            days=("steps", "count"),
            total_steps=("steps", "sum"),
            average_steps=("steps", "mean"),
        )
        .sort_values("week_start")
    )
    summary["week_label"] = summary.apply(
        lambda row: f"{int(row['iso_year'])}-W{int(row['iso_week']):02d}",
        axis=1,
    )
    summary["average_steps"] = summary["average_steps"].round(1)
    return summary[["week_label", "week_start", "days", "total_steps", "average_steps"]]


def plot_weekly_totals(summary: pd.DataFrame, output_path: Path) -> None:
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(summary["week_label"], summary["total_steps"], color="#3b82f6")
    ax.set_title("Weekly step totals")
    ax.set_xlabel("Week")
    ax.set_ylabel("Total steps")
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Summarize daily step counts by week.")
    parser.add_argument("--input", type=Path, default=Path("steps.csv"), help="Input CSV with date,steps columns")
    parser.add_argument(
        "--summary",
        type=Path,
        default=Path("weekly_summary.csv"),
        help="Output CSV with weekly totals and averages",
    )
    parser.add_argument(
        "--chart",
        type=Path,
        default=Path("weekly_steps.png"),
        help="Output PNG bar chart of weekly totals",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    df = load_steps(args.input)
    summary = weekly_summary(df)
    summary.to_csv(args.summary, index=False)
    plot_weekly_totals(summary, args.chart)
    print(f"Wrote {args.summary}")
    print(f"Wrote {args.chart}")
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
