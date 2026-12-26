import matplotlib.pyplot as plt
import networkx as nx

from topologies.fat_tree import (
    create_two_tier_fat_tree,
    create_three_tier_fat_tree
)

from topologies.dragonfly import create_dragonfly
from topologies.jellyfish import create_jellyfish


networks = {
    "Two-Tier Fat-Tree": create_two_tier_fat_tree(),
    "Three-Tier Fat-Tree": create_three_tier_fat_tree(),
    "Dragonfly": create_dragonfly(),
    "Jellyfish": create_jellyfish()
}


for name, G in networks.items():

    plt.figure(figsize=(12, 8))

    # Separate GPUs and switches
    gpu_nodes = [
        node for node, data in G.nodes(data=True)
        if data.get("type") == "gpu"
    ]

    switch_nodes = [
        node for node, data in G.nodes(data=True)
        if data.get("type") == "switch"
    ]

    # Generate node positions
    pos = nx.spring_layout(G, seed=42)

    # Draw switches
    nx.draw_networkx_nodes(
        G, pos,
        nodelist=switch_nodes,
        node_color="skyblue",
        node_size=700,
        label="Switches"
    )

    # Draw GPUs
    nx.draw_networkx_nodes(
        G, pos,
        nodelist=gpu_nodes,
        node_color="orange",
        node_size=250,
        label="GPUs"
    )

    # Draw connections
    nx.draw_networkx_edges(
        G, pos,
        width=1.2
    )

    nx.draw_networkx_labels(
        G, pos,
        font_size=7
    )

    plt.title(name)
    plt.legend()
    plt.axis("off")

    # Save diagram
    filename = name.lower().replace(" ", "_").replace("-", "")
    plt.savefig(f"results/{filename}.png", dpi=300)

    plt.show()

    plt.close()

    print(f"Saved: {filename}.png")