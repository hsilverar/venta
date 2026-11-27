from pathlib import Path
import pandas as pd
from scipy.stats import mannwhitneyu

source = Path("results/raw_measurements.csv")
if not source.exists():
    raise SystemExit("No existe results/raw_measurements.csv. Ejecute primero benchmark.py.")

df = pd.read_csv(source)
summary = (
    df.groupby(["mode", "lines"])["elapsed_seconds"]
      .agg(
          n="count",
          median_seconds="median",
          mean_seconds="mean",
          p95_seconds=lambda x: x.quantile(0.95),
          p99_seconds=lambda x: x.quantile(0.99),
          std_seconds="std"
      )
      .reset_index()
)
Path("results").mkdir(exist_ok=True)
summary.to_csv("results/summary.csv", index=False)

comparisons = []
for size in sorted(df["lines"].unique()):
    subset = df[df["lines"] == size]
    for a, b in [("M0", "M1"), ("M1", "M2"), ("M2", "M3"), ("M0", "M3")]:
        x = subset[subset["mode"] == a]["elapsed_seconds"]
        y = subset[subset["mode"] == b]["elapsed_seconds"]
        if len(x) and len(y):
            test = mannwhitneyu(x, y, alternative="two-sided")
            med_a, med_b = x.median(), y.median()
            delta = med_a - med_b
            reduction = (delta / med_a * 100) if med_a else 0
            comparisons.append({
                "lines": size, "comparison": f"{a}->{b}",
                "median_difference_seconds": delta,
                "reduction_percent": reduction,
                "mann_whitney_p": test.pvalue
            })

pd.DataFrame(comparisons).to_csv("results/comparisons.csv", index=False)
print("Generados results/summary.csv y results/comparisons.csv")
print(summary.to_string(index=False))
