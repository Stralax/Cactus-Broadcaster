"""
Evalvacija algoritma Cactus Broadcaster.
Generira tabele in grafe aproksimacijskih razmerij.

Struktura:
  - Table 1: Aproksimacijska razmerja za različne velikosti grafov
  - Figure 1: Porazdelitev aproksimacijskih razmerij
  - Figure 2: Aproksimacijsko razmerje glede na velikost grafa
"""

import os
import random
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import networkx as nx

from cactus_generator import (
    generate_random_cactus,
    generate_chain_of_rings,
    generate_snowflake,
    generate_unicyclic,
)
from cactus_broadcaster import cactus_broadcaster, optimal_broadcast

os.makedirs("./results", exist_ok=True)


# ─────────────────────────────────────────────
# Pomožne funkcije
# ─────────────────────────────────────────────

def evaluate_graph(G: nx.Graph, s: int = None) -> dict:
    """Evalvira en graf, vrne slovar z rezultati."""
    if s is None:
        s = list(G.nodes())[0]
    n = G.number_of_nodes()
    approx = cactus_broadcaster(G, s)
    opt = optimal_broadcast(G, s)  # vrne None za n > 20
    # ratio >= 1 vedno (aproksimacija ne more biti boljša od optima)
    # Če je approx < opt, je napaka v optimal_broadcast - varnostna meja
    if opt is not None and opt > 0:
        ratio = approx / opt
    else:
        ratio = None
    return {"n": n, "approx": approx, "optimal": opt, "ratio": ratio}


def run_experiments(generator_fn, sizes, runs_per_size=5, label="", **kwargs):
    """
    Požene eksperimente za dano funkcijo generatorja in seznam velikosti.
    Vrne seznam rezultatov.
    """
    results = []
    for n in sizes:
        for run in range(runs_per_size):
            G = generator_fn(n, seed=run * 100 + n, **kwargs)
            res = evaluate_graph(G)
            res["label"] = label
            res["run"] = run
            results.append(res)
            ratio_str = f"{res['ratio']:.3f}" if res["ratio"] else "N/A"
            print(f"  {label:<22} n={n:>4}  run={run}  approx={res['approx']:>4}  opt={str(res['optimal']):>4}  ratio={ratio_str:>6}")
    return results


# ─────────────────────────────────────────────
# Table 1: Povprečna aproksimacijska razmerja
# ─────────────────────────────────────────────

def print_table(all_results: list):
    """Izpiše tabelo povprečnih rezultatov po tipu grafa in velikosti."""
    from collections import defaultdict

    # Grupiramo po (label, n)
    grouped = defaultdict(list)
    for r in all_results:
        grouped[(r["label"], r["n"])].append(r)

    print("\n" + "=" * 75)
    print("TABLE 1: Aproksimacijska razmerja algoritma Cactus Broadcaster")
    print("=" * 75)
    print(f"{'Tip grafa':<22} {'n':>5} {'Avg Approx':>11} "
          f"{'Avg Optimal':>12} {'Avg Ratio':>10} {'Max Ratio':>10}")
    print("-" * 75)

    prev_label = None
    for (label, n), runs in sorted(grouped.items(), key=lambda x: (x[0][0], x[0][1])):
        if label != prev_label and prev_label is not None:
            print()
        prev_label = label

        avg_approx = sum(r["approx"] for r in runs) / len(runs)
        valid = [r for r in runs if r["ratio"] is not None]
        if valid:
            avg_opt   = sum(r["optimal"] for r in valid) / len(valid)
            avg_ratio = sum(r["ratio"]   for r in valid) / len(valid)
            max_ratio = max(r["ratio"]   for r in valid)
            print(f"{label:<22} {n:>5} {avg_approx:>11.2f} "
                  f"{avg_opt:>12.2f} {avg_ratio:>10.3f} {max_ratio:>10.3f}")
        else:
            print(f"{label:<22} {n:>5} {avg_approx:>11.2f} "
                  f"{'N/A':>12} {'N/A':>10} {'N/A':>10}")

    print("=" * 75)


def save_table_csv(all_results: list):
    """Shrani tabelo v CSV."""
    from collections import defaultdict
    grouped = defaultdict(list)
    for r in all_results:
        grouped[(r["label"], r["n"])].append(r)

    with open("./results/table1_results.csv", "w") as f:
        f.write("tip_grafa,n,avg_approx,avg_optimal,avg_ratio,max_ratio\n")
        for (label, n), runs in sorted(grouped.items(), key=lambda x: (x[0][0], x[0][1])):
            avg_approx = sum(r["approx"] for r in runs) / len(runs)
            valid = [r for r in runs if r["ratio"] is not None]
            if valid:
                avg_opt   = sum(r["optimal"] for r in valid) / len(valid)
                avg_ratio = sum(r["ratio"]   for r in valid) / len(valid)
                max_ratio = max(r["ratio"]   for r in valid)
                f.write(f"{label},{n},{avg_approx:.2f},{avg_opt:.2f},"
                        f"{avg_ratio:.3f},{max_ratio:.3f}\n")
            else:
                f.write(f"{label},{n},{avg_approx:.2f},N/A,N/A,N/A\n")

    print("CSV shranjen: ./results/table1_results.csv")


# ─────────────────────────────────────────────
# Figure 1: Porazdelitev aproksimacijskih razmerij
# ─────────────────────────────────────────────

def plot_ratio_distribution(all_results: list):
    """Histogram porazdelitve aproksimacijskih razmerij (samo za n <= 20)."""
    from collections import defaultdict

    by_label = defaultdict(list)
    for r in all_results:
        if r["ratio"] is not None:
            by_label[r["label"]].append(r["ratio"])

    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    axes = axes.flatten()

    labels = sorted(by_label.keys())
    for i, label in enumerate(labels):
        ratios = by_label[label]
        ax = axes[i]
        ax.hist(ratios, bins=10, range=(0.5, 2.1), color="steelblue",
                edgecolor="white", alpha=0.85)
        ax.axvline(x=2.0, color="red", linestyle="--", linewidth=1.5,
                   label="Teoretična meja (2)")
        ax.axvline(x=sum(ratios)/len(ratios), color="orange", linestyle="-",
                   linewidth=1.5, label=f"Povprečje ({sum(ratios)/len(ratios):.2f})")
        ax.set_title(label, fontsize=23)
        ax.set_xlabel("Aproksimacijsko razmerje")
        ax.set_ylabel("Število primerov")
        ax.set_xlim(0.5, 2.2)
        ax.legend(fontsize=22)
        ax.xaxis.set_major_locator(ticker.MultipleLocator(0.25))

    # Skrij prazne subplote
    for j in range(len(labels), len(axes)):
        axes[j].set_visible(False)

    fig.suptitle("Porazdelitev aproksimacijskih razmerij (n ≤ 20)",
                 fontsize=25, fontweight="bold")
    plt.tight_layout()
    plt.savefig("./results/figure1_ratio_distribution.png", dpi=150)
    plt.close()
    print("Slika shranjena: ./results/figure1_ratio_distribution.png")


# ─────────────────────────────────────────────
# Figure 2: Aproksimacijsko razmerje glede na n
# ─────────────────────────────────────────────

def plot_ratio_vs_size(all_results: list):
    """
    Prikaže povprečno aproksimacijsko razmerje glede na velikost grafa
    (samo za primere kjer imamo optimal, n <= 20).
    """
    from collections import defaultdict

    # Grupiramo po (label, n)
    grouped = defaultdict(list)
    for r in all_results:
        if r["ratio"] is not None:
            grouped[(r["label"], r["n"])].append(r["ratio"])

    by_label = defaultdict(lambda: ([], []))
    for (label, n), ratios in sorted(grouped.items()):
        by_label[label][0].append(n)
        by_label[label][1].append(sum(ratios) / len(ratios))

    fig, ax = plt.subplots(figsize=(10, 6))
    markers = ["o", "s", "^", "D"]
    colors  = ["steelblue", "darkorange", "green", "purple"]

    for i, (label, (ns, ratios)) in enumerate(sorted(by_label.items())):
        ax.plot(ns, ratios, marker=markers[i % 4], color=colors[i % 4],
                linewidth=2, markersize=7, label=label)

    ax.axhline(y=2.0, color="red", linestyle="--", linewidth=1.5,
               label="Teoretična meja (2)")
    ax.axhline(y=1.0, color="gray", linestyle=":", linewidth=1.2,
               label="Optimum (1)")
    ax.set_xlabel("Velikost grafa (n)", fontsize=23)
    ax.set_ylabel("Povprečno aproksimacijsko razmerje", fontsize=21)
    ax.set_title("Aproksimacijsko razmerje glede na velikost grafa",
                 fontsize=23, fontweight="bold")
    ax.set_ylim(0.5, 2.3)
    ax.legend(fontsize=15)
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig("./results/figure2_ratio_vs_size.png", dpi=150)
    plt.close()
    print("Slika shranjena: ./results/figure2_ratio_vs_size.png")


# ─────────────────────────────────────────────
# Figure 3: Čas broadcastinga glede na n
# ─────────────────────────────────────────────

def plot_broadcast_time_vs_size(all_results: list):
    """Prikaže povprečni čas broadcastinga (approx) glede na n."""
    from collections import defaultdict

    grouped = defaultdict(list)
    for r in all_results:
        grouped[(r["label"], r["n"])].append(r["approx"])

    by_label = defaultdict(lambda: ([], []))
    for (label, n), times in sorted(grouped.items()):
        by_label[label][0].append(n)
        by_label[label][1].append(sum(times) / len(times))

    fig, ax = plt.subplots(figsize=(10, 6))
    markers = ["o", "s", "^", "D"]
    colors  = ["steelblue", "darkorange", "green", "purple"]

    for i, (label, (ns, times)) in enumerate(sorted(by_label.items())):
        ax.plot(ns, times, marker=markers[i % 4], color=colors[i % 4],
                linewidth=2, markersize=7, label=label)

    ax.set_xlabel("Velikost grafa (n)", fontsize=23)
    ax.set_ylabel("Čas broadcastinga (rounds)", fontsize=23)
    ax.set_title("Čas broadcastinga glede na velikost grafa",
                 fontsize=25, fontweight="bold")
    ax.legend(fontsize=15)
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig("./results/figure3_broadcast_time.png", dpi=150)
    plt.close()
    print("Slika shranjena: ./results/figure3_broadcast_time.png")


# ─────────────────────────────────────────────
# Glavni program
# ─────────────────────────────────────────────

if __name__ == "__main__":

    print("=== Evalvacija algoritma Cactus Broadcaster ===\n")

    # Velikosti za primerjavo z optimalom (n <= 20)
    small_sizes = [5, 8, 10, 12, 15, 18, 20]
    # Večje velikosti (samo aproksimacija)
    large_sizes = [25, 50, 75, 100, 125, 150, 175, 200, 250, 300, 350, 400, 450, 500]
    all_sizes   = small_sizes + large_sizes

    all_results = []

    print(">> Naključni cactus grafi")
    all_results += run_experiments(
        generate_random_cactus, all_sizes,
        runs_per_size=5, label="Naključni cactus"
    )

    print("\n>> Verige obročev")
    # Za verige obročev n kontroliramo prek num_rings
    ring_sizes = [2, 3, 4, 5, 6, 7, 8, 10, 15, 20, 30, 50]

    def gen_chain(n, seed=None, **kwargs):
        return generate_chain_of_rings(n, ring_size=4)

    all_results += run_experiments(
        gen_chain, ring_sizes,
        runs_per_size=1, label="Veriga obročev"
    )

    print("\n>> Snowflake grafi")
    arm_sizes = [2, 3, 4, 5, 6, 7, 8, 10, 15, 20, 30, 50]

    def gen_snowflake(n, seed=None, **kwargs):
        return generate_snowflake(n, arm_length=3)

    all_results += run_experiments(
        gen_snowflake, arm_sizes,
        runs_per_size=1, label="Snowflake"
    )

    print("\n>> Uniciklični grafi")
    all_results += run_experiments(
        generate_unicyclic, all_sizes,
        runs_per_size=5, label="Uniciklični"
    )

    # Tabela
    print_table(all_results)
    save_table_csv(all_results)

    # Slike
    print("\n>> Generiranje slik...")
    plot_ratio_distribution(all_results)
    plot_ratio_vs_size(all_results)
    plot_broadcast_time_vs_size(all_results)

    print("\nEvalvacija končana. Rezultati v mapi ./results/")