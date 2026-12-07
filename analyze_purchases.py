"""Load in-game purchase records, rank top-selling games, and plot their share of all purchases."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


DEFAULT_TOP_N = 10


def load_purchases(csv_path: Path) -> pd.DataFrame:
    df = pd.read_csv(csv_path)
    required = {"purchase_id", "date", "game", "unit_price", "price"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"CSV must contain columns {sorted(required)}; missing {sorted(missing)}")

    df = df.copy()
    df["date"] = pd.to_datetime(df["date"], errors="raise")
    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="raise")
    df["price"] = pd.to_numeric(df["price"], errors="raise")
    if df["unit_price"].isna().any():
        raise ValueError("unit_price column contains non-numeric values")
    if df["price"].isna().any():
        raise ValueError("price column contains non-numeric values")
    if df["game"].isna().any() | (df["game"].astype(str).str.strip() == "").any():
        raise ValueError("game column contains empty values")
    return df


def game_sales_summary(df: pd.DataFrame, top_n: int = DEFAULT_TOP_N) -> pd.DataFrame:
    overall_purchases = len(df)
    overall_revenue = float(df["price"].sum())

    summary = (
        df.groupby("game", as_index=False)
        .agg(
            purchase_count=("purchase_id", "count"),
            unit_price=("unit_price", "first"),
            revenue=("price", "sum"),
        )
        .sort_values(["purchase_count", "revenue"], ascending=False)
    )
    summary["purchase_share_pct"] = (summary["purchase_count"] / overall_purchases * 100).round(2)
    summary["revenue_share_pct"] = (summary["revenue"] / overall_revenue * 100).round(2)
    summary["rank"] = range(1, len(summary) + 1)
    summary["unit_price"] = summary["unit_price"].round(2)
    summary["revenue"] = summary["revenue"].round(2)
    summary["is_top_seller"] = summary["rank"] <= top_n

    columns = [
        "rank",
        "game",
        "unit_price",
        "purchase_count",
        "purchase_share_pct",
        "revenue",
        "revenue_share_pct",
        "is_top_seller",
    ]
    return summary[columns]


def plot_top_games(summary: pd.DataFrame, output_path: Path, top_n: int = DEFAULT_TOP_N) -> None:
    top = summary.head(top_n).iloc[::-1]
    labels = [f"{row.game} ({row.purchase_share_pct:.1f}%)" for row in top.itertuples()]

    fig, ax = plt.subplots(figsize=(11, 6))
    ax.barh(labels, top["purchase_count"], color="#8b5cf6")
    ax.set_title(f"Top {top_n} games by purchase count")
    ax.set_xlabel("Number of purchases")
    ax.set_ylabel("Game")
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Rank games by in-game purchase volume.")
    parser.add_argument("--input", type=Path, default=Path("purchases.csv"), help="Input CSV of purchases")
    parser.add_argument(
        "--summary",
        type=Path,
        default=Path("purchases_summary.csv"),
        help="Output CSV with per-game totals and shares",
    )
    parser.add_argument(
        "--chart",
        type=Path,
        default=Path("top_games.png"),
        help="Output PNG chart of top-selling games",
    )
    parser.add_argument("--top", type=int, default=DEFAULT_TOP_N, help="How many top games to highlight on the chart")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    df = load_purchases(args.input)
    summary = game_sales_summary(df, top_n=args.top)
    summary.to_csv(args.summary, index=False)
    plot_top_games(summary, args.chart, top_n=args.top)

    top = summary.head(args.top)
    top_share = top["purchase_share_pct"].sum()
    print(f"Purchases: {len(df)}")
    print(f"Games: {summary.shape[0]}")
    print(f"Top {args.top} games account for {top_share:.2f}% of all purchases")
    print(f"Wrote {args.summary}")
    print(f"Wrote {args.chart}")
    print(top.to_string(index=False))


if __name__ == "__main__":
    main()
