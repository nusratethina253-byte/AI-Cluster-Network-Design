
import networkx as nx
import random


def get_candidate_paths(G, source, destination, max_paths=5):
    try:
        paths = nx.all_shortest_paths(
            G, source, destination
        )

        candidates = []

        for path in paths:
            candidates.append(path)

            if len(candidates) >= max_paths:
                break

        return candidates

    except nx.NetworkXNoPath:
        return []


def ecmp_route(G, source, destination):
    paths = get_candidate_paths(G, source, destination)

    if not paths:
        return None

    return random.choice(paths)


def packet_spraying_routes(
    G, source, destination, packets=10
):
    paths = get_candidate_paths(G, source, destination)

    if not paths:
        return []

    return [
        random.choice(paths)
        for _ in range(packets)
    ]


def adaptive_route(
    G, source, destination, link_loads=None
):
    if link_loads is None:
        link_loads = {}

    paths = get_candidate_paths(G, source, destination)

    if not paths:
        return None

    def path_cost(path):
        load = 0

        for i in range(len(path) - 1):
            edge = tuple(sorted((path[i], path[i + 1])))
            load += link_loads.get(edge, 0)

        return load

    return min(paths, key=path_cost)
