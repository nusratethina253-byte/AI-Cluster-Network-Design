import pandas as pd
import os

from scaling import builders

from simulation.traffic import (
    generate_all_reduce_flows,
    generate_all_to_all_flows
)

from simulation.routing import (
    ecmp_route,
    packet_spraying_routes,
    adaptive_route
)

LINK_CAPACITY_GBPS = 400
MESSAGE_SIZE_MB = 10
PACKETS_PER_FLOW = 10
SAMPLE_SIZE = 500


def record_path_load(path, link_loads, traffic_gb):
    for i in range(len(path) - 1):
        edge = tuple(sorted((path[i], path[i + 1])))

        link_loads[edge] = (
            link_loads.get(edge, 0) + traffic_gb
        )


def run_routing_experiment(G, flows, strategy):
    link_loads = {}
    successful_flows = 0
    total_hops = 0
    total_paths = 0

    traffic_gb = MESSAGE_SIZE_MB * 8 / 1000

    for source, destination in flows:

        if strategy == "ECMP":
            path = ecmp_route(G, source, destination)
            paths = [path] if path else []

        elif strategy == "Packet Spraying":
            paths = packet_spraying_routes(
                G,
                source,
                destination,
                packets=PACKETS_PER_FLOW
            )

        elif strategy == "Adaptive":
            path = adaptive_route(
                G,
                source,
                destination,
                link_loads
            )
            paths = [path] if path else []

        else:
            raise ValueError("Unknown routing strategy")

        if not paths:
            continue

        successful_flows += 1
        path_traffic = traffic_gb / len(paths)

        for path in paths:
            total_hops += len(path) - 1
            total_paths += 1

            record_path_load(
                path,
                link_loads,
                path_traffic
            )

    max_link_load = max(link_loads.values(), default=0)

    completion_time_ms = (
        max_link_load / LINK_CAPACITY_GBPS
    ) * 1000

    average_hops = (
        total_hops / total_paths if total_paths else 0
    )

    return {
        "successful_flows": successful_flows,
        "average_hops": average_hops,
        "completion_time_ms": completion_time_ms,
        "used_links": len(link_loads),
        "shared_link_load": sum(
            max(0, load - traffic_gb)
            for load in link_loads.values()
        )
    }


def main():
    results = []
    gpu_counts = [1000, 2000, 4000, 8000]

    strategies = [
        "ECMP",
        "Packet Spraying",
        "Adaptive"
    ]

    for count in gpu_counts:

        print(f"\n========== {count} GPUs ==========")

        for name, builder in builders.items():

            G = builder(count)

            print(f"\n{name}")

            workloads = {
                "All-Reduce": generate_all_reduce_flows(G),
                "All-to-All": generate_all_to_all_flows(
                    G,
                    sample_size=SAMPLE_SIZE
                )
            }

            for workload, flows in workloads.items():

                print(f"\n--- {workload} ---")

                for strategy in strategies:

                    result = run_routing_experiment(
                        G,
                        flows,
                        strategy
                    )

                    results.append({
                        "GPUs": count,
                        "Topology": name,
                        "Workload": workload,
                        "Routing": strategy,
                        "Successful Flows": result["successful_flows"],
                        "Average Hops": result["average_hops"],
                        "Estimated Time (ms)": result["completion_time_ms"],
                        "Used Links": result["used_links"]
                    })

                    print(f"\n{strategy}")

                    print(
                        "Successful flows:",
                        result["successful_flows"]
                    )

                    print(
                        "Average hops:",
                        round(result["average_hops"], 2)
                    )

                    print(
                        "Estimated completion time:",
                        round(result["completion_time_ms"], 4),
                        "ms"
                    )

                    print(
                        "Used links:",
                        result["used_links"]
                    )

    os.makedirs("results", exist_ok=True)

    df = pd.DataFrame(results)

    df.to_csv(
        "results/benchmark_results.csv",
        index=False
    )

    print("\nBenchmark results saved successfully.")

if __name__ == "__main__":
    main()