"""
Generiranje cactus grafov za testiranje algoritma Cactus Broadcaster.
Cactus graf: vsaka dva preprosta cikla imata skupaj največ eno vozlišče.
Vključuje: naključne cactus grafe, verige obročev, snowflake grafe.
"""

import random
import networkx as nx
import matplotlib.pyplot as plt


def generate_random_cactus(n: int, seed: int = None) -> nx.Graph:
    """
    Generira naključni cactus graf z approx. n vozlišči.
    Gradnja: začnemo z drevesom, nato dodajamo cikle.
    """
    if seed is not None:
        random.seed(seed)

    G = nx.Graph()
    G.add_node(0)

    # Postopoma dodajamo vozlišča in občasno cikle
    node_id = 1
    while node_id < n:
        # Izberemo obstoječe vozlišče kot starša
        parent = random.randint(0, node_id - 1)

        # Z verjetnostjo 0.4 dodamo cikel (2 novi vozlišči), drugače samo eno
        if random.random() < 0.4 and node_id + 1 < n:
            # Dodamo cikel: parent -> node_id -> node_id+1 -> parent
            G.add_edge(parent, node_id)
            G.add_edge(node_id, node_id + 1)
            G.add_edge(node_id + 1, parent)
            node_id += 2
        else:
            G.add_edge(parent, node_id)
            node_id += 1

    return G


def generate_chain_of_rings(num_rings: int, ring_size: int = 4) -> nx.Graph:
    """
    Veriga obročev: cikli, ki so zaporedno povezani z enim skupnim vozliščem.
    Primer iz članka: chain of rings.
    """
    G = nx.Graph()
    node_id = 0

    # Prvo vozlišče je skupno prvemu obroču
    G.add_node(0)
    prev_connector = 0

    for _ in range(num_rings):
        # Ustvarimo cikel velikosti ring_size, priključen na prev_connector
        ring_nodes = [prev_connector]
        for _ in range(ring_size - 1):
            G.add_node(node_id + 1)
            ring_nodes.append(node_id + 1)
            node_id += 1

        # Povežemo cikel
        for i in range(len(ring_nodes)):
            G.add_edge(ring_nodes[i], ring_nodes[(i + 1) % len(ring_nodes)])

        # Zadnje vozlišče cikla je konektor za naslednji cikel
        prev_connector = ring_nodes[-1]

    return G


def generate_snowflake(num_arms: int, arm_length: int = 3) -> nx.Graph:
    """
    Snowflake graf: center + reduced caterpillar komponente.
    Vsaka komponenta tvori cikel s centrom.
    Definicija iz članka (Definition 3).
    """
    G = nx.Graph()
    center = 0
    G.add_node(center)
    node_id = 1

    for _ in range(num_arms):
        # Vsaka roka: pot dolžine arm_length + dve povezavi na center (cikel)
        arm_nodes = []
        for j in range(arm_length):
            G.add_node(node_id)
            arm_nodes.append(node_id)
            node_id += 1

        # Povežemo arm v pot
        for j in range(len(arm_nodes) - 1):
            G.add_edge(arm_nodes[j], arm_nodes[j + 1])

        # Povežemo oba konca roke s centrom (tvori cikel)
        G.add_edge(center, arm_nodes[0])
        G.add_edge(center, arm_nodes[-1])

        # Dodamo še "dangling" vozlišče (z vertex) na sredino roke
        mid = arm_nodes[len(arm_nodes) // 2]
        G.add_node(node_id)
        G.add_edge(mid, node_id)
        node_id += 1

    return G


def generate_unicyclic(n: int, seed: int = None) -> nx.Graph:
    """
    Uniciklični graf: drevo z natanko enim ciklom.
    Poseben primer cactus grafa.
    """
    if seed is not None:
        random.seed(seed)

    # Začnemo z drevesom
    G = nx.random_labeled_tree(n, seed=seed)

    # Dodamo eno naključno povezavo (ki ustvari cikel)
    nodes = list(G.nodes())
    attempts = 0
    while attempts < 100:
        u, v = random.sample(nodes, 2)
        if not G.has_edge(u, v):
            G.add_edge(u, v)
            break
        attempts += 1

    return G


def verify_cactus(G: nx.Graph) -> bool:
    """
    Preveri, ali je graf res cactus:
    vsaka dva preprosta cikla imata skupaj največ eno vozlišče.
    """
    cycles = nx.cycle_basis(G)
    for i in range(len(cycles)):
        for j in range(i + 1, len(cycles)):
            shared = set(cycles[i]) & set(cycles[j])
            if len(shared) > 1:
                return False
    return True


def visualize_graph(G: nx.Graph, title: str = "Cactus graf", source: int = 0):
    """Vizualizacija grafa."""
    import os
    os.makedirs("./graphs", exist_ok=True)
    plt.figure(figsize=(8, 6))
    pos = nx.spring_layout(G, seed=42)
    colors = ["red" if n == source else "lightblue" for n in G.nodes()]
    nx.draw(G, pos, node_color=colors, with_labels=True,
            node_size=500, font_size=10, edge_color="gray")
    plt.title(title)
    plt.tight_layout()
    plt.savefig("./graphs/" + title.replace(" ", "_") + ".png", dpi=150)
    plt.close()
    print("Slika shranjena: ./graphs/" + title.replace(" ", "_") + ".png")


if __name__ == "__main__":
    print("=== Generiranje testnih grafov ===\n")

    sizes = [20, 50, 100, 200, 500]
    for n in sizes:
        G = generate_random_cactus(n, seed=42)
        is_cactus = verify_cactus(G)
        print(f"Naključni cactus  n={n:4d}: vozlišča={G.number_of_nodes():4d}, "
              f"povezave={G.number_of_edges():4d}, cactus={is_cactus}")

    print()
    for r in [3, 5, 10]:
        G = generate_chain_of_rings(r, ring_size=4)
        print(f"Veriga obročev    k={r:2d}: vozlišča={G.number_of_nodes():4d}, "
              f"povezave={G.number_of_edges():4d}, cactus={verify_cactus(G)}")

    print()
    for a in [3, 5, 8]:
        G = generate_snowflake(a, arm_length=3)
        print(f"Snowflake         arms={a:2d}: vozlišča={G.number_of_nodes():4d}, "
              f"povezave={G.number_of_edges():4d}, cactus={verify_cactus(G)}")

    print()
    for n in [10, 20, 50]:
        G = generate_unicyclic(n, seed=42)
        print(f"Uniciklični       n={n:4d}: vozlišča={G.number_of_nodes():4d}, "
              f"povezave={G.number_of_edges():4d}, cactus={verify_cactus(G)}")

    # Vizualizacija manjših primerov
    visualize_graph(generate_random_cactus(20, seed=42), "Nakljucni_cactus_n20")
    visualize_graph(generate_chain_of_rings(4, ring_size=4), "Veriga_obrocov_k4")
    visualize_graph(generate_snowflake(5, arm_length=3), "Snowflake_arms5")