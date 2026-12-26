import networkx as nx
import math


def create_two_tier_fat_tree(leaves=4, spines=2, gpus_per_leaf=2):

    G = nx.Graph()

    # Create spine switches
    for i in range(spines):
        G.add_node(f"Spine_{i}", type="switch")

    # Create leaf switches
    for i in range(leaves):
        G.add_node(f"Leaf_{i}", type="switch")

        # Connect each leaf to every spine
        for j in range(spines):
            G.add_edge(f"Leaf_{i}", f"Spine_{j}")

        # Connect GPUs to leaf switches
        for j in range(gpus_per_leaf):
            gpu = f"GPU_{i}_{j}"
            G.add_node(gpu, type="gpu")
            G.add_edge(gpu, f"Leaf_{i}")

    return G


def create_three_tier_fat_tree(k=4):

    if k % 2 != 0 or k < 2:
        raise ValueError("k must be a positive even number")

    G = nx.Graph()
    half = k // 2

    # Create core switches
    for i in range(half):
        for j in range(half):
            G.add_node(f"Core_{i}_{j}", type="switch")

    # Create pods
    for pod in range(k):

        for i in range(half):

            agg = f"Agg_{pod}_{i}"
            edge = f"Edge_{pod}_{i}"

            G.add_node(agg, type="switch")
            G.add_node(edge, type="switch")

            # Connect aggregation switches to core
            for j in range(half):
                G.add_edge(agg, f"Core_{i}_{j}")

            # Connect edge to aggregation switches
            for j in range(half):
                G.add_edge(edge, f"Agg_{pod}_{j}")

            # Connect GPUs to edge switches
            for j in range(half):
                gpu = f"GPU_{pod}_{i}_{j}"
                G.add_node(gpu, type="gpu")
                G.add_edge(gpu, edge)

    return G


def create_two_tier_multi_plane_fat_tree(
    num_gpus=1000,
    planes=4,
    gpus_per_leaf=32
):
    G = nx.Graph()

    leaves = math.ceil(num_gpus / gpus_per_leaf)
    spines = max(4, math.ceil(leaves / 32))

    # Create GPUs
    for gpu_index in range(num_gpus):
        G.add_node(f"GPU_{gpu_index}", type="gpu")

    # Build independent network planes
    for plane in range(planes):

        # Create spine switches
        for spine in range(spines):
            G.add_node(
                f"P{plane}_Spine_{spine}",
                type="switch",
                plane=plane
            )

        # Create leaf switches
        for leaf in range(leaves):

            leaf_name = f"P{plane}_Leaf_{leaf}"

            G.add_node(
                leaf_name,
                type="switch",
                plane=plane
            )

            # Connect leaf to every spine in its plane
            for spine in range(spines):
                G.add_edge(
                    leaf_name,
                    f"P{plane}_Spine_{spine}",
                    type="network"
                )

            # Connect GPUs to their leaf in each plane
            start = leaf * gpus_per_leaf
            end = min(start + gpus_per_leaf, num_gpus)

            for gpu_index in range(start, end):
                G.add_edge(
                    f"GPU_{gpu_index}",
                    leaf_name,
                    type="gpu_link"
                )

    return G
