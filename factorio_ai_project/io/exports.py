import csv, os, glob, time
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import pandas as pd

def _outputs_dir():
    out = os.path.join(os.getcwd(), "outputs")
    os.makedirs(out, exist_ok=True)
    return out

def export_summary_csv(layout_name, rows, path=None):
    outdir = _outputs_dir()
    ts = time.strftime("%Y%m%d-%H%M%S")
    path = path or os.path.join(outdir, f"{layout_name}_summary_{ts}.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Layout", "Node", "Util", "AvgWait", "Processed", "StarvedPct", "BlockedPct", "Status", "Suggestion"])
        for r in rows:
            w.writerow([
                layout_name,
                r["node"],
                f"{r['util']:.2f}",
                f"{r['avg_wait']:.2f}",
                r["processed"],
                f"{r['starved_pct']:.2f}",
                f"{r['blocked_pct']:.2f}",
                r.get("status", ""),
                r.get("suggestion", "")
            ])
    return path

def export_plots(layout_name, assemblers):
    outdir = _outputs_dir()
    ts = time.strftime("%Y%m%d-%H%M%S")
    saved = []
    metrics = [
        ("queue_log", "Queue Length"),
        ("util_log", "Utilization"),
        ("throughput_log", "Throughput")
    ]
    for key, label in metrics:
        plt.figure(figsize=(10, 4))
        for name, a in assemblers.items():
            plt.plot(getattr(a, key), label=name)
        plt.xlabel("Ticks")
        plt.ylabel(label)
        plt.title(f"{label} - {layout_name}")
        plt.legend()
        plt.grid(True)
        plt.tight_layout()
        fname = os.path.join(outdir, f"{layout_name}_{key}_{ts}.png")
        plt.savefig(fname)
        plt.close()
        saved.append(fname)
    return saved

def export_dashboard(layout_name, summary_csv_path):
    outdir = _outputs_dir()
    ts = time.strftime("%Y%m%d-%H%M%S")
    out = os.path.join(outdir, f"{layout_name}_AI_Dashboard_{ts}.pdf")
    if not os.path.exists(summary_csv_path):
        return None
    df = pd.read_csv(summary_csv_path)
    with PdfPages(out) as pdf:
        fig, ax = plt.subplots(figsize=(11, 7))
        ax.axis("off")
        table_data = [df.columns.tolist()] + df.values.tolist()

        table = ax.table(cellText=table_data, loc='center', cellLoc='center')
        table.auto_set_font_size(False)
        table.set_fontsize(7)
        table.scale(1.0, 1.5)

        # Set custom column widths and wrap text in the Suggestion column
        col_widths = {
            0: 0.10,  # Layout
            1: 0.06,  # Node
            2: 0.06,  # Util
            3: 0.08,  # AvgWait
            4: 0.08,  # Processed
            5: 0.08,  # StarvedPct
            6: 0.08,  # BlockedPct
            7: 0.10,  # Status
            8: 0.36   # Suggestion
        }
        for pos, cell in table.get_celld().items():
            col = pos[1]
            if col in col_widths:
                cell.set_width(col_widths[col])
            cell.set_text_props(wrap=True)

        ax.set_title("AI Simulation Dashboard", fontsize=14, fontweight="bold")
        pdf.savefig(fig)

        # Add related PNG graphs if any
        for img in sorted(glob.glob(os.path.join(outdir, f"{layout_name}_*.png"))):
            fig = plt.figure(figsize=(11, 7))
            plt.imshow(plt.imread(img))
            plt.axis("off")
            plt.title(os.path.basename(img))
            pdf.savefig(fig)
            plt.close(fig)
    print(f"Dashboard generated: {out}")
    return out
 