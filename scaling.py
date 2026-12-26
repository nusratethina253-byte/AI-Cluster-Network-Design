
import math
import networkx as nx

from topologies.fat_tree import (
    create_two_tier_fat_tree,
    create_three_tier_fat_tree,
    create_two_tier_multi_plane_fat_tree
)

from topologies.dragonfly import create_dragonfly
from topologies.jellyfish import create_jellyfish
from analysis.cost import calculate_cost
from analysis.bandwidth import calculate_bisection_bandwidth


def keep_exact_gpus(G, target):
    """Remove excess GPU nodes while preserving the switch network."""

    gpu_nodes = [
        node for node, data in G.nodes(data=True)
        if data.get("type") == "gpu"
    ]

    for gpu in gpu_nodes[target:]:
        G.remove_node(gpu)

    return G


def build_two_tier(target):

    return create_two_tier_multi_plane_fat_tree(
        num_gpus=target,
        planes=4,
        gpus_per_leaf=32
    )


def build_three_tier(target):
    k = 2

    while (k ** 3) // 4 < target:
        k += 2

    G = create_three_tier_fat_tree(k=k)

    return keep_exact_gpus(G, target)


def build_dragonfly(target):
    gpus_per_router = 2
    routers_per_group = 2

    gpus_per_group = gpus_per_router * routers_per_group
    groups = math.ceil(target / gpus_per_group)

    G = create_dragonfly(
        groups=groups,
        routers_per_group=routers_per_group,
        gpus_per_router=gpus_per_router
    )

    return keep_exact_gpus(G, target)


def build_jellyfish(target):
    gpus_per_switch = 2

    switches = math.ceil(target / gpus_per_switch)

    # Ensure an even number of switches for degree 3
    if switches % 2 != 0:
        switches += 1

    G = create_jellyfish(
        num_switches=switches,
        degree=3,
        gpus_per_switch=gpus_per_switch,
        seed=42
    )

    return keep_exact_gpus(G, target)


builders = {
    "Two-Tier Fat-Tree": build_two_tier,
    "Three-Tier Fat-Tree": build_three_tier,
    "Dragonfly": build_dragonfly,
    "Jellyfish": build_jellyfish
}


if __name__ == "__main__":

    gpu_counts = [1000, 2000, 4000, 8000]

    for count in gpu_counts:

        print(f"\n========== {count} GPUs ==========")

        for name, builder in builders.items():

            network = builder(count)

            actual_gpus = sum(
                1 for _, data in network.nodes(data=True)
                if data.get("type") == "gpu"
            )

            switches = sum(
                1 for _, data in network.nodes(data=True)
                if data.get("type") == "switch"
            )

            print(f"\n{name}")
            print("GPUs:", actual_gpus)
            print("Switches:", switches)
            print("Total nodes:", network.number_of_nodes())
            print("Total links:", network.number_of_edges())

            assert actual_gpus == count


    print("\n========== NETWORK COST COMPARISON ==========")

    for count in [1000, 2000, 4000, 8000]:
        print(f"\n========== {count} GPUs ==========")

        for name, builder in builders.items():
            G = builder(count)
            result = calculate_cost(G)

            print(f"\n{name}")
            print("Switches:", result["switches"])
            print("Network links:", result["network_links"])
            print("GPU links:", result["gpu_links"])
            print("Switch cost: $", f'{result["switch_cost"]:,.0f}')
            print("Optics cost: $", f'{result["optics_cost"]:,.0f}')
            print("Cable cost: $", f'{result["cable_cost"]:,.0f}')
            print("TOTAL COST: $", f'{result["total_cost"]:,.0f}')


    print("\n========== BISECTION BANDWIDTH COMPARISON ==========")

    for count in [1000, 2000, 4000, 8000]:
        print(f"\n========== {count} GPUs ==========")

        for name, builder in builders.items():
            G = builder(count)
            result = calculate_bisection_bandwidth(G)

            print(f"\n{name}")
            print("Cut links:", result["cut_links"])
            print("Bisection bandwidth:",
                f'{result["bandwidth_tbps"]:.2f} Tbps')


