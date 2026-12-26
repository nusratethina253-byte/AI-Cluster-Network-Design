
from scaling import builders

LEAF_PORT_LIMIT = 64
SPINE_PORT_LIMIT = 256
OTHER_SWITCH_PORT_LIMIT = 64

gpu_counts = [1000, 2000, 4000, 8000]

for count in gpu_counts:

    print(f"\n========== {count} GPUs ==========")

    for name, builder in builders.items():

        G = builder(count)

        switches = [
            node for node, data in G.nodes(data=True)
            if data.get("type") == "switch"
        ]

        failures = []

        for switch in switches:

            degree = G.degree(switch)

            if "_Leaf_" in switch or "_Edge_" in switch:
                limit = LEAF_PORT_LIMIT

            elif "_Spine_" in switch or "_Core_" in switch:
                limit = SPINE_PORT_LIMIT

            else:
                limit = OTHER_SWITCH_PORT_LIMIT

            if degree > limit:
                failures.append((switch, degree, limit))

        print(f"\n{name}")
        print("Switches:", len(switches))

        if failures:
            print("STATUS: FAILED")
            print("Overloaded switches:", len(failures))
            print("Examples:", failures[:5])
        else:
            print("STATUS: PASSED")
