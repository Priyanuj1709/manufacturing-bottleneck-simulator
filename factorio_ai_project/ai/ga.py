import copy, random
from ..core.sim import run
import csv
import os
import json
from factorio_ai_project.io.viz_summary import summarize_crossover_results

def mutate_edges(edges, nodes, p_add=0.3, p_del=0.3):
    edges = set(tuple(e) for e in edges)
    if random.random() < p_del and edges:
        edges.remove(random.choice(tuple(edges)))
    if random.random() < p_add:
        a, b = random.sample(nodes, 2)
        edges.add((a, b))
    return [list(e) for e in edges]

def one_point_crossover(parent1, parent2):
    if len(parent1) < 2 or len(parent2) < 2:
        return parent1.copy()
    point = random.randint(1, min(len(parent1), len(parent2)) - 1)
    return parent1[:point] + parent2[point:]

def two_point_crossover(parent1, parent2):
    size = min(len(parent1), len(parent2))
    if size < 2:
        return parent1.copy()
    p1, p2 = sorted(random.sample(range(size), 2))
    return parent1[:p1] + parent2[p1:p2] + parent1[p2:]

def uniform_crossover(parent1, parent2):
    if not parent1 or not parent2:
        return parent1.copy()
    return [random.choice([a, b]) for a, b in zip(parent1, parent2)]

def fitness(layout, ticks=300):
    rows, assemblers, *_ = run(layout, ticks=ticks, seed=42)
    avg_wait = sum(r["avg_wait"] for r in rows) / len(rows)
    total_processed = sum(a.total_processed for a in assemblers.values())
    score = avg_wait + (1000.0 / max(1, total_processed))
    return score, rows

def crossover_edges(p1, p2, method):
    if method == "one_point":
        return one_point_crossover(p1, p2)
    elif method == "two_point":
        return two_point_crossover(p1, p2)
    elif method == "uniform":
        return uniform_crossover(p1, p2)
    else:
        raise ValueError(f"Unknown crossover method: {method}")

def optimize(layout, generations=15, pop=12, ticks=300, elite=2, crossover_type="one_point", log_prefix="ga_log", seed=None):
    if seed is not None:
        random.seed(seed)   # seed ONCE per GA run, so results can be repeated
    base = copy.deepcopy(layout)
    nodes = [a["name"] for a in base["assemblers"]]
    population = [copy.deepcopy(base["connections"]) for _ in range(pop)]
    history = []

    for g in range(generations):
        scored = []
        for individual in population:
            base["connections"] = individual
            score, _ = fitness(base, ticks)
            scored.append((score, individual))
        scored.sort(key=lambda x: x[0])
        history.append((g, scored[0][0]))

        elites = [x[1] for x in scored[:elite]]
        children = []
        while len(children) < (pop - elite):
            p1, p2 = random.sample(elites, 2)
            child = crossover_edges(p1, p2, crossover_type)
            child = mutate_edges(child, nodes)
            children.append(child)

        population = elites + children

    # Logging final best score
    log_path = f"{log_prefix}_{crossover_type}.csv"
    with open(log_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["generation", "best_score"])
        writer.writerows(history)
        
    best_layout = copy.deepcopy(layout)
    best_layout["name"] = f"{layout['name']}_ga_best_{crossover_type}"
    best_layout["connections"] = scored[0][1]
    with open(f"ga_best_{crossover_type}.json", "w") as f:
        json.dump(best_layout, f, indent=2)
        
from factorio_ai_project.io.viz_summary import summarize_crossover_results

def run_all_crossovers(layout, generations=15, pop=12, ticks=300, elite=2):
    for method in ["one_point", "two_point", "uniform"]:
        optimize(layout, generations=generations, pop=pop, ticks=ticks, elite=elite, crossover_type=method, log_prefix="ga_log")
    summarize_crossover_results()
