# CSV Data Analyzer with Pandas
# Drop in any CSV and get a full analysis — shape, dtypes,
# null counts, numeric summaries, and a correlation matrix,
# all formatted in beautiful Rich tables.
#
# Install: pip install pandas rich tabulate
# Usage:   python csv_analyzer.py data.csv

import sys
import pandas as pd
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import box

console = Console()

def analyze(filepath):
    # Load the CSV into a Pandas DataFrame
    df = pd.read_csv(filepath)
    console.print(Panel(
        f"[bold]{filepath}[/bold]  |  {df.shape[0]} rows × {df.shape[1]} cols",
        expand=False
    ))

    # --- Column overview: type, null count, unique values ---
    col_table = Table("Column", "Type", "Nulls", "Unique", box=box.SIMPLE_HEAD)
    for col in df.columns:
        nulls = df[col].isnull().sum()
        null_str = f"[red]{nulls}[/red]" if nulls > 0 else "[green]0[/green]"
        col_table.add_row(col, str(df[col].dtype), null_str, str(df[col].nunique()))
    console.print("\n[bold]Column overview[/bold]")
    console.print(col_table)

    # --- Numeric summary (mean, std, min, max, etc.) ---
    num_df = df.select_dtypes(include="number")
    if not num_df.empty:
        desc = num_df.describe().round(2)
        sum_table = Table(box=box.SIMPLE_HEAD)
        sum_table.add_column("Stat", style="dim")
        for col in desc.columns:
            sum_table.add_column(col, justify="right")
        for stat in desc.index:
            sum_table.add_row(stat, *[str(desc.loc[stat, c]) for c in desc.columns])
        console.print("\n[bold]Numeric summary[/bold]")
        console.print(sum_table)

        # --- Correlation matrix (highlight strong correlations) ---
        if len(num_df.columns) > 1:
            corr = num_df.corr().round(2)
            corr_table = Table(box=box.SIMPLE_HEAD)
            corr_table.add_column("", style="dim")
            for col in corr.columns:
                corr_table.add_column(col, justify="right")
            for idx in corr.index:
                vals = []
                for col in corr.columns:
                    v = corr.loc[idx, col]
                    # Green = strong positive, Red = strong negative correlation
                    color = "green" if v > 0.7 and idx != col else "red" if v < -0.7 else ""
                    vals.append(f"[{color}]{v}[/{color}]" if color else str(v))
                corr_table.add_row(idx, *vals)
            console.print("\n[bold]Correlation matrix[/bold]")
            console.print(corr_table)

    # --- Show first 5 rows as a sample ---
    console.print("\n[bold]First 5 rows[/bold]")
    sample = Table(box=box.SIMPLE_HEAD)
    for col in df.columns:
        sample.add_column(col)
    for _, row in df.head(5).iterrows():
        sample.add_row(*[str(v) for v in row])
    console.print(sample)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python csv_analyzer.py <file.csv>")
    else:
        analyze(sys.argv[1])
