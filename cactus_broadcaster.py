"""
Implementacija algoritma Cactus Broadcaster iz članka:
"On the Complexity of Telephone Broadcasting from Cacti to Bounded Pathwidth Graphs"
Aminian, Kamali, Seyed-Javadi, Sumedha (ICALP 2025)

Algoritem temelji na dveh rekurzivnih metodah:
  - single_br(G, s): 2-broadcasting iz enega izvora s
  - double_br(G, s1, s2): 2-broadcasting iz dveh izvorov s1, s2

Aproksimacijsko razmerje: 2
"""

import networkx as nx
from cactus_generator import (
    generate_random_cactus,
    generate_chain_of_rings,
    generate_snowflake,
    generate_unicyclic,
)


def get_components_after_removing(G: nx.Graph, v: int):
    """
    Vrne seznam (komponenta, sosedi_v_v) po odstranitvi vozlišča v.
    Vsaka komponenta je podgraf G, sosedi_v_v so vozlišča ki so bila
    povezana z v v tej komponenti.
    """
    H = G.copy()
    neighbors_of_v = list(G.neighbors(v))
    H.remove_node(v)

    components = []
    for comp_nodes in nx.connected_components(H):
        subgraph = G.subgraph(comp_nodes | {v}).copy()
        # Sosedi v v tej komponenti
        neighbors_in_comp = [u for u in neighbors_of_v if u in comp_nodes]
        components.append((subgraph, neighbors_in_comp))

    return components


def single_br(G: nx.Graph, s: int, memo: dict = None) -> int:
    """
    Izračuna čas 2-broadcastinga v grafu G iz izvora s.

    Algoritem (Section 3.1 članka):
    1. Odstranimo s -> dobimo komponente
    2. Za vsako komponento rekurzivno izračunamo čas oddajanja
       - ena soseščina -> single_br
       - dve soseščini -> double_br
    3. Razvrstimo čase padajoče, izračunamo max(i + b_i)
    """
    if memo is None:
        memo = {}

    key = ("single", s, frozenset(G.nodes()))
    if key in memo:
        return memo[key]

    if G.number_of_nodes() == 1:
        return 0

    components = get_components_after_removing(G, s)

    # Vsak element: (broadcast_time, je_super_call)
    # Super-call (double) se šteje kot 1 klic za oba -> i+1 skupaj
    broadcast_times = []
    for comp, neighbors in components:
        comp_without_s = comp.copy()
        if s in comp_without_s:
            comp_without_s.remove_node(s)

        if len(neighbors) == 1:
            u = neighbors[0]
            bt = single_br(comp_without_s, u, memo)
            broadcast_times.append(bt)
        elif len(neighbors) == 2:
            u, v = neighbors[0], neighbors[1]
            bt = double_br(comp_without_s, u, v, memo)
            broadcast_times.append(bt)

    # Razvrstimo padajoče: max(i + 1 + b_i) po člankuh (i = 0-based runda)
    # i+1 ker s pošlje v rundi i+1 (runde so 1-indeksirane)
    broadcast_times.sort(reverse=True)
    if not broadcast_times:
        return 0

    result = max(i + 1 + bt for i, bt in enumerate(broadcast_times))
    memo[key] = result
    return result


def double_br(G: nx.Graph, s1: int, s2: int, memo: dict = None) -> int:
    """
    Izračuna čas 2-broadcastinga v grafu G z dvema izvoroma s1 in s2.

    Algoritem (Section 3.1 članka):
    1. Najdemo edinstveno pot P med s1 in s2 v cactus grafu
       (uporabimo BFS drevo, da dobimo pravo pot brez ciklov)
    2. Za vsako povezavo e na P izračunamo:
       max(single_br(G1, s1), single_br(G2, s2))
       kjer G1 = vozlišča bližje s1 (vključno z u), G2 = bližje s2 (vključno z v)
    3. Izberemo e* ki minimizira to vrednost

    Ključno: ko je e del cikla in odstranitev ne razcepi grafa, moramo
    ročno razdeliti vozlišča glede na pot P (ne glede na povezanost H).
    """
    if memo is None:
        memo = {}

    key = ("double", frozenset([s1, s2]), frozenset(G.nodes()))
    if key in memo:
        return memo[key]

    if s1 == s2:
        result = single_br(G, s1, memo)
        memo[key] = result
        return result

    # Poiščemo edinstveno pot v BFS drevesu (brez ciklov)
    # V cactus grafu med s1 in s2 obstaja natanko ena preprosta pot
    try:
        # simple_paths vrne preprosto pot (brez ponavljanja vozlišč)
        path = next(nx.all_simple_paths(G, s1, s2))
    except (nx.NetworkXNoPath, StopIteration):
        result = max(single_br(G, s1, memo), single_br(G, s2, memo))
        memo[key] = result
        return result

    best = float('inf')

    # Preizkusimo vsako povezavo e=(u,v) na poti P
    # path[0]=s1, path[-1]=s2
    # Po odstranitvi e: G1 = del ki vsebuje s1, G2 = del ki vsebuje s2
    # Kadar e leži na ciklu, H ostane povezan - a mi VEMO katera vozlišča
    # sodijo h G1 in katera h G2 glede na položaj na poti P.
    for i in range(len(path) - 1):
        u, v = path[i], path[i + 1]  # u je bližje s1, v je bližje s2

        H = G.copy()
        H.remove_edge(u, v)

        if not nx.is_connected(H):
            # Standardni primer: e je mostišče, graf se razcepi
            comp1 = nx.node_connected_component(H, s1)
            comp2 = nx.node_connected_component(H, s2)
            G1 = H.subgraph(comp1).copy()
            G2 = H.subgraph(comp2).copy()
        else:
            # e leži na ciklu: graf ostane povezan, a pot P določa razdelitev.
            # Vozlišča na poti path[0..i] in vse kar je dosegljivo iz s1
            # brez prečkanja katerekoli povezave na poti path[i+1..] sodijo h G1.
            # Preprosta hevristika: razdelimo glede na BFS razdaljo od s1 vs s2
            # v grafu H (ki nima povezave u-v, torej mora iti vsaka pot čez cikel).
            # Ker je H še vedno povezan, oba vira dosežeta vse - ampak algoritem
            # zahteva razdelitev po poti P:
            #   G1 = vozlišča path[0..i] + vse kar visi nanje izven poti
            #   G2 = vozlišča path[i+1..] + vse kar visi nanje izven poti
            path_set_1 = set(path[:i + 1])   # s1 stran (vključno z u)
            path_set_2 = set(path[i + 1:])   # s2 stran (vključno z v)

            # BFS iz s1 po H, a prepovedimo prečkanje v → u (smer nazaj na pot)
            # Enostavneje: dodelimo vsako vozlišče tisti strani poti, ki ji
            # je bližje v H (razdalja v H, ki nima u-v).
            dist1 = nx.single_source_shortest_path_length(H, s1)
            dist2 = nx.single_source_shortest_path_length(H, s2)

            comp1 = {n for n in G.nodes() if dist1.get(n, float('inf')) <= dist2.get(n, float('inf'))}
            comp2 = set(G.nodes()) - comp1

            # Zagotovimo da s1 in s2 sta v pravih komponentah
            comp1.add(s1)
            comp2.add(s2)
            comp1.discard(s2)
            comp2.discard(s1)

            # Dodamo vse povezave ki so znotraj vsake komponente
            G1 = G.subgraph(comp1).copy()
            G2 = G.subgraph(comp2).copy()

        t1 = single_br(G1, s1, memo)
        t2 = single_br(G2, s2, memo)
        val = max(t1, t2)

        if val < best:
            best = val

    memo[key] = best
    return best


def cactus_broadcaster(G: nx.Graph, s: int) -> int:
    """
    Glavni vmesnik algoritma Cactus Broadcaster.
    Vrne aproksimacijo časa broadcastinga iz izvora s v grafu G.
    Aproksimacijsko razmerje: 2 (Theorem 6).

    single_br vrača čas 2-broadcastinga m.
    Regular broadcasting se simulira z 2 regularnimi klici na super-call,
    kar da največ 2m rund -> zato množimo z 2.
    """
    memo = {}
    return 2 * single_br(G, s, memo)


def optimal_broadcast(G: nx.Graph, s: int) -> int | None:
    """
    Izračuna optimalni čas broadcastinga z BFS po prostoru stanj.
    Vrne None za grafe z n > 20 (preveč računsko zahtevno).
    """
    from collections import deque
    from itertools import product

    n = G.number_of_nodes()
    nodes = list(G.nodes())

    if n == 1:
        return 0

    # Za večje grafe ne računamo optima (eksponentna kompleksnost)
    if n > 20:
        return None

    initial = frozenset([s])
    queue = deque([(initial, 0)])
    visited = {initial}

    while queue:
        informed, t = queue.popleft()

        if len(informed) == n:
            return t

        uninformed = set(nodes) - informed
        if not uninformed:
            return t

        # Za vsako informirano vozlišče: seznam možnih klicev (None = ne kliče)
        possible_calls = {}
        for v in informed:
            calls = [u for u in G.neighbors(v) if u in uninformed]
            possible_calls[v] = [None] + calls

        callers = list(possible_calls.keys())
        options  = [possible_calls[v] for v in callers]

        next_states = set()
        for combo in product(*options):
            new_informed = set(informed)
            used_targets = set()
            for caller, target in zip(callers, combo):
                if target is not None and target not in used_targets:
                    new_informed.add(target)
                    used_targets.add(target)
            next_states.add(frozenset(new_informed))

        for state in next_states:
            if state not in visited:
                visited.add(state)
                queue.append((state, t + 1))

    return None


def _greedy_optimal(G: nx.Graph, s: int) -> int:
    """
    Pohlepna aproksimacija za večje grafe - BFS vrstni red.
    """
    informed = {s}
    t = 0
    n = G.number_of_nodes()

    while len(informed) < n:
        new_informed = set()
        for v in list(informed):
            for u in G.neighbors(v):
                if u not in informed and u not in new_informed:
                    new_informed.add(u)
                    break
        if not new_informed:
            break
        informed |= new_informed
        t += 1

    return t


if __name__ == "__main__":
    print("=== Testiranje algoritma Cactus Broadcaster ===\n")

    # Test 1: Majhni grafi - primerjava z optimalom
    print("--- Primerjava z optimalom (n <= 20) ---")
    print(f"{'Tip grafa':<25} {'n':>4} {'Approx':>8} {'Optimal':>8} {'Razmerje':>10}")
    print("-" * 60)

    test_cases = [
        ("Naključni cactus", generate_random_cactus(10, seed=1)),
        ("Naključni cactus", generate_random_cactus(15, seed=2)),
        ("Naključni cactus", generate_random_cactus(20, seed=3)),
        ("Veriga obročev",   generate_chain_of_rings(3, ring_size=3)),
        ("Veriga obročev",   generate_chain_of_rings(4, ring_size=3)),
        ("Snowflake",        generate_snowflake(3, arm_length=2)),
        ("Snowflake",        generate_snowflake(4, arm_length=2)),
        ("Uniciklični",      generate_unicyclic(10, seed=1)),
        ("Uniciklični",      generate_unicyclic(15, seed=2)),
    ]

    for name, G in test_cases:
        s = list(G.nodes())[0]
        approx = cactus_broadcaster(G, s)
        opt = optimal_broadcast(G, s)
        ratio = approx / opt if opt > 0 else 1.0
        print(f"{name:<25} {G.number_of_nodes():>4} {approx:>8} {opt:>8} {ratio:>10.3f}")

    # Test 2: Večji grafi - samo aproksimacija
    print("\n--- Večji grafi (samo aproksimacija) ---")
    print(f"{'Tip grafa':<25} {'n':>5} {'Approx':>8}")
    print("-" * 42)

    large_cases = [
        ("Naključni cactus", generate_random_cactus(50,  seed=42)),
        ("Naključni cactus", generate_random_cactus(100, seed=42)),
        ("Veriga obročev",   generate_chain_of_rings(10, ring_size=4)),
        ("Veriga obročev",   generate_chain_of_rings(20, ring_size=4)),
        ("Snowflake",        generate_snowflake(10, arm_length=4)),
        ("Snowflake",        generate_snowflake(20, arm_length=4)),
    ]

    for name, G in large_cases:
        s = list(G.nodes())[0]
        approx = cactus_broadcaster(G, s)
        print(f"{name:<25} {G.number_of_nodes():>5} {approx:>8}")