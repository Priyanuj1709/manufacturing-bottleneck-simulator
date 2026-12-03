
def built_in_layouts():
    return {
        "simple": {
            "name":"simple",
            "power":{"capacity":6},
            "assemblers":[
                {"name":"A1","process_time":5,"power_required":2},
                {"name":"A2","process_time":3,"power_required":2},
                {"name":"A3","process_time":4,"power_required":2}
            ],
            "connections":[["A1","A2"],["A2","A3"]],
            "sources":[{"node":"A1","interval":3,"item":"X"}],
            "sinks":[{"node":"A3"}]
        },
        "balanced": {
            "name":"balanced",
            "power":{"capacity":8},
            "assemblers":[
                {"name":"A1","process_time":4,"power_required":2},
                {"name":"A2","process_time":4,"power_required":2},
                {"name":"A3","process_time":4,"power_required":2},
                {"name":"A4","process_time":4,"power_required":2}
            ],
            "connections":[["A1","A3"],["A2","A3"],["A3","A4"]],
            "sources":[{"node":"A1","interval":3,"item":"X"},{"node":"A2","interval":3,"item":"X"}],
            "sinks":[{"node":"A4"}]
        },
        "bottlenecked": {
            "name":"bottlenecked",
            "power":{"capacity":5},
            "assemblers":[
                {"name":"A1","process_time":3,"power_required":2},
                {"name":"A2","process_time":8,"power_required":3},
                {"name":"A3","process_time":3,"power_required":2}
            ],
            "connections":[["A1","A2"],["A2","A3"]],
            "sources":[{"node":"A1","interval":2,"item":"X"}],
            "sinks":[{"node":"A3"}]
        }
    }
