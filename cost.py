
SWITCH_PRICE = 15000
OPTICAL_TRANSCEIVER_PRICE = 500
CABLE_PRICE = 100

def calculate_cost(G):
    switches = [
        n for n, d in G.nodes(data=True)
        if d.get("type") == "switch"
    ]

    network_links = []
    gpu_links = []

    for u, v in G.edges():
        u_type = G.nodes[u].get("type")
        v_type = G.nodes[v].get("type")

        if u_type == "switch" and v_type == "switch":
            network_links.append((u, v))

        elif (
            (u_type == "gpu" and v_type == "switch")
            or (u_type == "switch" and v_type == "gpu")
        ):
            gpu_links.append((u, v))

    switch_cost = len(switches) * SWITCH_PRICE

    network_optics = (
        len(network_links) * 2 * OPTICAL_TRANSCEIVER_PRICE
    )

    gpu_optics = (
        len(gpu_links) * OPTICAL_TRANSCEIVER_PRICE
    )

    cable_cost = (
        len(network_links) + len(gpu_links)
    ) * CABLE_PRICE

    return {
        "switches": len(switches),
        "network_links": len(network_links),
        "gpu_links": len(gpu_links),
        "switch_cost": switch_cost,
        "optics_cost": network_optics + gpu_optics,
        "cable_cost": cable_cost,
        "total_cost": switch_cost + network_optics
                      + gpu_optics + cable_cost
    }
