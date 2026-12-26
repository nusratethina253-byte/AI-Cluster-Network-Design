import networkx as nx


def create_jellyfish(
    num_switches=8,
    degree=3,
    gpus_per_switch=2,
    seed=42
):

    if degree >= num_switches:
        raise ValueError("Degree must be smaller than number of switches")

    if (num_switches * degree) % 2 != 0:
        raise ValueError("Number of switches × degree must be even")

    # Generate a connected random regular switch network
    for attempt in range(100):

        switch_network = nx.random_regular_graph(
            degree,
            num_switches,
            seed=seed + attempt
        )

        if nx.is_connected(switch_network):
            break
    else:
        raise RuntimeError("Could not generate a connected Jellyfish network")

    G = nx.Graph()

    # Add switches
    for i in range(num_switches):
        G.add_node(f"Switch_{i}", type="switch")

    # Connect switches
    for u, v in switch_network.edges():
        G.add_edge(
            f"Switch_{u}",
            f"Switch_{v}",
            type="network"
        )

    # Connect GPUs to switches
    for i in range(num_switches):

        for j in range(gpus_per_switch):

            gpu = f"GPU_{i}_{j}"

            G.add_node(gpu, type="gpu")
            G.add_edge(gpu, f"Switch_{i}", type="gpu_link")

    return G