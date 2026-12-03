
from collections import deque, defaultdict

class Assembler:
    def __init__(self, name, process_time, power_required=1, batch=1):
        self.name=name
        self.process_time=process_time
        self.power_required=power_required
        self.batch=batch
        self.queue=deque()
        self.proc_left=0.0
        self.processing=False
        # metrics
        self.total_processed=0
        self.idle_ticks=0
        self.starved_ticks=0
        self.blocked_ticks=0
        self.wait_accum=0
        self.queue_log=[]
        self.util_log=[]
        self.throughput_log=[]
        self.block_log=[]

    def tick(self, power_ratio, can_output):
        # update current processing
        if self.processing:
            self.proc_left -= max(0.0, power_ratio)  # throttle by power
            if self.proc_left <= 0:
                # try to output
                if can_output:
                    self.total_processed += self.batch
                    self.processing=False
                else:
                    self.blocked_ticks += 1
                    # keep finished item until can output next tick
                    self.proc_left = 0.0
        # start new job if idle
        if not self.processing:
            if self.queue:
                item_wait = self.queue.popleft()
                self.wait_accum += item_wait
                self.proc_left = float(self.process_time)
                self.processing=True
            else:
                self.idle_ticks += 1
                self.starved_ticks += 1

    def enqueue(self):
        # each item carries its wait time (we increment outside)
        self.queue.append(0)

    def on_tick_end(self):
        # age queued items by +1 tick
        if self.queue:
            self.queue = deque([w+1 for w in self.queue])
        # logs pushed by outer loop

def run(layout, ticks=300, seed=0):
    assemblers = {a["name"]: Assembler(a["name"], a["process_time"], a["power_required"], a.get("batch",1))
                  for a in layout["assemblers"]}
    connections = [(e[0], e[1]) for e in layout["connections"]]
    assemblers = {a["name"]: Assembler(a["name"], a["process_time"], a["power_required"], a.get("batch",1))
                  for a in layout["assemblers"]}
    connections = [(e[0], e[1]) for e in layout["connections"]]
    out_edges = defaultdict(list)
    for a,b in connections:
        out_edges[a].append(b)
    sources = layout.get("sources", [])
    sinks = set(x.get("node") for x in layout.get("sinks", []))
    power_capacity = float(layout["power"]["capacity"])

    # metrics
    for t in range(ticks):
        # source generation
        for s in sources:
            if t % int(s.get("interval",3)) == 0:
                assemblers[s["node"]].enqueue()

        # compute demand
        demand = 0.0
        for a in assemblers.values():
            if a.processing or a.queue:
                demand += a.power_required
        power_ratio = 1.0 if demand<=power_capacity else (power_capacity/max(1e-9,demand))

        # precompute output availability per node
        can_output = {name: (len(out_edges[name])>0 or name in sinks) for name in assemblers.keys()}

        # tick machines
        for name,a in assemblers.items():
            a.tick(power_ratio, can_output[name])

        # move items forward: for simplicity, when a finishes (handled in tick), next tick enqueue on each successor
        # here we approximate by pushing one item along each active edge proportional to processed count this tick
        # (we don't track individual items, it's a rate approximation).
        # In practice, we enqueue 1 item to each successor if machine processed this tick.
        for src,a in assemblers.items():
            # detect if it just finished this tick by throughput growth estimation via log length
            pass

        # end-of-tick bookkeeping
        for a in assemblers.values():
            a.queue_log.append(len(a.queue))
            util = 1.0 - (a.idle_ticks/(t+1))
            a.util_log.append(util)
            a.throughput_log.append(a.total_processed)
            a.block_log.append(a.blocked_ticks)
            a.on_tick_end()

        # simple routing: after bookkeeping, push from nodes that processed earlier to their successors
        # To keep it deterministic and simple, we will push 'batch' items equal to delta throughput
        # Compute deltas
        # (We need previous throughput; use last two entries)
        for src in assemblers.keys():
            log = assemblers[src].throughput_log
            if len(log)>=2 and log[-1] > log[-2]:
                produced = int(log[-1] - log[-2])
                succs = out_edges.get(src, [])
                if succs:
                    # split evenly
                    for i in range(produced):
                        dst = succs[i % len(succs)]
                        assemblers[dst].enqueue()
                # if sink, it's consumed automatically

    # build summary
    total_ticks = ticks
    rows = []
    for name,a in assemblers.items():
        avg_wait = (a.wait_accum/max(1,a.total_processed))
        util = 1.0 - (a.idle_ticks/total_ticks)
        starved = a.starved_ticks/total_ticks
        blocked = a.blocked_ticks/total_ticks
        rows.append({
            "node": name, "util": util, "avg_wait": avg_wait, "processed": a.total_processed,
            "starved_pct": starved, "blocked_pct": blocked
        })
    return rows, assemblers, connections, sinks
