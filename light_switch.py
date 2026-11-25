import clingo

# Our light switch ASP program (without a hardcoded #const horizon)
LIGHT_SWITCH_ASP = """
time(0..horizon).
light_status(off, 0).

action(flip_on; flip_off; wait).
1 { do(A, T) : action(A) } 1 :- time(T), T < horizon.

:- do(flip_on, T), light_status(on, T).
:- do(flip_off, T), light_status(off, T).

light_status(on, T+1)  :- do(flip_on, T), time(T).
light_status(off, T+1) :- do(flip_off, T), time(T).

status_changed(T) :- do(flip_on, T).
status_changed(T) :- do(flip_off, T).
light_status(S, T+1) :- light_status(S, T), not status_changed(T), time(T), T < horizon.

goal_reached :- light_status(on, horizon).
:- not goal_reached.

#show do/2.
#show light_status/2.
"""

def solve_with_iterative_horizon(max_horizon=5):
    # Loop over increasing horizons until a plan is found
    for h in range(1, max_horizon + 1):
        print(f"--- Testing horizon = {h} ---")

        # 1. Initialize Clingo and override the 'horizon' constant via CLI flags
        ctl = clingo.Control([f"-c", f"horizon={h}"])
        
        # 2. Load the ASP rules (you can also use ctl.load("your_file.lp"))
        # ctl.add("base", [], LIGHT_SWITCH_ASP)
        ctl.load("light_switch.lp")
        
        # 3. Ground the logic program
        ctl.ground([("base", [])])
        
        # Container to hold the parsed symbols if a model is found
        solution_symbols = []
        
        def on_model(model):
            # Save the shown symbols from the first valid answer set
            solution_symbols.extend(model.symbols(shown=True))
            
        # 4. Solve and check satisfiability
        result = ctl.solve(on_model=on_model)
        
        if result.satisfiable:
            print(f"✅ Plan found at horizon {h}!\n")
            print_sorted_timeline(solution_symbols, h)
            return  # Stop searching once the shortest horizon succeeds
            
    print("❌ No plan found within max horizon.")

def print_sorted_timeline(symbols, horizon):
    # Organize symbols by time step T
    timeline = {t: {"status": None, "action": "DONE"} for t in range(horizon + 1)}
    
    for sym in symbols:
        if sym.name == "light_status":
            # light_status(State, T) -> index 0 is State, index 1 is T
            state = str(sym.arguments[0])
            t = sym.arguments[1].number
            timeline[t]["status"] = state
            
        elif sym.name == "do":
            # do(Action, T) -> index 0 is Action, index 1 is T
            action = str(sym.arguments[0])
            t = sym.arguments[1].number
            timeline[t]["action"] = action


    # Print chronologically from T=0 to T=horizon
    for t in range(horizon + 1):
        status = timeline[t]["status"]
        action = timeline[t]["action"]
        print(f"T={t} | Light: {status:<4} | Action: {action}")

if __name__ == "__main__":
    solve_with_iterative_horizon(max_horizon=5)
