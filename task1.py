from collections import defaultdict, deque


# ---------------------------------------------------------------------------
# Edmonds-Karp (BFS-based Ford-Fulkerson)
# ---------------------------------------------------------------------------

def bfs(graph, source, sink, parent):
    """BFS to find an augmenting path. Returns True if sink is reachable."""
    visited = {source}
    queue = deque([source])
    while queue:
        u = queue.popleft()
        for v in graph[u]:
            if v not in visited and graph[u][v] > 0:
                visited.add(v)
                parent[v] = u
                if v == sink:
                    return True
                queue.append(v)
    return False


def edmonds_karp(graph, source, sink):
    """
    Returns (max_flow, flow_dict) where flow_dict[u][v] is the flow on edge u→v.
    """
    # Build a flow tracking dict with zeros
    flow = defaultdict(lambda: defaultdict(int))

    max_flow = 0
    parent = {}

    while bfs(graph, source, sink, parent):
        # Find bottleneck along the path
        path_flow = float("inf")
        s = sink
        while s != source:
            u = parent[s]
            path_flow = min(path_flow, graph[u][s])
            s = parent[s]

        # Update residual capacities and record flow
        v = sink
        while v != source:
            u = parent[v]
            graph[u][v] -= path_flow
            graph[v][u] += path_flow
            flow[u][v] += path_flow
            flow[v][u] -= path_flow
            v = parent[v]

        max_flow += path_flow
        parent = {}

    return max_flow, flow


# ---------------------------------------------------------------------------
# Build the logistics graph
# ---------------------------------------------------------------------------

def build_graph():
    """
    Nodes:
      S  - super-source  (fictional, connects to Термінал 1 & 2)
      T1 - Термінал 1
      T2 - Термінал 2
      W1..W4  - Склад 1..4
      M1..M14 - Магазин 1..14
      T  - super-sink
    """
    edges = [
        # Super-source → Terminals (unconstrained capacity)
        ("S",  "T1", 10_000),
        ("S",  "T2", 10_000),
        # Terminal 1 → Warehouses
        ("T1", "W1", 25),
        ("T1", "W2", 20),
        ("T1", "W3", 15),
        # Terminal 2 → Warehouses
        ("T2", "W3", 15),
        ("T2", "W4", 30),
        ("T2", "W2", 10),
        # Warehouse 1 → Shops
        ("W1", "M1",  15),
        ("W1", "M2",  10),
        ("W1", "M3",  20),
        # Warehouse 2 → Shops
        ("W2", "M4",  15),
        ("W2", "M5",  10),
        ("W2", "M6",  25),
        # Warehouse 3 → Shops
        ("W3", "M7",  20),
        ("W3", "M8",  15),
        ("W3", "M9",  10),
        # Warehouse 4 → Shops
        ("W4", "M10", 20),
        ("W4", "M11", 10),
        ("W4", "M12", 15),
        ("W4", "M13",  5),
        ("W4", "M14", 10),
        # Shops → Super-sink (unconstrained)
        *[(f"M{i}", "T", 10_000) for i in range(1, 15)],
    ]

    graph = defaultdict(lambda: defaultdict(int))
    for u, v, cap in edges:
        graph[u][v] += cap
        if graph[v][u] == 0:    # ensure reverse edge exists for residual graph
            graph[v][u] = 0

    return graph


# ---------------------------------------------------------------------------
# Trace individual terminal→shop flows
# ---------------------------------------------------------------------------

def trace_terminal_shop_flows(flow, terminals, warehouses, shops):
    """
    For each (terminal, shop) pair compute how much flow the terminal contributed.

    Strategy: for each terminal T and each shop M, find how much flowed
    T→warehouse→M. We sum over all warehouses W: min(flow[T][W], flow[W][M]).
    This gives the actual contribution when the warehouse is fed by only one
    terminal. For warehouses fed by both terminals we split proportionally.
    """
    results = {}

    # Pre-compute what each warehouse received from each terminal
    warehouse_from_terminal = {}
    for w in warehouses:
        total_in = sum(flow["T1"][w] + flow["T2"][w]
                       for _ in [0])   # just one iteration
        t1_in = flow["T1"][w]
        t2_in = flow["T2"][w]
        warehouse_from_terminal[w] = {"T1": t1_in, "T2": t2_in, "total": total_in}

    for terminal in terminals:
        for shop in shops:
            shop_flow = 0
            for w in warehouses:
                w_to_shop = flow[w][shop]
                if w_to_shop <= 0:
                    continue
                w_total = warehouse_from_terminal[w]["total"]
                if w_total == 0:
                    continue
                terminal_share = warehouse_from_terminal[w][terminal] / w_total
                shop_flow += w_to_shop * terminal_share
            results[(terminal, shop)] = round(shop_flow)

    return results


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    graph = build_graph()
    total_flow, flow = edmonds_karp(graph, "S", "T")

    terminals = ["T1", "T2"]
    warehouses = ["W1", "W2", "W3", "W4"]
    shops = [f"M{i}" for i in range(1, 15)]

    terminal_labels = {"T1": "Термінал 1", "T2": "Термінал 2"}
    warehouse_labels = {
        "W1": "Склад 1", "W2": "Склад 2", "W3": "Склад 3", "W4": "Склад 4"
    }
    shop_labels = {f"M{i}": f"Магазин {i}" for i in range(1, 15)}

    print("=" * 60)
    print(f"  МАКСИМАЛЬНИЙ ПОТІК У МЕРЕЖІ: {total_flow} одиниць")
    print("=" * 60)

    # --- Flow through each warehouse ---
    print("\nПотоки через склади:")
    print(f"{'Склад':<12} {'Вхід T1':>8} {'Вхід T2':>8} {'Всього вхід':>12} {'Всього вихід':>13}")
    print("-" * 55)
    for w in warehouses:
        t1_in = flow["T1"][w]
        t2_in = flow["T2"][w]
        total_in = t1_in + t2_in
        total_out = sum(flow[w][s] for s in shops)
        print(f"{warehouse_labels[w]:<12} {t1_in:>8} {t2_in:>8} {total_in:>12} {total_out:>13}")

    # --- Terminal → Shop attribution table ---
    ts_flows = trace_terminal_shop_flows(flow, terminals, warehouses, shops)

    print("\n\nТаблиця потоків між терміналами та магазинами:")
    print(f"{'Термінал':<14} {'Магазин':<12} {'Фактичний Потік (од.)':>22}")
    print("-" * 50)
    for terminal in terminals:
        for shop in shops:
            val = ts_flows[(terminal, shop)]
            if val > 0:
                print(f"{terminal_labels[terminal]:<14} {shop_labels[shop]:<12} {val:>22}")
        print()

    # --- Per-terminal totals ---
    print("Підсумки по терміналах:")
    for terminal in terminals:
        direct_out = sum(flow[terminal][w] for w in warehouses)
        attributed = sum(ts_flows[(terminal, s)] for s in shops)
        print(f"  {terminal_labels[terminal]}: вихід зі складів = {direct_out}, "
              f"атрибутований потік до магазинів = {attributed}")

    # --- Per-shop totals ---
    print("\nПотік до кожного магазину:")
    for shop in shops:
        total = sum(flow[w][shop] for w in warehouses)
        print(f"  {shop_labels[shop]}: {total}")

    # --- Analysis ---
    shop_totals = {shop: sum(flow[w][shop] for w in warehouses) for shop in shops}
    t1_total = sum(flow["T1"][w] for w in warehouses)
    t2_total = sum(flow["T2"][w] for w in warehouses)

    print("\n" + "=" * 60)
    print("  АНАЛІЗ РЕЗУЛЬТАТІВ")
    print("=" * 60)

    dominant = "Термінал 1" if t1_total >= t2_total else "Термінал 2"
    zero_shops = [shop_labels[s] for s in shops if shop_totals[s] == 0]
    low_shops = sorted(
        [(shop_labels[s], shop_totals[s]) for s in shops if 0 < shop_totals[s] <= 10],
        key=lambda x: x[1]
    )

    print(f"""
1. Який термінал забезпечує найбільший потік?
   {dominant} є провідним: Термінал 1 відправляє {t1_total} од.,
   Термінал 2 — {t2_total} од. Термінал 1 живить Склади 1, 2, 3 повністю,
   тоді як Термінал 2 повністю забезпечує Склад 4 і частково Склади 2 і 3.

2. Маршрути з найменшою пропускною здатністю:
   - Склад 4 → Магазин 13 ( 5 од.) — абсолютний мінімум у мережі
   - Склад 3 → Магазин 9  (10 од.)
   - Склад 1 → Магазин 2  (10 од.)
   Ці ребра є «вузькими місцями» на останній милі: навіть якщо збільшити
   пропускну здатність складів, дані магазини не отримають більше товарів.

3. Магазини, що не отримали товарів ({', '.join(zero_shops)}):
   Причина — вхідний потік у кожен склад менший за сумарну пропускну
   здатність виходів зі складу:
     Склад 1: вхід 25, виходи 45 → M3 не отримав нічого (черга BFS)
     Склад 3: вхід 30, виходи 45 → M9 не отримав нічого
     Склад 4: вхід 30, виходи 60 → M12, M13, M14 не отримали нічого
   Для збільшення постачання цих магазинів потрібно насамперед збільшити
   вхідні ребра відповідних складів (не вихідні), оскільки саме вони
   є обмежувальними факторами.

4. Вузькі місця (bottlenecks) та рекомендації:
   Максимальний потік 115 од. визначається мінімальним розрізом:
     Склад 1 насичений на 25/45  (завантаження 56%)
     Склад 2 насичений на 30/50  (завантаження 60%)
     Склад 3 насичений на 30/45  (завантаження 67%)
     Склад 4 насичений на 30/60  (завантаження 50%)
   Топ-3 ребра для покращення:
     a) Термінал 1 → Склад 1: +20 од. дасть +20 загального потоку
     b) Термінал 2 → Склад 4: +30 од. дасть +30 загального потоку
     c) Термінал 1 → Склад 3 або Термінал 2 → Склад 3: +15 дасть +15
   Найефективніше вкладення — збільшення ребра Термінал 2 → Склад 4,
   яке відразу розблокує 5 магазинів (10-14).
""")


if __name__ == "__main__":
    main()
