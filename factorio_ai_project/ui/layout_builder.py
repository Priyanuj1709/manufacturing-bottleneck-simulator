
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json, os

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Factorio Layout Builder")
        self.geometry("760x520")
        self.assemblers = []
        self.connections = []
        self.sources = []
        self.sinks = []
        self.power_capacity = tk.StringVar(value="6")
        self.layout_name = tk.StringVar(value="custom_demo")
        self._build()

    def _build(self):
        top = ttk.Frame(self); top.pack(fill="x", padx=10, pady=6)
        ttk.Label(top, text="Layout name:").pack(side="left")
        ttk.Entry(top, textvariable=self.layout_name, width=20).pack(side="left", padx=6)
        ttk.Label(top, text="Power capacity:").pack(side="left", padx=(20,0))
        ttk.Entry(top, textvariable=self.power_capacity, width=8).pack(side="left", padx=6)
        ttk.Button(top, text="Save JSON", command=self.save_json).pack(side="right")
        ttk.Button(top, text="Load JSON", command=self.load_json).pack(side="right", padx=6)

        nb = ttk.Notebook(self); nb.pack(fill="both", expand=True, padx=10, pady=6)

        # Assemblers tab
        tab_a = ttk.Frame(nb); nb.add(tab_a, text="Assemblers")
        self.tree_a = ttk.Treeview(tab_a, columns=("name","ptime","power","batch"), show="headings", height=8)
        for c,h in zip(("name","ptime","power","batch"), ("Name","Process Time","Power Req","Batch")):
            self.tree_a.heading(c, text=h); self.tree_a.column(c, width=120)
        self.tree_a.pack(fill="x", padx=6, pady=6)
        frm = ttk.Frame(tab_a); frm.pack(fill="x", padx=6, pady=6)
        self.a_name = tk.StringVar(); self.a_pt = tk.StringVar(); self.a_pw = tk.StringVar(value="1"); self.a_bt = tk.StringVar(value="1")
        ttk.Entry(frm, textvariable=self.a_name, width=12).grid(row=0, column=0)
        ttk.Entry(frm, textvariable=self.a_pt, width=8).grid(row=0, column=1)
        ttk.Entry(frm, textvariable=self.a_pw, width=8).grid(row=0, column=2)
        ttk.Entry(frm, textvariable=self.a_bt, width=8).grid(row=0, column=3)
        ttk.Button(frm, text="Add", command=self.add_asm).grid(row=0, column=4, padx=5)
        ttk.Button(frm, text="Remove Selected", command=self.del_asm).grid(row=0, column=5, padx=5)

        # Connections tab
        tab_c = ttk.Frame(nb); nb.add(tab_c, text="Connections")
        self.tree_c = ttk.Treeview(tab_c, columns=("src","dst"), show="headings", height=8)
        for c in ("src","dst"):
            self.tree_c.heading(c, text=c.upper()); self.tree_c.column(c, width=160)
        self.tree_c.pack(fill="x", padx=6, pady=6)
        frm2 = ttk.Frame(tab_c); frm2.pack(fill="x", padx=6, pady=6)
        self.c_src = tk.StringVar(); self.c_dst = tk.StringVar()
        ttk.Entry(frm2, textvariable=self.c_src, width=18).grid(row=0, column=0)
        ttk.Entry(frm2, textvariable=self.c_dst, width=18).grid(row=0, column=1)
        ttk.Button(frm2, text="Add", command=self.add_conn).grid(row=0, column=2, padx=5)
        ttk.Button(frm2, text="Remove Selected", command=self.del_conn).grid(row=0, column=3, padx=5)

        # Sources/Sinks tab
        tab_s = ttk.Frame(nb); nb.add(tab_s, text="Sources & Sinks")
        self.tree_s = ttk.Treeview(tab_s, columns=("node","interval"), show="headings", height=8)
        self.tree_s.heading("node", text="Source Node"); self.tree_s.heading("interval", text="Interval")
        self.tree_s.column("node", width=160); self.tree_s.column("interval", width=100)
        self.tree_s.pack(fill="x", padx=6, pady=6)
        frm3 = ttk.Frame(tab_s); frm3.pack(fill="x", padx=6, pady=6)
        self.s_node = tk.StringVar(); self.s_int = tk.StringVar(value="3")
        ttk.Entry(frm3, textvariable=self.s_node, width=18).grid(row=0,column=0)
        ttk.Entry(frm3, textvariable=self.s_int, width=8).grid(row=0,column=1)
        ttk.Button(frm3, text="Add Source", command=self.add_source).grid(row=0,column=2,padx=5)
        ttk.Button(frm3, text="Remove Selected", command=self.del_source).grid(row=0,column=3,padx=5)

        ttk.Label(tab_s, text="Sinks (node names, comma-separated):").pack(anchor="w", padx=6)
        self.sinks_var = tk.StringVar()
        ttk.Entry(tab_s, textvariable=self.sinks_var).pack(fill="x", padx=6, pady=4)

    def add_asm(self):
        try:
            name = self.a_name.get().strip(); pt=int(self.a_pt.get()); pw=int(self.a_pw.get()); bt=int(self.a_bt.get())
            if not name: raise ValueError("name")
        except Exception:
            messagebox.showerror("Error","Enter valid assembler fields.")
            return
        self.assemblers.append({"name":name,"process_time":pt,"power_required":pw,"batch":bt})
        self.tree_a.insert("", "end", values=(name, pt, pw, bt))

    def del_asm(self):
        for sel in self.tree_a.selection():
            vals = self.tree_a.item(sel)["values"]
            self.assemblers = [a for a in self.assemblers if a["name"]!=vals[0]]
            self.tree_a.delete(sel)

    def add_conn(self):
        s = self.c_src.get().strip(); d=self.c_dst.get().strip()
        if not s or not d:
            messagebox.showerror("Error","Enter src and dst"); return
        self.connections.append([s,d])
        self.tree_c.insert("", "end", values=(s,d))

    def del_conn(self):
        for sel in self.tree_c.selection():
            vals = self.tree_c.item(sel)["values"]
            self.connections = [c for c in self.connections if not (c[0]==vals[0] and c[1]==vals[1])]
            self.tree_c.delete(sel)

    def add_source(self):
        node = self.s_node.get().strip()
        try:
            interval = int(self.s_int.get())
        except Exception:
            messagebox.showerror("Error","Interval must be int"); return
        if not node: 
            messagebox.showerror("Error","Enter node name"); return
        self.sources.append({"node":node,"interval":interval,"item":"X"})
        self.tree_s.insert("", "end", values=(node, interval))

    def del_source(self):
        for sel in self.tree_s.selection():
            vals = self.tree_s.item(sel)["values"]
            self.sources = [s for s in self.sources if not (s["node"]==vals[0] and s["interval"]==int(vals[1]))]
            self.tree_s.delete(sel)

    def save_json(self):
        sinks_list = [s.strip() for s in self.sinks_var.get().split(",") if s.strip()]
        layout = {
            "name": self.layout_name.get().strip() or "custom_demo",
            "power": {"capacity": int(self.power_capacity.get() or "6")},
            "assemblers": self.assemblers,
            "connections": self.connections,
            "sources": self.sources,
            "sinks": [{"node": n} for n in sinks_list]
        }
        path = filedialog.asksaveasfilename(defaultextension=".json", initialfile="custom_layout.json")
        if not path: return
        with open(path,"w",encoding="utf-8") as f:
            json.dump(layout, f, indent=2)
        messagebox.showinfo("Saved", f"Saved to {path}")

    def load_json(self):
        path = filedialog.askopenfilename(filetypes=[("JSON","*.json")])
        if not path: return
        with open(path,"r",encoding="utf-8") as f:
            data = json.load(f)
        self.layout_name.set(data.get("name","custom_demo"))
        self.power_capacity.set(str(data.get("power",{}).get("capacity",6)))
        # reload tables
        self.assemblers = data.get("assemblers", []); self.connections = data.get("connections", [])
        self.sources = data.get("sources", []); sinks = [s.get("node") for s in data.get("sinks",[])]
        self.sinks_var.set(", ".join(sinks))
        for t in (self.tree_a, self.tree_c, self.tree_s):
            for i in t.get_children(): t.delete(i)
        for a in self.assemblers: self.tree_a.insert("", "end", values=(a["name"],a["process_time"],a["power_required"],a.get("batch",1)))
        for c in self.connections: self.tree_c.insert("", "end", values=(c[0],c[1]))
        for s in self.sources: self.tree_s.insert("", "end", values=(s["node"], s.get("interval",3)))

if __name__ == "__main__":
    App().mainloop()
