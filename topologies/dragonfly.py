import networkx as nx


def create_dragonfly(
    groups=4,
    routers_per_group=2,
    gpus_per_router=2
):
    G = nx.Graph()

    # Create routers and GPUs
    for group in range(groups):
        for router in range(routers_per_group):
            router_name = f"Router_{group}_{router}"

            G.add_node(
                router_name,
                type="switch",
                group=group
            )

            for gpu_index in range(gpus_per_router):
                gpu = f"GPU_{group}_{router}_{gpu_index}"

                G.add_node(gpu, type="gpu")
                G.add_edge(gpu, router_name, type="gpu_link")

        # Connect routers within each group
        for r1 in range(routers_per_group):
            for r2 in range(r1 + 1, routers_per_group):
                G.add_edge(
                    f"Router_{group}_{r1}",
                    f"Router_{group}_{r2}",
                    type="local"
                )

    # Create a scalable inter-group network
    if groups > 1:
        if groups <= 9:
            group_network = nx.complete_graph(groups)
        else:
            group_network = nx.random_regular_graph(
                8, groups, seed=42
            )

        router_counter = [0] * groups

        for g1, g2 in group_network.edges():
            r1 = router_counter[g1] % routers_per_group
            r2 = router_counter[g2] % routers_per_group

            G.add_edge(
                f"Router_{g1}_{r1}",
                f"Router_{g2}_{r2}",
                type="global"
            )

            router_counter[g1] += 1
            router_counter[g2] += 1

    return G