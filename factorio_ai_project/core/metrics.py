
def classify(util, avg_wait):
    if util >= 0.95:
        return "Overloaded"
    if util <= 0.40:
        return "Underutilized"
    if avg_wait > 5:
        return "High Wait"
    return "Healthy"

def suggestion(node, util, avg_wait):
    if util >= 0.95:
        return f"{node}: Add parallel machine or increase speed."
    if util <= 0.40:
        return f"{node}: Redistribute tasks toward this idle capacity."
    if avg_wait > 5:
        return f"{node}: High input wait, improve incoming split or upstream speed."
    return f"{node}: OK"
