
REQUIRED_KEYS = {"name","assemblers","connections","power","sources","sinks"}

def validate_layout(layout: dict):
    missing = [k for k in REQUIRED_KEYS if k not in layout]
    if missing:
        raise ValueError(f"Layout missing keys: {missing}")
    if not isinstance(layout["assemblers"], list) or not layout["assemblers"]:
        raise ValueError("assemblers must be a non-empty list")
    names = set()
    for a in layout["assemblers"]:
        if not {"name","process_time","power_required"} <= set(a.keys()):
            raise ValueError(f"assembler invalid keys: {a}")
        if a["name"] in names:
            raise ValueError(f"duplicate assembler name: {a['name']}")
        names.add(a["name"])
    for e in layout["connections"]:
        if not (isinstance(e, list) or isinstance(e, tuple)) or len(e)!=2:
            raise ValueError(f"Invalid connection edge: {e}")
        if e[0] not in names or e[1] not in names:
            raise ValueError(f"Edge references unknown node: {e}")
    if "capacity" not in layout["power"]:
        raise ValueError("power requires 'capacity'")
    return True
