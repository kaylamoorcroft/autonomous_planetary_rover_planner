import json
import random
import os
from datetime import datetime

class RoverEnvironment:
    def __init__(self, spec_source):
        # Accept either a pre-built dictionary OR a JSON file path string
        if isinstance(spec_source, dict):
            self.spec = spec_source
        else:
            with open(spec_source, 'r') as f:
                self.spec = json.load(f)

        self.max_battery = self.spec['rover_initial_state']['max_battery']
        self.max_storage = self.spec['rover_initial_state']['max_storage']

        self.width = self.spec["map"]["width"]
        self.height = self.spec["map"]["height"]
        self.current_battery = self.spec["rover_initial_state"]["max_battery"]
        self.current_storage = self.spec["rover_initial_state"]['max_storage']
        self.current_pos = (self.spec['rover_initial_state']['start_x'], self.spec['rover_initial_state']['start_y'])

        self.samples = {}
        for s in self.spec['objects']['samples']: 
            self.samples[s['id']] = {
                "pos": (s['x'], s['y']),
                "status": "on_ground"
            }
        self.rough_cells = {tuple(cell) for cell in self.spec['map']['rough_terrain_cells']}
        self.impassable_cells = {tuple(cell) for cell in self.spec['map']['impassable_cells']}

        self.comm_windows = [(w['start_time'],w['end_time']) for w in self.spec['objects']['comm_windows']]  

    @classmethod
    def from_random(cls, width, height, num_samples, obstacle_ratio, default_terrain="smooth", max_battery=100, max_storage=3, seed=None):
        random.seed(seed)

        rover_start = (0,0)
        rough_terrain_cells = []
        impassable_cells = []
        samples = []

        occupied = {rover_start}

        # populate samples
        for i in range(num_samples):
            while True:
                x = random.randint(0, width - 1)
                y = random.randint(0, height - 1)
                if (x, y) not in occupied:
                    occupied.add((x, y))
                    samples.append({
                        "id": f"sample{i}",
                        "x": x,
                        "y": y
                    })
                    break

        # generate obstacles and rough
        rough_ratio = obstacle_ratio*2
        for x in range(width):
            for y in range(height):
                prob = random.random()
                if (x,y) not in occupied and prob < obstacle_ratio:
                    # if there is an obstacle, 60% chance it is rough terrain
                    if prob < obstacle_ratio:
                        impassable_cells.append([x,y])
                elif prob < rough_ratio and prob > obstacle_ratio: # don't overwrite impassable
                    rough_terrain_cells.append([x,y])

        # generate communication windows that scale with the problem
        comm_windows = []
        cur_t = random.randint(0,2)
        max_time = width*height*2 # likely large enough for whatever horizon

        while cur_t < max_time:
            window_len = random.randint(max(4, width//2), max(6, width))
            blackout_len = random.randint(2,4)
            comm_windows.append({"start_time":cur_t, "end_time": cur_t + window_len})
            cur_t += window_len + blackout_len

        # assemble and return dict
        mission_spec = {
            "mission_id": "random_mission",
            "map": {
                "width": width,
                "height": height,
                "default_terrain": default_terrain,
                "rough_terrain_cells": rough_terrain_cells,
                "impassable_cells": impassable_cells
            },
            "objects": {
                "samples": samples,
                "comm_windows": comm_windows
            },
            "rover_initial_state": {
                "start_x": 0,
                "start_y": 0,
                "max_battery": max_battery,
                "max_storage": max_storage
            }
        }

        return cls(mission_spec)

    def to_asp_facts(self) -> str:
        """
        Converts the Python map representation into concrete Answer Set Programming facts.
        This string will be passed directly into Clingo.
        """
        facts = []
        facts.append(f"% --- Generated Map Dimensions ({self.width}x{self.height}) ---")
        facts.append(f"dim_x(0..{self.width - 1}).")
        facts.append(f"dim_y(0..{self.height - 1}).")

        facts.append("\n% --- Terrain Layout ---")
        for x in range(self.width):
            for y in range(self.height):
                if (x, y) in self.impassable_cells:
                    facts.append(f"terrain({x}, {y}, impassable).")
                elif (x, y) in self.rough_cells:
                    facts.append(f"terrain({x}, {y}, rough).")
                else:
                    facts.append(f"terrain({x}, {y}, smooth).")
                    
        facts.append("\n% --- Scientific Objectives & Features ---")
        for s in self.spec["objects"]["samples"]:
            facts.append(f"sample_init({s['id']}, {s['x']}, {s['y']}).")
            
        facts.append("\n% --- Communication Schedule ---")
        for window in self.spec["objects"]["comm_windows"]:
            # e.g., comm_window(2, 6).
            facts.append(f"comm_window({window['start_time']}, {window['end_time']}).")
            
        facts.append("\n% --- Initial Rover Assets ---")
        init = self.spec["rover_initial_state"]
        # facts.append(f"init_at({init['start_x']}, {init['start_y']}).")
        # facts.append(f"init_battery({init['max_battery']}).")
        # facts.append(f"init_storage({init['max_storage']}).")
        facts.append(f"max_battery({self.max_battery}).")
        facts.append(f"max_storage({self.max_storage}).")

        # T=0 starting state uses the live attributes
        facts.append(f"battery({self.current_battery}, 0).")
        facts.append(f"storage({self.current_storage}, 0).")
        facts.append(f"rover_at({self.current_pos[0]}, {self.current_pos[1]}, 0).")

        for start, end in self.comm_windows:
            facts.append(f"comm_window({start}, {end}).")

        for name, info in self.samples.items():
            facts.append(f"sample({name}).")
            if info["status"] == "on_ground":
                x, y = info["pos"]
                facts.append(f"sample_at({name}, {x}, {y}, 0).")
            elif info["status"] == "collected":
                facts.append(f"collected({name}, 0).")
            elif info["status"] == "analyzed":
                facts.append(f"collected({name}, 0).")
                facts.append(f"analyzed({name}, 0).")
            elif info["status"] == "transmitted":
                facts.append(f"transmitted({name}, 0).")

        
        return "\n".join(facts)

    def save_json(self, prefix="unsat_mission", folder="unsat_cases"):
        os.makedirs(folder, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]  # millisecond precision
        filename = os.path.join(folder, f"{prefix}_{timestamp}.json")

        mission_spec = {
            "mission_id": f"{prefix}_{timestamp}",
            "map": {
                "width": self.width,
                "height": self.height,
                "default_terrain": "smooth",
                "rough_terrain_cells": [list(cell) for cell in sorted(self.rough_cells)],
                "impassable_cells": [list(cell) for cell in sorted(self.impassable_cells)]
            },
            "objects": {
                "samples": [
                    {"id": name, "x": info["pos"], "y": info["pos"]}
                    for name, info in self.samples.items()
                    if info["status"] == "on_ground"
                ],
                "comm_windows": [list(w) for w in self.comm_windows]
            },
            "rover_initial_state": {
                "start_x": self.current_pos,
                "start_y": self.current_pos,
                "max_battery": self.current_battery,
                "max_storage": self.max_storage
            }
        }

        with open(filename, "w", encoding="utf-8") as f:
            json.dump(mission_spec, f, indent=2)
        print(f"💾 Saved UNSAT mission to {filename}")
        return filename
    
    def __repr__(self):
        return (
            f"RoverEnvironment(\n"
            f"  grid={self.width}x{self.height},\n"
            f"  pos={self.current_pos},\n"
            f"  battery={self.current_battery}/{self.max_battery}%,\n"
            f"  storage={self.current_storage}/{self.max_storage},\n"
            f"  samples={self.samples},\n"
            f"  rough_cells={sorted(self.rough_cells)},\n"
            f"  impassable_cells={sorted(self.impassable_cells)},\n"
            f"  comm_windows={self.comm_windows}\n"
            f")"
        )


if __name__ == "__main__":
    # Call your new factory method instead of loading mission.json
    # env = RoverEnvironment.from_random(
    #     width=5, 
    #     height=5, 
    #     num_samples=2, 
    #     obstacle_ratio=0.2, 
    #     seed=42
    # )
    env = RoverEnvironment('mission.json')
    asp_facts_string = env.to_asp_facts()
    filename = "facts.lp"
    with open(filename, "w", encoding="utf-8") as file:
        file.write(asp_facts_string)

    print(f"Facts written to {filename}")
