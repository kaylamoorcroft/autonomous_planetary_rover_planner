import clingo
import json

# Open the file and parse the JSON data into a Python object
with open("mission.json", "r", encoding="utf-8") as file:
    data = json.load(file)
    world = {
        "max_x": data['map']['width'],
        "max_y": data['map']['height'],
        "terrain_map": {},
        #"comm_windows": data['objects']['comm_windows'],
        #"storage": data['rover_initial_state']['max_storage']
    }
    for x in range(world['max_x']):
        for y in range(world['max_y']):
            terrain_type = "smooth"
            if [x,y] in data['map']['rough_terrain_cells']:
                terrain_type = "rough"
            elif [x,y] in data['map']['impassable_cells']:
                terrain_type = "impassable"
            world['terrain_map'][(x,y)] = terrain_type

# Access values like a standard Python dictionary or list
#print(data)
# legend
terrain_symbols = {
    "smooth": '.',
    'rough': '^',
    'impassable': 'X',
    'rover': 'R',
    'sample': 'S'
}

def render_frame(t, world, timeline):
    """Print one timestep"""
    if timeline == None:
        return
    print()
    # print(timeline[t])
    # print()
    collected_samples = ', '.join(timeline[t]['collected'])
    # HUD
    hud_components = {
        #'T': t,
        'Battery': str(timeline[t]['battery']) + '%',
        'Comm status': 'ONLINE' if timeline[t]['comm'] == 'yes' else 'BLACKOUT',
        'Samples held': collected_samples if collected_samples else "none",
        'Storage': timeline[t]['storage'],
        'Current action': timeline[t]['action']
    }
    print(f'--------- T = {t} ---------')
    for k,v in hud_components.items():
        print(f"{k + ':':<15} {v}")
    # top border
    print("  " + "_"*(world['max_x']*4+1))
    for y in range(world['max_y']-1, -1, -1):
        # row borders
        if y < world['max_y'] - 1:
            print("  |" + "___|"*(world['max_x']))
        # row label
        print(f"{y} ", end='')
        for x in range(world['max_x']):
            terrain_symbol = terrain_symbols[world['terrain_map'][(x,y)]]
            # determine what to render inside cell
            if timeline[t]['position'] == (x,y):
                cell = terrain_symbol + 'R' + terrain_symbol
            elif (x,y) in timeline[t]['sample_loc']:
                cell = terrain_symbol + 'S' + terrain_symbol
            else:
                cell = terrain_symbol*3
            # render cell plus column border
            print('|' + cell,end="")
        # last column border
        print('|')
    # bottom row border
    print("  |" + "___|"*(world['max_x']))
    # column labels
    print("  ",end='')
    for x in range(world['max_x']):
        print(f"  {x} ",end='') 
    print()
    
        
def solve_with_iterative_horizon(max_horizon=5):
    # Loop over increasing horizons until a plan is found
    for h in range(1, max_horizon + 1):
        print(f"--- Testing horizon = {h} ---")
        ctl = clingo.Control([f"-c", f"horizon={h}"])
        ctl.load("facts.lp")
        ctl.load("plan.lp")
        ctl.ground([("base", [])])
        
        # Container to hold the parsed symbols if a model is found
        solution_symbols = []
        
        def on_model(model):
            # Save the shown symbols from the first valid answer set
            solution_symbols.extend(model.symbols(shown=True))
            
        # Solve and check satisfiability
        result = ctl.solve(on_model=on_model)
        
        if result.satisfiable:
            print(f"✅ Plan found at horizon {h}!\n")
            timeline = print_sorted_timeline(solution_symbols, h)
            return timeline # Stop searching once the shortest horizon succeeds
            
    print("❌ No plan found within max horizon.")

def print_sorted_timeline(symbols, horizon):
    # Organize symbols by time step T
    timeline = {t: {"position": None, "action": "DONE", "comm": "no", "collected": [], "sample_loc": {}} for t in range(horizon + 1)}
    
    for sym in symbols:
        #print("DEBUG SYM:", repr(sym.name), sym)
        if sym.name == "rover_at":
            x = sym.arguments[0].number
            y = sym.arguments[1].number
            t = sym.arguments[2].number
            timeline[t]["position"] = (x,y)

        # elif sym.name == "target_terrain":
        #     terrain = str(sym.arguments[0])
        #     t = sym.arguments[1].number
        #     timeline[t]["terrain"] = terrain
            
        elif sym.name == "do":
            action = str(sym.arguments[0])
            t = sym.arguments[1].number
            timeline[t]["action"] = action

        elif sym.name == "battery":
            level = str(sym.arguments[0])
            t = sym.arguments[1].number
            timeline[t]["battery"] = level
        
        elif sym.name == "in_comm_window":
            t = sym.arguments[0].number
            timeline[t]["comm"] = "yes"
        
        elif sym.name == "storage":
            storage = sym.arguments[0].number
            t = sym.arguments[1].number
            timeline[t]["storage"] = storage

        elif sym.name == "collected":
            sample = str(sym.arguments[0])
            t = sym.arguments[1].number
            timeline[t]["collected"].append(sample)
        elif sym.name == "sample_at":
            sample = str(sym.arguments[0])
            x = sym.arguments[1].number
            y = sym.arguments[2].number
            t = sym.arguments[3].number
            timeline[t]["sample_loc"][(x,y)] = sample

    # Print chronologically from T=0 to T=horizon
    for t in range(horizon + 1):
        position = timeline[t]["position"]
        action = timeline[t]["action"]
        charge = timeline[t]["battery"]
        comm = timeline[t]["comm"]
        # if "move" in action:
        #     terrain = timeline[t]["terrain"]
        #print(f"T={t:<2} | Battery={charge:>3}% | Comm: {comm:3} | Rover: {position} | Action: {action} ") # { "- " + terrain if "move" in action else ""}")

    return timeline

if __name__ == "__main__":
    timeline = solve_with_iterative_horizon(max_horizon=21)
    print()
    print('-------- LEGEND --------')
    for k,v in terrain_symbols.items():
        print(f"{k + ':':<15} {v}")
    # if SAT, show step by step plan
    if timeline:
        for t in range(0, len(timeline)):
            if t == 0:
                input("Press Enter to view plan...")
            else:
                input("Press Enter for next step...")
            render_frame(t, world, timeline)
