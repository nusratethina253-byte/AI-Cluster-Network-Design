from topologies.fat_tree import (
    create_two_tier_fat_tree,
    create_three_tier_fat_tree
)

from topologies.dragonfly import create_dragonfly
from topologies.jellyfish import create_jellyfish


two_tier = create_two_tier_fat_tree()
three_tier = create_three_tier_fat_tree()
dragonfly = create_dragonfly()
jellyfish = create_jellyfish()


def show_results(name, network):

    print(f"\n{name}")
    print("Nodes:", network.number_of_nodes())
    print("Links:", network.number_of_edges())


show_results("Two-Tier Fat-Tree", two_tier)
show_results("Three-Tier Fat-Tree", three_tier)
show_results("Dragonfly", dragonfly)
show_results("Jellyfish", jellyfish)