
import json, os
from ..core.schema import validate_layout
from ..core.sim import run
from ..core.rules import summarize
from ..core.graph import bfs_paths, dfs_longest_simple
from ..io.exports import export_summary_csv, export_plots, export_dashboard
from ..io.layouts import built_in_layouts
from ..ai.ga import optimize

def choose_layout():
    use_custom = input("Use custom layout (y/n)? ").strip().lower()
    if use_custom == "y":
        default_name = "custom_layout.json"
        path = input("Path to JSON (or press Enter for custom_layout.json): ").strip()
        if not path:
            # prefer CWD default; if missing, copy package sample to CWD
            cwd_default = os.path.join(os.getcwd(), default_name)
            if not os.path.exists(cwd_default):
                try:
                    import importlib.resources as ilr
                    pkg_path = ilr.files("factorio_ai_project").joinpath(default_name)
                    if pkg_path and pkg_path.is_file():
                        with open(pkg_path, "rb") as src, open(cwd_default, "wb") as dst:
                            dst.write(src.read())
                except Exception:
                    pass
            path = cwd_default
        if not os.path.exists(path):
            print("File not found."); return None, False
        with open(path,"r") as f: layout = json.load(f)
        validate_layout(layout)
        return layout, True
    layouts = built_in_layouts()
    print("Available layouts:", ", ".join(layouts.keys()))
    name = input("Enter layout name: ").strip()
    if name not in layouts:
        print("Invalid layout."); return None, False
    return layouts[name], False

def main():
    layout, is_custom = choose_layout()
    if not layout: return
    try:
        ticks = int(input("Ticks to simulate (e.g., 300): "))
    except:
        print("Invalid ticks."); return

    rows, assemblers, connections, sinks = run(layout, ticks=ticks)
    rows = summarize(rows)
    csv_path = export_summary_csv(layout["name"], rows)
    png_paths = export_plots(layout["name"], assemblers)
    pdf_path = export_dashboard(layout["name"], csv_path)
    print("Saved:", csv_path)
    for p in png_paths: print("Saved:", p)
    print("Saved:", pdf_path)

    # Graph suggestions
    start = layout["sources"][0]["node"]
    bfs = bfs_paths(connections, start)
    dfs = dfs_longest_simple(connections, start)
    with open("paths_log.txt","w") as f:
        f.write(f"BFS paths from {start}:\n{bfs}\n\nDFS longest: {dfs}\n")

    print("Simulation complete. CSV/PNGs/PDF exported.")

    if is_custom:
        run_ga = input("Run GA optimization? (y/n): ").strip().lower()
        if run_ga == "y":
            from factorio_ai_project.ai.ga import run_all_crossovers, optimize
            from factorio_ai_project.io.viz import plot_crossover_comparison
            choice = input("Run all crossover strategies? (y for all / type: one_point, two_point, uniform): ").strip()
            if choice == "y":
                run_all_crossovers(layout, generations=10, pop=10, ticks=ticks)
                plot_crossover_comparison(prefix="ga_log")
            else:
                optimize(layout, generations=10, pop=10, ticks=ticks, crossover_type=choice, log_prefix="ga_log")
                print(f"Crossover {choice} complete. Output saved to ga_log_{choice}.csv")


if __name__ == "__main__":
    main()
