import pandas as pd
import matplotlib.pyplot as plt
import os

df = pd.read_csv("results/benchmark_results.csv")

os.makedirs("results/graphs", exist_ok=True)

# 1. Completion time vs GPU count
for workload in ["All-Reduce", "All-to-All"]:

    for routing in ["ECMP", "Packet Spraying", "Adaptive"]:

        subset = df[
            (df["Workload"] == workload) &
            (df["Routing"] == routing)
        ]

        plt.figure(figsize=(10, 6))

        for topology in subset["Topology"].unique():

            data = subset[
                subset["Topology"] == topology
            ].sort_values("GPUs")

            plt.plot(
                data["GPUs"],
                data["Estimated Time (ms)"],
                marker="o",
                label=topology
            )

        plt.title(f"{workload} - {routing}")
        plt.xlabel("Number of GPUs")
        plt.ylabel("Estimated Completion Time (ms)")
        plt.legend()
        plt.grid(True)
        plt.tight_layout()

        filename = f"{workload}_{routing}.png"

        plt.savefig(
            os.path.join("results/graphs", filename),
            dpi=300
        )

        plt.close()


# 2. Average hops vs GPU count
subset = df[
    (df["Workload"] == "All-Reduce") &
    (df["Routing"] == "ECMP")
]

plt.figure(figsize=(10, 6))

for topology in subset["Topology"].unique():

    data = subset[
        subset["Topology"] == topology
    ].sort_values("GPUs")

    plt.plot(
        data["GPUs"],
        data["Average Hops"],
        marker="o",
        label=topology
    )

plt.title("Average Hops vs GPU Count")
plt.xlabel("Number of GPUs")
plt.ylabel("Average Hops")
plt.legend()
plt.grid(True)
plt.tight_layout()

plt.savefig(
    "results/graphs/average_hops.png",
    dpi=300
)

plt.close()

print("All benchmark graphs generated successfully.")