import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

OUTPUT_DIR = Path("results/graphs")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Cost in million USD
costs = {
    "Two-Tier Fat-Tree": [5.1232, 9.9288, 19.54, 43.48],
    "Three-Tier Fat-Tree": [7.6528, 13.1, 24.7418, 42.0224],
    "Dragonfly": [9.475, 18.95, 37.9, 75.8],
    "Jellyfish": [8.925, 17.85, 35.7, 71.4]
}

# Estimated graph-cut bandwidth in Tbps
bandwidth = {
    "Two-Tier Fat-Tree": [172.8, 208, 422.4, 1676.8],
    "Three-Tier Fat-Tree": [206.4, 400.8, 865.6, 1640.8],
    "Dragonfly": [141.6, 293.6, 562.4, 1144.8],
    "Jellyfish": [47.2, 94.4, 181.6, 348.8]
}

# Graph 1: Cost vs Bandwidth
plt.figure(figsize=(10, 6))

for topology in costs:
    plt.plot(
        costs[topology],
        bandwidth[topology],
        marker="o",
        linewidth=2,
        label=topology
    )

plt.xlabel("Network Cost (Million USD)")
plt.ylabel("Estimated Graph-Cut Bandwidth (Tbps)")
plt.title("Network Cost vs Estimated Bandwidth")
plt.legend()
plt.grid(True)
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "cost_vs_bandwidth.png",
    dpi=300
)

plt.close()

print("Cost vs bandwidth graph generated.")

# Load benchmark results
df = pd.read_csv("results/benchmark_results.csv")

# Normalize topology names
def normalize(name):
    name = str(name).lower().replace("-", " ")

    if "two" in name:
        return "Two-Tier Fat-Tree"
    if "three" in name:
        return "Three-Tier Fat-Tree"
    if "dragonfly" in name:
        return "Dragonfly"
    if "jellyfish" in name:
        return "Jellyfish"

    return name

df["Topology"] = df["Topology"].apply(normalize)

# Graph 2: Cost vs All-Reduce Time
gpu_counts = [1000, 2000, 4000, 8000]

plt.figure(figsize=(10, 6))

for topology in costs:

    times = []

    for gpu in gpu_counts:

        rows = df[
            (df["Topology"] == topology)
            & (df["GPUs"] == gpu)
            & df["Workload"].str.contains(
                "reduce", case=False, na=False
            )
            & df["Routing"].str.contains(
                "adaptive", case=False, na=False
            )
        ]

        if rows.empty:
            times.append(float("nan"))
        else:
            times.append(
                rows["Estimated Time (ms)"].iloc[0]
            )

    plt.plot(
        costs[topology],
        times,
        marker="o",
        linewidth=2,
        label=topology
    )

plt.xlabel("Network Cost (Million USD)")
plt.ylabel("Estimated Communication Time (ms)")
plt.title("Cost vs Estimated All-Reduce Communication Time")
plt.legend()
plt.grid(True)
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "cost_vs_communication_time.png",
    dpi=300
)

plt.close()

print("Cost vs communication time graph generated.")
print("All cost-performance graphs generated successfully.")