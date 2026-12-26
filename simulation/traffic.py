import random


def get_gpu_nodes(G):
    return [
        node for node, data in G.nodes(data=True)
        if data.get("type") == "gpu"
    ]


def generate_all_reduce_flows(G, seed=42):
    gpus = get_gpu_nodes(G)

    rng = random.Random(seed)
    rng.shuffle(gpus)

    flows = []

    # Ring communication
    for i in range(len(gpus)):
        source = gpus[i]
        destination = gpus[(i + 1) % len(gpus)]

        flows.append((source, destination))

    return flows


def generate_all_to_all_flows(G, sample_size=500, seed=42):
    gpus = get_gpu_nodes(G)
    rng = random.Random(seed)

    flows = []

    for _ in range(sample_size):
        source, destination = rng.sample(gpus, 2)
        flows.append((source, destination))

    return flows