# Weekly step summary

Python script that reads daily step counts from a CSV file, calculates weekly totals and averages, exports a weekly summary CSV, and saves a bar chart of weekly totals.

## Setup

```bash
python -m pip install -r requirements.txt
```

## Input CSV

The input file must have these columns:

- `date` — calendar date (`YYYY-MM-DD`)
- `steps` — integer step count for that day

A sample file with 4 weeks of data is included: `steps.csv`.

## Run

From this folder:

```bash
python analyze_steps.py
```

Optional paths:

```bash
python analyze_steps.py --input steps.csv --summary weekly_summary.csv --chart weekly_steps.png
```

## Output

- `weekly_summary.csv` — week label (ISO year-week), week start date, number of days, total steps, average daily steps
- `weekly_steps.png` — bar chart of weekly totals

Weeks are grouped by ISO week (Monday–Sunday).
