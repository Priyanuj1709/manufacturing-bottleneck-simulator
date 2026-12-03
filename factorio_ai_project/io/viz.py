
import matplotlib.pyplot as plt
import csv
import os

def plot_crossover_comparison(prefix='ga_log'):
    methods = ['one_point', 'two_point', 'uniform']
    colors = ['red', 'green', 'blue']
    plt.figure(figsize=(10,6))

    summary = []

    for method, color in zip(methods, colors):
        path = f"{prefix}_{method}.csv"
        if os.path.exists(path):
            generations, scores = [], []
            with open(path) as f:
                reader = csv.DictReader(f)
                for row in reader:
                    generations.append(int(row['generation']))
                    scores.append(float(row['best_score']))
            if generations and scores:
                plt.plot(generations, scores, label=method.replace('_', ' ').title(), color=color)
                summary.append((method, scores[-1]))  # last generation's best score

    plt.xlabel('Generation')
    plt.ylabel('Best Score (lower is better)')
    plt.title('GA Crossover Strategy Comparison')
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(f"{prefix}_comparison.png")
    plt.show()

    # Write summary file
    with open(f"{prefix}_summary.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Crossover Method", "Final Best Score"])
        writer.writerows(summary)
