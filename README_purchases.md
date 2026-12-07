# In-game purchase summary

Python script that reads in-game purchase records from a CSV file, ranks games by how many purchases they generated, and shows each game's share of all purchases.

This is a separate analysis from the weekly step-count script in this folder. Use the files with the `_purchases` postfix so the original step-count files stay unchanged.

## Setup

```bash
python -m pip install -r requirements_purchases.txt
```

## Input CSV

The input file must have these columns:

- `purchase_id` — unique purchase identifier
- `date` — purchase date (`YYYY-MM-DD`)
- `game` — game title
- `unit_price` — cost of a single copy of the game in USD
- `price` — amount paid for this purchase in USD (one copy in the sample data)

A sample file is included: `purchases.csv` (20+ games, 1000+ purchases).

## Run

From this folder:

```bash
python analyze_purchases.py
```

Optional paths:

```bash
python analyze_purchases.py --input purchases.csv --summary purchases_summary.csv --chart top_games.png --top 10
```

## Output

- `purchases_summary.csv` — every game ranked by purchase count, with unit price, purchase share (%), revenue, and revenue share (%)
- `top_games.png` — horizontal bar chart of the top-selling games; labels include each game's percentage of all purchases

`is_top_seller` in the summary CSV is `True` for the top N games (default 10).
