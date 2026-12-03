import csv
import os
import matplotlib.pyplot as plt
import pandas as pd

def summarize_crossover_results(prefix='ga_log', output_file='ga_summary.csv'):
    methods = ['one_point', 'two_point', 'uniform']
    results = []

    plt.figure()
    colors = {'one_point': 'red', 'two_point': 'green', 'uniform': 'blue'}

    for method in methods:
        path = f"{prefix}_{method}.csv"
        if os.path.exists(path):
            # Write to summary CSV
            with open(path) as f:
                reader = list(csv.DictReader(f))
                if reader:
                    last_gen = reader[-1]
                    results.append({
                        'Crossover': method.replace('_', ' ').title(),
                        'Final Generation': last_gen['generation'],
                        'Best Score': last_gen['best_score']
                    })

            # Plot logic
            df = pd.read_csv(path)
            plt.plot(df['generation'], df['best_score'],
                     label=method.replace('_', ' ').title(),
                     color=colors[method])

    if results:
        with open(output_file, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=['Crossover', 'Final Generation', 'Best Score'])
            writer.writeheader()
            writer.writerows(results)
        print(f"✅ Summary written to {output_file}")
    else:
        print("⚠️ No crossover results found.")

    # Save and show plot
    if results:
        plt.title("GA Crossover Strategy Comparison")
        plt.xlabel("Generation")
        plt.ylabel("Best Score (Lower is better)")
        plt.legend()
        plt.grid(True)
        plt.savefig("ga_log_comparison.png")
        plt.show()
