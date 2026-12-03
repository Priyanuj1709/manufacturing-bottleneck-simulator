# Manufacturing Bottleneck Simulator

MSc Artificial Intelligence dissertation, University of York (2025): *Finding Bottlenecks in Factorio Designs*.

A Python tool that simulates a factory production line, finds the bottlenecks, and uses a
**genetic algorithm** to search for better layouts. Inspired by the game Factorio.

![Utilisation per machine over time](docs/utilisation.png)

## What it does

- **Simulates a production line** tick by tick from a JSON layout: machines ("assemblers") with
  processing times and power needs, the connections between them, input sources and output sinks.
  When demand exceeds power capacity, machines slow down.
- **Measures every machine:** utilisation, average wait time, items processed, and how often it
  was starved (no input) or blocked (nowhere to send output).
- **Classifies each machine** and suggests a fix:
  - **Overloaded** (utilisation ≥ 95%): add a parallel machine or increase speed
  - **Underutilised** (utilisation ≤ 40%): redistribute work towards it
  - **High wait** (average wait > 5 ticks): improve upstream speed or splitting
  - otherwise **Healthy**
- **Optimises the layout with a genetic algorithm**, which evolves the connections between
  machines using one-point, two-point or uniform crossover, add/remove-edge mutation, and elitism.
  Fitness = average wait time + 1000 / total items processed (lower is better).
- **Analyses production paths** with BFS (all paths from the source) and DFS (longest simple path).
- **Exports results:** a summary CSV, line charts (queue length, utilisation, throughput) and a
  PDF dashboard. GA runs also log each crossover method and plot them side by side.
- **Layout builder GUI** (Tkinter) to create and save custom layouts without editing JSON.

## Run it

Requires Python 3.10+.

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
python -m factorio_ai_project.cli.main
```

Choose a built-in layout (`simple`, `balanced`, `bottlenecked`) or the custom layout, then the
number of ticks (e.g. 300). Results are saved to `outputs/`. With the custom layout you can also
run the GA, for one crossover method or all three.

Layout builder: `python -m factorio_ai_project.ui.layout_builder`

## Project structure

```
factorio_ai_project/
  core/   simulation engine, metrics, bottleneck rules, BFS/DFS, layout validation
  ai/     genetic algorithm
  io/     built-in layouts, CSV/chart/PDF exports, GA comparison plots
  cli/    command-line entry point
  ui/     Tkinter layout builder
custom_layout.json   example 9-machine layout
```

## Limitations

- Items moving between machines are modelled as rates, not tracked individually.
- GA settings (generations, population size) are set in the code rather than as options.
- The fitness function can reward removing connections, so evolved layouts should be checked
  for whether they still make sense as a production line.

![Queue length per machine over time](docs/queue-length.png)