# Cactus Broadcaster — Eksperimentalna evalvacija

Implementacija in eksperimentalna evalvacija algoritma **Cactus Broadcaster**
iz članka:

> Aida Aminian, Shahin Kamali, Seyed-Mohammad Seyed-Javadi, Sumedha.
> *On the Complexity of Telephone Broadcasting from Cacti to Bounded Pathwidth Graphs.*
> ICALP 2025. DOI: [10.4230/LIPIcs.ICALP.2025.10](https://doi.org/10.4230/LIPIcs.ICALP.2025.10)

---

## Opis

Problem **Telephone Broadcasting** sprašuje: koliko rund potrebujemo, da
izvorno vozlišče $s$ obvesti vsa ostala vozlišča v grafu, če lahko vsako
informirano vozlišče v eni rundi pokliče natanko enega neinformiranega soseda?

Algoritem Cactus Broadcaster je 2-aproksimacijski algoritem za cactus grafe
(grafe, v katerih vsaka dva preprosta cikla delita največ eno vozlišče).
Temelji na rekurzivnih metodah `single_br` in `double_br` ter modelu
2-oddajanja (*2-broadcasting*).

---

## Struktura repozitorija

```
.
├── cactus_broadcaster.py   # Implementacija algoritma (single_br, double_br)
├── cactus_generator.py     # Generiranje testnih grafov
├── evaluation.py           # Evalvacija: tabele in grafi aproksimacijskih razmerij
└── results/
    ├── table1_results.csv          # Numerični rezultati
    ├── figure1_ratio_distribution.png
    ├── figure2_ratio_vs_size.png
    └── figure3_broadcast_time.png
```

---

## Zahteve

```
Python >= 3.10
networkx
matplotlib
```

Namestitev:

```bash
pip install networkx matplotlib
```

---

## Uporaba

### Generiranje grafov

```bash
python3 cactus_generator.py
```

Generira in vizualizira primere naključnih cactus grafov, verig obročev in
snowflake grafov. Slike se shranijo v mapo `./graphs/`.

### Zagon evalvacije

```bash
python3 evaluation.py
```

Požene celotno evalvacijo na štirih razredih grafov in shrani rezultate
v mapo `./results/`:
- `table1_results.csv` — povprečna in maksimalna aproksimacijska razmerja
- `figure1_ratio_distribution.png` — histogram razmerij za $n \leq 20$
- `figure2_ratio_vs_size.png` — razmerje v odvisnosti od velikosti grafa
- `figure3_broadcast_time.png` — čas oddajanja v odvisnosti od velikosti

### Direktna uporaba algoritma

```python
import networkx as nx
from cactus_broadcaster import cactus_broadcaster, optimal_broadcast
from cactus_generator import generate_random_cactus

G = generate_random_cactus(n=20, seed=42)
s = list(G.nodes())[0]

approx = cactus_broadcaster(G, s)   # aproksimacija
opt    = optimal_broadcast(G, s)    # optimum (samo za n <= 20)

print(f"Aproksimacija: {approx}")
print(f"Optimum:       {opt}")
print(f"Razmerje:      {approx/opt:.3f}")
```

---

## Testni razredi grafov

| Razred | Opis | Optimum znan v pol. času? |
|---|---|---|
| Naključni cactus | Naključno generirani cactus grafi | Ne (splošni cactus) |
| Veriga obročev | Cikli, zaporedno povezani z enim vozliščem | Da \[1\] |
| Snowflake | Center + reducirane gosenice; pathwidth ≤ 2 | Ne (NP-težko \[2\]) |
| Uniciklični | Drevo z natanko enim ciklom | Da \[3\] |

---

## Rezultati

Evalvacija potrjuje teoretično zgornjo mejo aproksimacijskega razmerja $2$
iz Izreka 6 v \[2\] — razmerje nikoli ne preseže $2{,}0$ v nobeni testni instanci.

Pri naključnih cactus grafih in unicikličnih grafih je povprečno razmerje
med $1{,}73$ in $1{,}93$, kar kaže, da algoritem v praksi deluje bolje od
zagotovljene meje. Pri verigah obročev in snowflake grafih je razmerje
konsistentno točno $2{,}0$, kar se ujema s primerom tesnosti iz članka.

![Porazdelitev razmerij](results/figure1_ratio_distribution.png)

---

## Napomba o implementaciji `double_br`

Standardna implementacija `double_br` ne obravnava pravilno primere, ko
odstranitev povezave $e$ na poti $P$ ne razcepi grafa (ker $e$ leži na ciklu).
V tem repozitoriju smo implementirali popravek: vozlišča razdelimo glede na
BFS-razdaljo do $s_1$ oziroma $s_2$ v grafu $H = G \setminus \{e\}$, kar
zagotavlja pravilno razdelitev tudi v prisotnosti ciklov. Posledično
`double_br` vrača manjše (boljše) vrednosti v ~20 % primerov.

---

## Reference

\[1\] H. A. Harutyunyan, N. Hovhannisyan, E. Maraachlian. *Broadcasting in Chains of Rings.* ICUFN 2023.

\[2\] A. Aminian, S. Kamali, S.-M. Seyed-Javadi, Sumedha. *On the Complexity of Telephone Broadcasting from Cacti to Bounded Pathwidth Graphs.* ICALP 2025.

\[3\] H. Harutyunyan, E. Maraachlian. *Linear Algorithm for Broadcasting in Unicyclic Graphs.* COCOON 2007.
