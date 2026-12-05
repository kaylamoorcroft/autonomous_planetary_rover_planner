import clingo
#import json
from env_gen import RoverEnvironment
import time
import statistics
from plots import plot_replan_comparison, plot_unsat_map, plot_scalability_results

# Open the file and parse the JSON data into a Python object
# with open("mission.json", "r", encoding="utf-8") as file:
#     data = json.load(file)

def create_world_map(env:RoverEnvironment):
    world = {
        "max_x": env.width,
        "max_y": env.height,
        "terrain_map": {},
        #"comm_windows": data['objects']['comm_windows'],
        #"storage": data['rover_initial_state']['max_storage']
    }
    for x in range(world['max_x']):
        for y in range(world['max_y']):
            terrain_type = "smooth"
            if (x,y) in env.rough_cells:
                terrain_type = "rough"
            elif (x,y) in env.impassable_cells:
                terrain_type = "impassable"
            world['terrain_map'][(x,y)] = terrain_type

    return world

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

def render_frame(t, world, timeline, event_t=0):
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
    print(f'--------- T = {t+event_t} ---------')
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
        #print(f"--- Testing horizon = {h} ---")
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
            #print(f"✅ Plan found at horizon {h}!\n")
            timeline = print_sorted_timeline(solution_symbols, h)
            return timeline # Stop searching once the shortest horizon succeeds
            
    #print("❌ No plan found within max horizon.")

def print_sorted_timeline(symbols, horizon):
    # Organize symbols by time step T
    timeline = {t: {"position": None, "action": "DONE", "comm": "no", "collected": [], "analyzed": [], "transmitted": [], "sample_loc": {}} for t in range(horizon + 1)}
    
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
        elif sym.name == "analyzed":
            sample = str(sym.arguments[0])
            t = sym.arguments[1].number
            timeline[t]["analyzed"].append(sample)
        elif sym.name == "transmitted":
            sample = str(sym.arguments[0])
            t = sym.arguments[1].number
            timeline[t]["transmitted"].append(sample)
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

def solve_env(env:RoverEnvironment, max_h:int, init_plan_success=0, replan_success=0, 
        init_plan_times:list=[], replan_times:list=[], 
        init_horizons:list=[], replan_horizons:list=[], show_plan:bool=True):
    filename = "facts.lp"
    with open(filename, "w", encoding="utf-8") as file:
        file.write(env.to_asp_facts())

    #print(f"Facts written to {filename}")

    #print(env)

    # create local world map
    world = create_world_map(env)
    if show_plan:
        print()
        print('-------- LEGEND --------')
        for k,v in terrain_symbols.items():
            print(f"{k + ':':<15} {v}")
    # if SAT, show step by step plan
    t0 = time.perf_counter()
    # find plan for mission
    timeline = solve_with_iterative_horizon(max_horizon=max_h)
    if not timeline:
        # print("\n❌ TRIAL FAILED! Generated Environment:")
        # print(env)
        # print("\n--- Contents of facts.lp ---")
        # with open("facts.lp", "r", encoding="utf-8") as f:
        #     print(f.read())
        saved_path = env.save_json(prefix="unsat_initial")
        plot_unsat_map(env, reason_label="Initial Plan UNSAT", filename=saved_path.replace(".json", ".png"))
        return init_plan_success, replan_success

    init_plan_elapsed = time.perf_counter() - t0


    if timeline:
        init_plan_success += 1
        new_timeline = None
        init_plan_times.append(init_plan_elapsed)
        init_horizons.append(len(timeline) - 1)
        # Trigger the event roughly halfway through the plan, leaving at least 2 steps remaining
        event_t = max(1, min(len(timeline) // 2, len(timeline) - 3))
        for t in range(0, len(timeline)):
            if show_plan:
                if t == 0:
                    input("Press Enter to view plan...")
                else:
                    input("Press Enter for next step...")
                render_frame(t, world, timeline)
                #print(timeline[t])
            if t == event_t:
                current_pos = timeline[event_t]["position"]
                blocked_cell = None

                # Find the next cell the rover actually plans to drive onto
                for future_t in range(event_t, len(timeline)):
                    candidate = timeline[future_t]["position"]
                    if candidate != current_pos and candidate not in timeline[event_t]["sample_loc"]:
                        # create new obstacle right in front of rover
                        blocked_cell = candidate
                        break

                if blocked_cell:
                    env.impassable_cells.add(blocked_cell)
                    env.rough_cells.discard(blocked_cell) # in case it used to be rough terrain
                    world['terrain_map'][blocked_cell] = "impassable"
                    if show_plan:
                        print(f"EVENT AT T={event_t}!!! Rockslide blocks cell {blocked_cell}!")

                # use timeline[4] as rover's new initial state 
                #print(f"rover state at T={event_t}:")
                #print(timeline[event_t])
                env.current_pos = timeline[event_t]["position"]
                env.current_battery = int(timeline[event_t]["battery"])
                env.current_storage = timeline[event_t]["storage"]

                # Flip the map from {(x, y): sample_name} to {sample_name: (x, y)}
                ground_samples = {name: pos for pos, name in timeline[event_t]["sample_loc"].items()}

                for name in env.samples:
                    if name in timeline[event_t].get("transmitted", []):
                        env.samples[name]["status"] = "transmitted"
                    elif name in timeline[event_t].get("analyzed", []):
                        env.samples[name]["status"] = "analyzed"
                    elif name in timeline[event_t]["collected"]:
                        env.samples[name]["status"] = "collected"
                    elif name in ground_samples:
                        env.samples[name]["status"] = "on_ground"
                        env.samples[name]["pos"] = ground_samples[name]

                # then shift the comm windows too
                env.comm_windows = [
                    (max(0, start - event_t), end - event_t)
                    for start, end in env.comm_windows
                    if end >= event_t
                ]

                # regenerate facts.lp
                # print("new state:")
                # print(env)
                with open("facts.lp", "w", encoding="utf-8") as file:
                    file.write(env.to_asp_facts())

                # solve new plan and break out of current timeline
                t1 = time.perf_counter()
                new_timeline = solve_with_iterative_horizon(max_horizon=30)
                replan_elapsed = time.perf_counter() - t1
                break
        # render new timeline
        if new_timeline:
            replan_success += 1
            replan_times.append(replan_elapsed)
            replan_horizons.append(len(new_timeline) - 1)
            if show_plan:
                for t in range(0, len(new_timeline)):
                    input("Press Enter for next step...")
                    # Optional: pass event_t + t if you want the HUD title to show real mission time (10, 11, 12...)
                    render_frame(t, world, new_timeline, event_t)
                    #print(new_timeline[t])
                plot_replan_comparison(create_world_map(env),timeline, new_timeline, event_t, blocked_cell)
        else:
            saved_path = env.save_json(prefix="unsat_replan")
            plot_unsat_map(env, reason_label="Replan UNSAT", filename=saved_path.replace(".json", ".png"))
            if show_plan:
                print("... Couldn't successfully replan ...")

        return init_plan_success, replan_success

# Define your complexity tiers: (width, height, num_samples, obstacle_ratio, max_horizon)
tiers = [
    (5, 5, 1, 0.1, 25),
    (8, 8, 2, 0.15, 35),
    (10, 10, 2, 0.2, 45),
    (12, 12, 3, 0.2, 55),
]

trials_per_tier = 5

if __name__ == "__main__":
    # generate environment
    # env = RoverEnvironment('mission.json')
    # solve_env(env)
    width, height, num_samples, obstacle_ratio, max_horizon = tiers[1]
    env = RoverEnvironment.from_random(
                width=width,
                height=height,
                num_samples=num_samples,
                obstacle_ratio=obstacle_ratio,
                max_battery= (width + height)//2 * 25,   # scale battery so larger maps are solvable - calculated based off of 5x5 map having 100 max battery
                max_storage=num_samples + 1
            )
    solve_env(env, max_horizon)
    # init_t = []
    # replan_t = []
    # init_h = []
    # replan_h = []
    # init_succ = []
    # replan_succ = []

    # for width, height, num_samples, obstacle_ratio, max_horizon in tiers:
    #     init_plan_times = []
    #     replan_times = []
    #     init_horizons = []
    #     replan_horizons = []
    #     init_plan_successes = 0
    #     replan_successes = 0

    #     for trial in range(trials_per_tier):
    #         env = RoverEnvironment.from_random(
    #             width=width,
    #             height=height,
    #             num_samples=num_samples,
    #             obstacle_ratio=obstacle_ratio,
    #             max_battery=width * height * 4,   # scale battery so larger maps are solvable - calculated based off of 5x5 map having 100 max battery
    #             max_storage=num_samples + 1
    #         )
    #         # update successes
    #         init_plan_successes, replan_successes = solve_env(env, max_horizon, init_plan_successes, replan_successes, init_plan_times, replan_times, init_horizons, replan_horizons, show_plan=False)

    #     # summary stats for this tier
    #     avg_init_t = statistics.mean(init_plan_times) if init_plan_times else float("nan")
    #     avg_replan_t = statistics.mean(replan_times) if replan_times else float("nan")
    #     avg_init_h = statistics.mean(init_horizons) if init_horizons else float("nan")
    #     avg_replan_h = statistics.mean(replan_horizons) if replan_horizons else float("nan")
    #     init_rate = (init_plan_successes / trials_per_tier) * 100
    #     replan_rate = (replan_successes / init_plan_successes) * 100 if init_plan_successes else 0.0
    #     print(f"{width}x{height} | Init: {init_rate:.0f}% ({avg_init_t:.3f}s, horizon={avg_init_h:.1f}) | Replan: {replan_rate:.0f}% ({avg_replan_t:.1f}s, horizon={avg_replan_h:.2f})")

    #     init_t.append(avg_init_t)
    #     replan_t.append(avg_replan_t)
    #     init_h.append(avg_init_h)
    #     replan_h.append(avg_replan_h)
    #     init_succ.append(init_rate)
    #     replan_succ.append(replan_rate)

    # labels = ["5x5\n(1 sample)", "8x8\n(2 samples)", "10x10\n(2 samples)", "12x12\n(3 samples)"]
    # plot_scalability_results(labels, init_t, replan_t, init_h, replan_h, init_succ, replan_succ)

