
import networkx as nx

# Assumed capacity of each network link
LINK_CAPACITY_GBPS = 400

def calculate_bisection_bandwidth(G):
    # Divide the network into two approximately equal groups.
    partition_a, partition_b = nx.community.kernighan_lin_bisection(
        G,
        max_iter=10,
        weight=None,
        seed=42
    )

    # Count links crossing between the two groups.
    cut_links = nx.cut_size(G, partition_a, partition_b)

    # Aggregate bandwidth across the cut.
    bandwidth_gbps = cut_links * LINK_CAPACITY_GBPS

    return {
        "cut_links": cut_links,
        "bandwidth_gbps": bandwidth_gbps,
        "bandwidth_tbps": bandwidth_gbps / 1000
    }
